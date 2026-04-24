.PHONY: help install dev build test migrate shell clean docker-up docker-down docker-build lint

help:
	@echo "BMI University Management System - Available Commands"
	@echo "======================================================"
	@echo "make install       - Install Python and Node dependencies"
	@echo "make dev           - Start development servers (backend + frontend)"
	@echo "make build         - Build frontend for production"
	@echo "make test          - Run all tests"
	@echo "make migrate       - Run Django migrations"
	@echo "make shell         - Open Django shell"
	@echo "make superuser     - Create Django superuser"
	@echo "make clean         - Clean build artifacts and caches"
	@echo "make docker-up     - Start all Docker containers"
	@echo "make docker-down   - Stop all Docker containers"
	@echo "make docker-build  - Rebuild Docker images"
	@echo "make lint          - Run linting (Python + JavaScript)"

# Development Commands
install:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

dev:
	@echo "Starting development servers..."
	@echo "Backend will run on http://localhost:8000"
	@echo "Frontend will run on http://localhost:5173"
	cd backend && python manage.py runserver &
	cd frontend && npm run dev

build:
	@echo "Building frontend for production..."
	cd frontend && npm run build

test:
	@echo "Running backend tests..."
	cd backend && python manage.py test
	@echo "Running frontend tests..."
	cd frontend && npm test

migrate:
	@echo "Running Django migrations..."
	cd backend && python manage.py migrate

shell:
	@echo "Opening Django shell..."
	cd backend && python manage.py shell

superuser:
	@echo "Creating Django superuser..."
	cd backend && python manage.py createsuperuser

collectstatic:
	@echo "Collecting static files..."
	cd backend && python manage.py collectstatic --noinput

clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	cd frontend && rm -rf dist node_modules/.cache 2>/dev/null || true
	@echo "Clean complete"

# Docker Commands
docker-up:
	@echo "Starting Docker containers..."
	docker-compose up -d

docker-down:
	@echo "Stopping Docker containers..."
	docker-compose down

docker-build:
	@echo "Building Docker images..."
	docker-compose build --no-cache

docker-logs:
	@echo "Showing Docker logs..."
	docker-compose logs -f

docker-shell:
	@echo "Opening shell in backend container..."
	docker-compose exec backend sh

# Database Commands
db-backup:
	@echo "Creating database backup..."
	pg_dump -h localhost -U bmiuser -d bmi_ums > backup_$(shell date +%Y%m%d_%H%M%S).sql

db-restore:
	@echo "Restoring database from backup..."
	@echo "Usage: make db-restore FILE=backup_file.sql"
	psql -h localhost -U bmiuser -d bmi_ums < $(FILE)

# Utility Commands
lint:
	@echo "Running Python linting..."
	cd backend && flake8 . --exclude=migrations,venv,__pycache__ --max-line-length=120
	@echo "Running JavaScript linting..."
	cd frontend && npm run lint

format:
	@echo "Formatting Python code..."
	cd backend && black . --exclude=migrations,venv
	@echo "Formatting JavaScript code..."
	cd frontend && npm run format

seed:
	@echo "Seeding database with sample data..."
	cd backend && python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@bmi.edu', 'admin123'); print('Superuser ready')"

# Production Commands
production-setup:
	@echo "Setting up production environment..."
	cp .env.example .env
	@echo "Please edit .env with production values"

production-deploy:
	@echo "Deploying to production..."
	cd backend && python manage.py migrate
	cd backend && python manage.py collectstatic --noinput
	cd frontend && npm install
	cd frontend && npm run build
	@echo "Production build complete"
