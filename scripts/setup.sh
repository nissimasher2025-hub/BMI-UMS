#!/bin/bash

# BMI University Management System - Setup Script
# This script sets up the development environment for BMI-UMS

set -e

echo "=========================================="
echo "BMI-UMS Development Environment Setup"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.10+ and try again.${NC}"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}Node.js is not installed. Please install Node.js 18+ and try again.${NC}"
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo -e "${RED}npm is not installed. Please install npm and try again.${NC}"
    exit 1
fi

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}PostgreSQL is not installed. You can use Docker for database.${NC}"
    USE_DOCKER=true
else
    USE_DOCKER=false
fi

echo -e "${GREEN}All required tools are installed!${NC}"
echo ""

# Create Python virtual environment
echo "Creating Python virtual environment..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
cd ..
if [ ! -f "backend/.env" ]; then
    echo "Creating backend .env file..."
    cp .env.example backend/.env
    echo -e "${YELLOW}Please edit backend/.env with your configuration${NC}"
fi

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
cd frontend
npm install

# Create .env file if it doesn't exist
cd ..
if [ ! -f "frontend/.env" ]; then
    echo "Creating frontend .env file..."
    echo "VITE_API_BASE_URL=http://localhost:8000/api" > frontend/.env
fi

echo ""
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Review and edit backend/.env with your database configuration"
echo "2. Run database migrations: cd backend && python manage.py migrate"
echo "3. Create superuser: cd backend && python manage.py createsuperuser"
echo "4. Start development servers: make dev"
echo ""
echo "Or use Docker: make docker-up"
echo ""
