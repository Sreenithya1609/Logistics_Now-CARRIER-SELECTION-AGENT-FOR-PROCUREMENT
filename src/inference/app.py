"""
FastAPI application for the Carrier Selection Agent inference service.

This module implements the main FastAPI application with:
- CORS configuration
- Health and readiness endpoints
- Request logging middleware
- Error handling middleware
"""

import time
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.common.logging import setup_logging, get_logger, log_request, log_error
from src.common.exceptions import (
    CarrierSelectionError,
    FeatureStoreError,
    ModelInferenceError,
)
from src.inference.health import HealthChecker


# Initialize logging
setup_logging()
logger = get_logger(__name__)


# Global health checker instance
health_checker: HealthChecker = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    
    Args:
        app: FastAPI application instance
    """
    # Startup
    global health_checker
    logger.info("Starting Carrier Selection Agent Inference Service")
    
    # Initialize health checker
    health_checker = HealthChecker()
    
    logger.info("Inference service started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Inference Service")


# Create FastAPI application
app = FastAPI(
    title="Carrier Selection Agent API",
    description="AI-driven logistics procurement engine for optimal carrier selection",
    version="1.0.0",
    lifespan=lifespan,
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8501",  # Streamlit dashboard
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Middleware
# ============================================================================

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """
    Middleware to log all API requests with timing information.
    
    Args:
        request: Incoming HTTP request
        call_next: Next middleware/handler in the chain
        
    Returns:
        HTTP response
    """
    # Record start time
    start_time = time.time()
    
    # Generate request ID
    request_id = f"{int(start_time * 1000)}"
    
    # Process request
    try:
        response = await call_next(request)
        
        # Calculate response time
        response_time_ms = (time.time() - start_time) * 1000
        
        # Log request
        log_request(
            logger,
            method=request.method,
            path=str(request.url.path),
            status_code=response.status_code,
            response_time_ms=response_time_ms,
            request_id=request_id,
        )
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response
        
    except Exception as e:
        # Calculate response time even for errors
        response_time_ms = (time.time() - start_time) * 1000
        
        # Log error
        log_error(
            logger,
            error=e,
            context={
                "method": request.method,
                "path": str(request.url.path),
                "request_id": request_id,
            },
        )
        
        # Log failed request
        log_request(
            logger,
            method=request.method,
            path=str(request.url.path),
            status_code=500,
            response_time_ms=response_time_ms,
            request_id=request_id,
            error=str(e),
        )
        
        # Re-raise to be handled by error handler
        raise


@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    """
    Middleware to handle errors and return consistent error responses.
    
    Args:
        request: Incoming HTTP request
        call_next: Next middleware/handler in the chain
        
    Returns:
        HTTP response
    """
    try:
        return await call_next(request)
    except Exception as e:
        # This will be caught by the exception handlers below
        raise


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(FeatureStoreError)
async def feature_store_error_handler(request: Request, exc: FeatureStoreError):
    """
    Handle Feature Store errors.
    
    Args:
        request: HTTP request
        exc: Feature Store exception
        
    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "error": {
                "code": "FEATURE_STORE_ERROR",
                "message": "Feature Store is currently unavailable",
                "details": {
                    "reason": str(exc)
                },
                "request_id": request.headers.get("X-Request-ID", "unknown"),
            }
        },
    )


