"""
Script to run the Carrier Selection Agent API server.

Usage:
    python run_api.py
    
Or with uvicorn directly:
    uvicorn src.inference.app:app --host 0.0.0.0 --port 8000 --reload
"""

import uvicorn

from src.common.config import get_config


def main():
    """Run the FastAPI application."""
    # Load configuration
    config = get_config("system")
    api_config = config.get("api", {})
    
    # Get configuration values
    host = api_config.get("host", "0.0.0.0")
    port = api_config.get("port", 8000)
    workers = api_config.get("workers", 1)
    
    # Run the server
    uvicorn.run(
        "src.inference.app:app",
        host=host,
        port=port,
        workers=workers,
        log_level="info",
        access_log=True,
    )


if __name__ == "__main__":
    main()
