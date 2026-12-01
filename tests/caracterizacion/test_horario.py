"""Horario de consulta (Parte E.3): partición de equivalencia y valores límite."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud

FUERA = "Fuera del horario de consulta"

# (hora, minuto, código esperado, detalle esperado si se rechaza)
CASOS = [
    (7, 45, 422, FUERA),  # justo debajo de la apertura (clase: antes de la apertura)
    (8, 0, 201, None),  # en el límite de apertura: 08:00 es válida (usa <, no <=)
    (8, 15, 201, None),  # justo encima de la apertura
    (10, 0, 201, None),  # representante: dentro del horario, múltiplo de 15
    (10, 10, 422, "Las citas empiezan cada 15 minutos"),  # minuto no múltiplo de 15
    (19, 15, 201, None),  # justo debajo del último inicio
    (19, 30, 201, None),  # en el límite: 19:30 es válida (usa >, no >=)
    (19, 45, 422, FUERA),  # justo encima del último inicio (clase: después)
]


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo", "detalle"), CASOS, ids=[f"{h:02d}:{m:02d}" for h, m, *_ in CASOS]
)
def test_horario_de_consulta(cliente, hora, minuto, codigo, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == codigo
    if detalle is None:
        assert r.json()["inicio"] == inicio.isoformat()
    else:
        assert r.json() == {"detail": detalle}


@pytest.mark.parametrize("dia_semana", [5, 6], ids=["sabado", "domingo"])
def test_fin_de_semana_se_rechaza(cliente, dia_semana):
    laborable = dia_laborable(dias_vista=14)
    fin_de_semana = laborable + timedelta(days=dia_semana - laborable.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=fin_de_semana.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_19_30_termina_despues_del_cierre(cliente):
    # Pregunta incómoda: el último inicio permitido es 19:30, pero la regla no mira el fin.
    # Hoy se acepta una cardiología de 45 minutos que termina a las 20:15.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