@app.exception_handler(ModelInferenceError)
async def model_inference_error_handler(request: Request, exc: ModelInferenceError):
    """
    Handle model inference errors.
    
    Args:
        request: HTTP request
        exc: Model inference exception
        
    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "MODEL_INFERENCE_ERROR",
                "message": "Model inference failed",
                "details": {
                    "reason": str(exc)
                },
                "request_id": request.headers.get("X-Request-ID", "unknown"),
            }
        },
    )


@app.exception_handler(CarrierSelectionError)
async def carrier_selection_error_handler(request: Request, exc: CarrierSelectionError):
    """
    Handle general carrier selection errors.
    
    Args:
        request: HTTP request
        exc: Carrier selection exception
        
    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "CARRIER_SELECTION_ERROR",
                "message": "An error occurred during carrier selection",
                "details": {
                    "reason": str(exc)
                },
                "request_id": request.headers.get("X-Request-ID", "unknown"),
            }
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle all other unhandled exceptions.
    
    Args:
        request: HTTP request
        exc: Exception
        
    Returns:
        JSON error response
    """
    log_error(
        logger,
        error=exc,
        context={
            "method": request.method,
            "path": str(request.url.path),
        },
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "details": {
                    "reason": "Internal server error"
                },
                "request_id": request.headers.get("X-Request-ID", "unknown"),
            }
        },
    )


# ============================================================================
# Health Check Endpoints
# ============================================================================

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> Dict[str, str]:
    """
    Health check endpoint to verify service is running.
    
    This endpoint always returns 200 OK if the service is running.
    It does not check dependencies.
    
    Returns:
        Dictionary with status
    """
    return {"status": "healthy"}


@app.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check endpoint to verify service can handle requests.
    
    This endpoint checks that all dependencies are available:
    - Feature Store (offline and online)
    - Model Registry
    
    Returns:
        Dictionary with status and dependency checks
        
    Raises:
        HTTPException: If service is not ready (503)
    """
    global health_checker
    
    if health_checker is None:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "reason": "Health checker not initialized",
                "checks": {},
            },
        )
    
    # Perform readiness checks
    is_ready, checks = await health_checker.check_readiness()
    
    if is_ready:
        return {
            "status": "ready",
            "checks": checks,
        }
    else:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "checks": checks,
            },
        )


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/", status_code=status.HTTP_200_OK)
async def root() -> Dict[str, str]:
    """
    Root endpoint providing API information.
    
    Returns:
        Dictionary with API information
    """
    return {
        "service": "Carrier Selection Agent API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


# ============================================================================
# Carrier Recommendation Endpoint (Mock Implementation)
# ============================================================================

from src.common.models import CarrierRecommendationRequest, CarrierRecommendationResponse
from src.inference.mock_service import generate_mock_recommendation


@app.post("/recommend_carrier", status_code=status.HTTP_200_OK)
async def recommend_carrier(request: CarrierRecommendationRequest) -> CarrierRecommendationResponse:
    """
    Get carrier recommendation for a shipment (mock implementation).
    
    This is a temporary mock implementation to demonstrate the dashboard-API integration.
    The full implementation with ML models will be added in Task 17.2.
    
    Args:
        request: Carrier recommendation request with lane details and priorities
        
    Returns:
        Carrier recommendation response with scores and rankings
    """
    logger.info(
        "carrier_recommendation_requested",
        lane_id=request.lane_id,
        origin=request.origin,
        destination=request.destination,
        shipment_date=request.shipment_date.isoformat(),
    )
    
    # Generate mock recommendation
    mock_response = generate_mock_recommendation(
        lane_id=request.lane_id,
        origin=request.origin,
        destination=request.destination,
        shipment_date=request.shipment_date,
        priority_weights=request.priority_weights or {
            "cost_priority": 0.33,
            "reliability_priority": 0.33,
            "risk_priority": 0.34,
        }
    )
    
    # Convert to response model
    from src.common.models import CarrierScore
    
    carrier_ranking = [
        CarrierScore(**score) for score in mock_response["carrier_ranking"]
    ]
    
    response = CarrierRecommendationResponse(
        recommended_carrier=mock_response["recommended_carrier"],
        sla_probability=mock_response["sla_probability"],
        expected_cost=mock_response["expected_cost"],
        risk_score=mock_response["risk_score"],
        overall_score=mock_response["overall_score"],
        feature_explanation=mock_response["feature_explanation"],
        carrier_ranking=carrier_ranking
    )
    
    logger.info(
        "carrier_recommendation_generated",
        recommended_carrier=response.recommended_carrier,
        overall_score=response.overall_score,
    )
    
    return response
