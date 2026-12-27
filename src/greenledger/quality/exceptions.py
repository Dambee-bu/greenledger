class DataQualityError(Exception):
    """Base exception for data quality failures."""


class ValidationConfigurationError(DataQualityError):
    """Raised when validation rules are incorrectly configured."""