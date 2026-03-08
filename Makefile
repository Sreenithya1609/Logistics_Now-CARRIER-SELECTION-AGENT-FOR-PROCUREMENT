.PHONY: help install test clean setup

help:
	@echo "Available commands:"
	@echo "  make setup      - Create virtual environment and install dependencies"
	@echo "  make install    - Install dependencies"
	@echo "  make test       - Run all tests"
	@echo "  make test-unit  - Run unit tests only"
	@echo "  make test-prop  - Run property tests only"
	@echo "  make api        - Run FastAPI inference service"
	@echo "  make dashboard  - Run Streamlit procurement dashboard"
	@echo "  make clean      - Remove generated files and caches"

setup:
	python -m venv venv
	@echo "Virtual environment created. Activate with:"
	@echo "  source venv/bin/activate  (Linux/Mac)"
	@echo "  venv\\Scripts\\activate     (Windows)"

install:
	pip install -r requirements.txt
	pip install -e .

test:
	pytest tests/ -v

test-unit:
	pytest tests/ -v -m unit

test-prop:
	pytest tests/ -v -m property

api:
	python run_api.py

dashboard:
	python run_dashboard.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".hypothesis" -exec rm -rf {} +
	rm -rf build/ dist/
