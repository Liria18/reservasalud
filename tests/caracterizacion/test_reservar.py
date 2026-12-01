"""Caracterización de la reserva (Parte E.2): fija lo que citas-api 0.9 HACE hoy."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional_en_orden(cliente):
    inicio = dia_laborable(hora=11).isoformat()

    r1 = cliente.post("/citas", json=solicitud(paciente="Paciente A", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(paciente="Paciente B", inicio=inicio))

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"


def test_todos_ocupados_devuelve_409_sin_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=12).isoformat()
    cliente.post("/citas", json=solicitud(paciente="Paciente A", inicio=inicio))
    cliente.post("/citas", json=solicitud(paciente="Paciente B", inicio=inicio))

    r = cliente.post("/citas", json=solicitud(paciente="Paciente C", inicio=inicio))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}
    assert len(buzon_sms.mensajes()) == 2


def test_telefono_con_espacios_se_normaliza(cliente, buzon_sms):
    r = cliente.post("/citas", json=solicitud(telefono="600 111 222"))

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["para"] == "600111222@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=10, minuto=15)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == 201
    assert buzon_sms.mensajes() == [
        {
            "para": "34600111222@sms.reservasalud.test",
            "asunto": "Cita confirmada",
            "texto": f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} a las 10:15"
            " con Dr. Pablo Santos. Ref. 1",
        }
    ]


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "60011"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "mañana a las diez"}, "Fecha no válida"),
        ({"inicio": "2020-01-06T10:00:00"}, "No se puede reservar en el pasado"),
    ],
    ids=[
        "especialidad-desconocida",
        "paciente-vacio",
        "telefono-corto",
        "telefono-con-guiones",
        "fecha-ilegible",
        "fecha-pasada",
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_cardiologia_a_las_10_y_a_las_10_15_van_a_la_misma_profesional(cliente):
    # Comportamiento SOSPECHOSO, fijado a propósito (Issue «Citas solapadas»):
    # la disponibilidad solo compara la hora de inicio exacta (inicio = :i), no el
    # intervalo. La cita de las 10:00 dura hasta las 10:45, pero la de las 10:15 se
    # asigna a la misma profesional: dos pacientes a la vez en la misma consulta.
    # No se corrige aquí: refactorizar y corregir van en cambios separados (Tema 4, §4.8.5).
    diez = dia_laborable(hora=10)
    diez_y_cuarto = diez + timedelta(minutes=15)

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=diez.isoformat()))
    r2 = cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Dos", especialidad="cardiologia", inicio=diez_y_cuarto.isoformat()
        ),
    )

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
