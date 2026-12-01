"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
CITA_LUNES_10 = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_reservar_en_el_pasado_segun_el_reloj_fijo(reservar):
    with pytest.raises(DatosNoValidos, match="No se puede reservar en el pasado"):
        reservar("A", "600111222", "dermatologia", "2026-11-23T08:45:00")


def cancelar_con_antelacion(antelacion: timedelta, repo, espia):
    """Reserva la cita del lunes 30 a las 10:00 y la cancela `antelacion` antes de que empiece."""
    cita = ReservarCita(repo, espia, RelojFijo(AHORA))("A", "600111222", "dermatologia", LUNES_10)
    CancelarCita(repo, espia, RelojFijo(CITA_LUNES_10 - antelacion))(cita.id)
    return cita


def test_cancelar_una_cita_inexistente_lanza_cita_no_encontrada(repo, espia):
    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        CancelarCita(repo, espia, RelojFijo(AHORA))(999)
    assert espia.enviados == []


def test_cancelar_una_cita_pasada_lanza_operacion_no_permitida(repo, espia):
    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar_con_antelacion(-timedelta(minutes=1), repo, espia)


def test_cancelar_dos_veces_lanza_operacion_no_permitida(repo, espia):
    cita = cancelar_con_antelacion(timedelta(days=2), repo, espia)
    with pytest.raises(OperacionNoPermitida, match="La cita ya estaba cancelada"):
        CancelarCita(repo, espia, RelojFijo(AHORA))(cita.id)


# Regla de las 24 horas con valores límite: la condición es `inicio - ahora < 24 h`,
# así que exactamente 24 h SÍ se permite (el límite pertenece a la clase válida).
@pytest.mark.parametrize(
    "antelacion",
    [timedelta(hours=24, minutes=1), timedelta(hours=24)],
    ids=["24h01m-se-permite", "24h-exactas-se-permite"],
)
def test_cancelar_con_24_horas_o_mas_se_permite_y_envia_sms(repo, espia, antelacion):
    cita = cancelar_con_antelacion(antelacion, repo, espia)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert espia.enviados[-1] == (
        "600111222",
        "Cita cancelada",
        "ReservaSalud: se ha cancelado su cita de dermatologia del 30/11/2026 a las 10:00. Ref. 1",
    )


def test_cancelar_con_23h59m_se_rechaza(repo, espia):
    with pytest.raises(OperacionNoPermitida, match="Solo se puede cancelar con 24 horas"):
        cancelar_con_antelacion(timedelta(hours=23, minutes=59), repo, espia)
    assert repo.obtener(1).estado == "activa"


def test_historial_quita_los_espacios_del_telefono(reservar, repo):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    assert ConsultarHistorial(repo)("600 111 222") == [cita]
