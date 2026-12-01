"""Cancelación, historial y especialidades (Parte E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud

# La regla de las 24 horas y la de «la cita ya ha pasado» NO se caracterizan aquí:
# dependen de datetime.now() y la prueba pasaría o fallaría según el día y la hora en
# que se ejecute (no determinista). Se probarán en la Parte G con un reloj fijo.


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)
    cita = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 2
    assert sms[1] == {
        "para": "34600111222@sms.reservasalud.test",
        "asunto": "Cita cancelada",
        "texto": "ReservaSalud: se ha cancelado su cita de dermatologia"
        f" del {inicio:%d/%m/%Y} a las 10:00. Ref. 1",
    }


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita = cliente.post("/citas", json=solicitud()).json()
    cliente.delete(f"/citas/{cita['id']}")

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_una_cita_inexistente_devuelve_404_sin_tocar_las_demas(cliente, buzon_sms):
    cliente.post("/citas", json=solicitud(telefono="600111555"))

    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}
    historial = cliente.get("/pacientes/600111555/citas").json()
    assert [c["estado"] for c in historial] == ["activa"]
    assert len(buzon_sms.mensajes()) == 1  # solo el SMS de la reserva, ninguno de cancelación


def test_una_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=13).isoformat()
    primera = cliente.post("/citas", json=solicitud(paciente="Paciente A", inicio=inicio)).json()
    cliente.post("/citas", json=solicitud(paciente="Paciente B", inicio=inicio))
    cliente.delete(f"/citas/{primera['id']}")

    r = cliente.post("/citas", json=solicitud(paciente="Paciente C", inicio=inicio))

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    tarde = dia_laborable(dias_vista=14, hora=11)
    pronto = dia_laborable(dias_vista=7, hora=9)
    c1 = cliente.post(
        "/citas",
        json=solicitud(telefono="600111333", especialidad="cardiologia", inicio=tarde.isoformat()),
    ).json()
    c2 = cliente.post(
        "/citas", json=solicitud(telefono="600111333", inicio=pronto.isoformat())
    ).json()
    cliente.delete(f"/citas/{c1['id']}")

    r = cliente.get("/pacientes/600111333/citas")

    assert r.status_code == 200
    assert r.json() == [
        {
            "id": c2["id"],
            "profesional": "Dr. Pablo Santos",
            "especialidad": "dermatologia",
            "inicio": pronto.isoformat(),
            "fin": pronto.replace(minute=30).isoformat(),
            "estado": "activa",
        },
        {
            "id": c1["id"],
            "profesional": "Dra. Lucía Ferrer",
            "especialidad": "cardiologia",
            "inicio": tarde.isoformat(),
            "fin": tarde.replace(minute=45).isoformat(),
            "estado": "cancelada",
        },
    ]


def test_historial_admite_espacios_en_el_telefono(cliente):
    inicio = dia_laborable(hora=10)
    cita = cliente.post(
        "/citas", json=solicitud(telefono="600 111 444", inicio=inicio.isoformat())
    ).json()

    r = cliente.get("/pacientes/600 111 444/citas")

    assert r.status_code == 200
    assert r.json() == [
        {
            "id": cita["id"],
            "profesional": "Dr. Pablo Santos",
            "especialidad": "dermatologia",
            "inicio": inicio.isoformat(),
            "fin": inicio.replace(minute=30).isoformat(),
            "estado": "activa",
        }
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
