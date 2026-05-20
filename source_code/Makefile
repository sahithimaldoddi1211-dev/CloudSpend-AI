# CloudSpend AI — Makefile

.PHONY: help build up down restart logs clean test

help:
	@echo ""
	@echo "  CloudSpend AI — Available Commands"
	@echo "  -----------------------------------"
	@echo "  make build     Build all Docker images"
	@echo "  make up        Start all services (detached)"
	@echo "  make down      Stop all services"
	@echo "  make restart   Restart all services"
	@echo "  make logs      Tail logs from all services"
	@echo "  make clean     Stop services and remove volumes (wipes DB)"
	@echo "  make test      Run full test suite (85 tests, no Docker needed)"
	@echo ""

build:
	docker-compose build

up:
	docker-compose up -d --build
	@echo ""
	@echo "  CloudSpend AI is running!"
	@echo "  Frontend  →  http://localhost:3000"
	@echo "  API docs  →  http://localhost:8000/docs"
	@echo "  Health    →  http://localhost:8000/health"
	@echo ""

down:
	docker-compose down

restart:
	docker-compose down
	docker-compose up -d --build

logs:
	docker-compose logs -f

clean:
	docker-compose down -v --remove-orphans
	@echo "All containers and volumes removed."

test:
	@echo "Installing test dependencies..."
	pip install fastapi uvicorn sqlalchemy "pydantic[email]" python-jose[cryptography] \
	    "passlib[bcrypt]" "bcrypt==4.0.1" scikit-learn numpy httpx pytest pytest-cov \
	    aiosqlite anthropic psycopg2-binary python-multipart --quiet --break-system-packages 2>/dev/null || true
	@echo "Running test suite..."
	cd backend && python -m pytest tests/ -v --tb=short
