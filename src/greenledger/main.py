from greenledger.core.config import get_settings
from greenledger.core.logging import configure_logging, get_logger


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    logger = get_logger("greenledger")
    logger.info(
        "%s application initialised",
        settings.app_name,
    )

    logger.info(
        "Environment: %s",
        settings.app_env,
    )

    logger.info(
        "Raw data directory: %s",
        settings.raw_data_path,
    )


if __name__ == "__main__":
    main()
