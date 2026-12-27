from unittest.mock import MagicMock

from greenledger.observability.health import check_database


def test_database_health_check_success():
    engine = MagicMock()
    engine.connect.return_value.__enter__.return_value.execute.return_value = 1

    result = check_database(engine)

    assert result["status"] == "healthy"


def test_database_health_check_failure():
    engine = MagicMock()
    engine.connect.side_effect = RuntimeError("Database unavailable")

    result = check_database(engine)

    assert result["status"] == "unhealthy"

