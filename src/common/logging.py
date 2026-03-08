"""Structured JSON logging infrastructure."""

import logging
import sys
from typing import Any, Dict

import structlog


def setup_logging(log_level: str = "INFO", json_logs: bool = True) -> None:
    """
    Configure structured logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_logs: Whether to output logs in JSON format
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper()),
    )
    
    # Configure structlog processors
    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    
    if json_logs:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer())
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured structlog logger
    """
    return structlog.get_logger(name)


def log_request(
    logger: structlog.stdlib.BoundLogger,
    method: str,
    path: str,
    status_code: int,
    response_time_ms: float,
    **kwargs: Any
) -> None:
    """
    Log an API request with structured data.
    
    Args:
        logger: Logger instance
        method: HTTP method
        path: Request path
        status_code: HTTP status code
        response_time_ms: Response time in milliseconds
        **kwargs: Additional context to log
    """
    logger.info(
        "api_request",
        method=method,
        path=path,
        status_code=status_code,
        response_time_ms=response_time_ms,
        **kwargs
    )


def log_prediction(
    logger: structlog.stdlib.BoundLogger,
    model_type: str,
    model_version: str,
    input_features: Dict[str, Any],
    output_score: float,
    **kwargs: Any
) -> None:
    """
    Log a model prediction with structured data.
    
    Args:
        logger: Logger instance
        model_type: Type of model (sla, cost_variance, disruption_risk)
        model_version: Model version identifier
        input_features: Input feature dictionary
        output_score: Prediction output
        **kwargs: Additional context to log
    """
    logger.info(
        "model_prediction",
        model_type=model_type,
        model_version=model_version,
        input_features=input_features,
        output_score=output_score,
        **kwargs
    )


def log_error(
    logger: structlog.stdlib.BoundLogger,
    error: Exception,
    context: Dict[str, Any],
    **kwargs: Any
) -> None:
    """
    Log an error with structured data and stack trace.
    
    Args:
        logger: Logger instance
        error: Exception that occurred
        context: Contextual information
        **kwargs: Additional context to log
    """
    logger.error(
        "error_occurred",
        error_type=type(error).__name__,
        error_message=str(error),
        context=context,
        exc_info=True,
        **kwargs
    )
