from sqlalchemy import create_engine, text

from greenledger.core.config import get_settings


def check_database(engine=None) -> dict:
    owned_engine = engine is None

    if owned_engine:
        settings = get_settings()
        engine = create_engine(settings.database_url)

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "component": "postgresql",
            "status": "healthy",
        }

    except Exception as exc:
        return {
            "component": "postgresql",
            "status": "unhealthy",
            "error": str(exc),
        }

    finally:
        if owned_engine:
            engine.dispose()
