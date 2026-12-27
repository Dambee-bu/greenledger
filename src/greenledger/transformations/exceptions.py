
class TransformationError(Exception):
    """Base exception for transformation failures."""


class TransformationConfigurationError(TransformationError):
    """Invalid transformation configuration."""


class TransformationDataError(TransformationError):
    """Invalid or inconsistent source data."""


class TransformationWriteError(TransformationError):
    """Failure while writing transformed data."""
