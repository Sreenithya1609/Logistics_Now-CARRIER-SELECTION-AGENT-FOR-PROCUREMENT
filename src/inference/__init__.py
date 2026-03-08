"""
Inference service for the Carrier Selection Agent.

This module provides the FastAPI application for real-time carrier recommendations.
"""

from src.inference.app import app

__all__ = ["app"]
