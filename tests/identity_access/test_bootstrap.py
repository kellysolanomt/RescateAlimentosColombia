from unittest.mock import Mock

import pytest

from rescate.identity_access.adapters.bootstrap import main
from rescate.shared.errores import Conflicto


def test_comando_requiere_bd_y_no_muestra_secretos(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert main(["--correo", "persona@example.org"]) == 2
    assert capsys.readouterr().err.strip() == "database_url_requerida"


def test_comando_sin_correo_no_abre_motor(monkeypatch):
    motor = Mock()
    monkeypatch.setattr("rescate.identity_access.adapters.bootstrap.create_engine", motor)
    with pytest.raises(SystemExit):
        main([])
    motor.assert_not_called()


def test_comando_error_no_expone_url_ni_traza(monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://secreto@servidor/bd")
    monkeypatch.setattr(
        "rescate.identity_access.adapters.bootstrap.create_engine",
        Mock(side_effect=RuntimeError("postgresql+psycopg://secreto@servidor/bd")),
    )
    assert main(["--correo", "persona@example.org"]) == 3
    assert capsys.readouterr().err.strip() == "inicializacion_no_disponible"


def test_comando_error_negocio_y_cierre_motor(monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://sintetica")
    motor = Mock()
    monkeypatch.setattr(
        "rescate.identity_access.adapters.bootstrap.create_engine", lambda *a, **k: motor
    )
    monkeypatch.setattr(
        "rescate.identity_access.adapters.bootstrap.ServicioInicializacion",
        lambda *a: Mock(inicializar=Mock(side_effect=Conflicto("administracion_ya_inicializada"))),
    )
    assert main(["--correo", "persona@example.org"]) == 2
    assert capsys.readouterr().err.strip() == "administracion_ya_inicializada"
    motor.dispose.assert_called_once()
