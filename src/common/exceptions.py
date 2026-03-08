"""Base exception classes for different error categories."""


class CarrierSelectionError(Exception):
    """Base exception for all carrier selection errors."""
    pass


class DataValidationError(CarrierSelectionError):
    """Raised when data validation fails."""
    pass


class DataIngestionError(CarrierSelectionError):
    """Raised when data ingestion fails."""
    pass


class FeatureEngineeringError(CarrierSelectionError):
    """Raised when feature computation fails."""
    pass


class ModelError(CarrierSelectionError):
    """Base exception for model-related errors."""
    pass


class ModelTrainingError(ModelError):
    """Raised when model training fails."""
    pass


class ModelInferenceError(ModelError):
    """Raised when model inference fails."""
    pass


class ModelRegistrationError(ModelError):
    """Raised when model registration fails."""
    pass


class OptimizationError(CarrierSelectionError):
    """Raised when optimization fails."""
    pass


class FeatureStoreError(CarrierSelectionError):
    """Raised when Feature Store operations fail."""
    pass


class AuthenticationError(CarrierSelectionError):
    """Raised when authentication fails."""
    pass


class AuthorizationError(CarrierSelectionError):
    """Raised when authorization fails."""
    pass


class ConfigurationError(CarrierSelectionError):
    """Raised when configuration is invalid or missing."""
    pass
