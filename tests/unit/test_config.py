from greenledger.core.config import Settings


def test_default_application_name():
    settings = Settings(_env_file=None)

    assert settings.app_name == "GreenLedger"


def test_default_databse_configuration():
    settings = Settings(_env_file=None)

    assert settings.db_host == "localhost"
    assert settings.db_port == 5432
    assert settings.db_name == "greenledger"


def test_database_url_uses_psycopg():
    settings = Settings(
        _env_file=None,
        db_host="localhost",
        db_name="greenledger",
    )

    assert settings.database_url.drivername == "postgresql+psycopg"


def test_database_password_is_encoded_safely():
    settings = Settings(
        _env_file=None,
        db_password="test@password#123",
    )

    url = settings.database_url

    assert url.password == "test@password#123"
    assert "test@password#123" not in url.render_as_string(hide_password=True)
