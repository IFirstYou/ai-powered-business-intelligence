.PHONY: install install-dev test lint format clean run run-api docker-build docker-up docker-down help

PYTHON := python
PIP := pip
STREAMLIT := streamlit
UVICORN := uvicorn

help:
	@echo "AI-BI Platform - Development Commands"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  install      Install production dependencies"
	@echo "  install-dev  Install development dependencies"
	@echo "  test         Run test suite"
	@echo "  lint         Run linters (flake8, mypy)"
	@echo "  format       Format code with black and isort"
	@echo "  clean        Remove cache and build artifacts"
	@echo "  run          Start Streamlit dashboard"
	@echo "  run-api      Start FastAPI server"
	@echo "  docker-build Build Docker image"
	@echo "  docker-up    Start Docker containers"
	@echo "  docker-down  Stop Docker containers"

install:
	$(PIP) install -r requirements.txt

install-dev:
	$(PIP) install -r requirements.txt
	$(PIP) install -e ".[dev]"
	pre-commit install

test:
	pytest tests/ -v --cov=. --cov-report=term-missing

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

lint:
	flake8 . --max-line-length=120 --ignore=E501,W503
	mypy core llm knowledge apps api safety --ignore-missing-imports

format:
	black .
	isort .

format-check:
	black --check .
	isort --check-only .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf build/ dist/ *.egg-info/ .coverage coverage.xml

run:
	$(STREAMLIT) run apps/dashboard/main.py --server.port=8501

run-api:
	$(UVICORN) api.routes:app --reload --host 0.0.0.0 --port 8000

docker-build:
	docker build -t ai-bi-platform:latest -f deployment/docker/Dockerfile .

docker-up:
	docker-compose -f deployment/docker/docker-compose.yml up -d

docker-down:
	docker-compose -f deployment/docker/docker-compose.yml down

logs:
	docker-compose -f deployment/docker/docker-compose.yml logs -f
