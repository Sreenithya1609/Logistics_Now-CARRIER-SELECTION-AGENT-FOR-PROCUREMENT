"""Setup script for carrier selection agent."""

from setuptools import setup, find_packages

setup(
    name="carrier-selection-agent",
    version="0.1.0",
    description="AI-driven logistics procurement engine for optimal carrier selection",
    author="Procurement Team",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
    install_requires=[
        "fastapi>=0.104.1",
        "uvicorn[standard]>=0.24.0",
        "pydantic>=2.5.0",
        "pandas>=2.1.3",
        "numpy>=1.26.2",
        "scikit-learn>=1.3.2",
        "xgboost>=2.0.2",
        "lightgbm>=4.1.0",
        "shap>=0.43.0",
        "ortools>=9.8.3296",
        "redis>=5.0.1",
        "psycopg2-binary>=2.9.9",
        "sqlalchemy>=2.0.23",
        "pytest>=7.4.3",
        "pytest-asyncio>=0.21.1",
        "hypothesis>=6.92.1",
        "pyyaml>=6.0.1",
        "python-dotenv>=1.0.0",
        "structlog>=23.2.0",
        "prometheus-client>=0.19.0",
        "python-jose[cryptography]>=3.3.0",
        "passlib[bcrypt]>=1.7.4",
        "python-multipart>=0.0.6",
        "python-dateutil>=2.8.2",
    ],
    extras_require={
        "dev": [
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "isort>=5.12.0",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
