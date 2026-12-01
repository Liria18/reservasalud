"""La configuración de producción no lleva credenciales por defecto en el código (S6698)."""

import pytest

from citas_api.api.app import dependencias_de_produccion


def test_sin_database_url_falla_con_un_mensaje_claro(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        dependencias_de_produccion()
