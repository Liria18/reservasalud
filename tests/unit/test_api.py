"""Pruebas de la capa HTTP con dobles: la API traduce los errores de dominio a 404, 409 y 422."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def cliente(espia):
    deps = Dependencias(RepositorioEnMemoria(), espia, RelojFijo(AHORA))
    return TestClient(crear_app(deps))


def solicitud(**cambios) -> dict:
    base = {
        "paciente": "Paciente Uno",
        "telefono": "600 111 222",
        "especialidad": "dermatologia",
        "inicio": LUNES_10,
    }
    return base | cambios


def test_reserva_correcta_devuelve_201_con_la_cita(cliente, espia):
    r = cliente.post("/citas", json=solicitud())

    assert r.status_code == 201
    assert r.json() == {
        "id": 1,
        "profesional": "Dr. Pablo Santos",
        "especialidad": "dermatologia",
        "inicio": "2026-11-30T10:00:00",
        "fin": "2026-11-30T10:30:00",
    }
    assert len(espia.enviados) == 1


def test_cancelar_una_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "2026-11-20T10:00:00"}, "No se puede reservar en el pasado"),
    ],
    ids=["especialidad-desconocida", "telefono-con-guiones", "pasado-segun-reloj-fijo"],
)
def test_datos_no_validos_devuelven_422(cliente, espia, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert espia.enviados == []


def test_sin_profesionales_libres_devuelve_409(cliente):
    cliente.post("/citas", json=solicitud(paciente="A"))
    cliente.post("/citas", json=solicitud(paciente="B"))

    r = cliente.post("/citas", json=solicitud(paciente="C"))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}


def test_historial_devuelve_las_citas_con_su_estado(cliente):
    cliente.post("/citas", json=solicitud())

    r = cliente.get("/pacientes/600 111 222/citas")

    assert r.status_code == 200
    assert [c["estado"] for c in r.json()] == ["activa"]
