import logging

import pytest

from greenledger.core.logging import configure_logging, get_logger


def test_logger_creation():
    logger = get_logger("greenledger.test")

    assert isinstance(logger, logging.Logger)
    assert logger.name == "greenledger.test"


def test_logging_configuration():
    configure_logging("DEBUG")

    logger = get_logger("greenledger.test")

    assert logger.isEnabledFor(logging.DEBUG)


def test_invalid_logging_level():
    with pytest.raises(ValueError):
        configure_logging("INVALID")
