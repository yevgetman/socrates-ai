.PHONY: help install migrate run worker celery test clean format lint

help:
	@echo "Socrates - Adversarial LLM Framework"
	@echo ""
	@echo "Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make migrate    - Run database migrations"
	@echo "  make run        - Start Django development server"
	@echo "  make worker     - Start Celery worker"
	@echo "  make celery     - Start Celery with beat scheduler"
	@echo "  make test       - Run tests"
	@echo "  make format     - Format code with black"
	@echo "  make lint       - Lint code with flake8"
	@echo "  make clean      - Clean temporary files"
	@echo "  make setup      - Complete setup (install + migrate + superuser)"

install:
	pip install -r requirements.txt

migrate:
	python manage.py makemigrations
	python manage.py migrate

run:
	python manage.py runserver

worker:
	celery -A socrates worker -l info

celery:
	celery -A socrates worker -l info -B

test:
	pytest

format:
	black .

lint:
	flake8 .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage

setup: install migrate
	python manage.py createsuperuser

dev:
	@echo "Starting all services..."
	@echo "Terminal 1: Redis"
	@echo "Terminal 2: Celery worker"
	@echo "Terminal 3: Django server"
	@echo ""
	@echo "Run these commands in separate terminals:"
	@echo "  redis-server"
	@echo "  make worker"
	@echo "  make run"
