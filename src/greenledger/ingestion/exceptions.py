class IngestionError(Exception):
    """Base exception for ingestion failures."""


class ExtractionError(IngestionError):
    """Raised when source data cannot be extracted."""


class SourceConnectionError(ExtractionError):
    """Raised when a source cannot be reached."""


class SourceConfigurationError(IngestionError):
    """Raised when source configuration is invalid."""


class SourceDataError(ExtractionError):
    """Raised when source data is malformed or unreadable."""


class SchemaValidationError(IngestionError):
    """Raised when extracted data violates its expected schema."""
