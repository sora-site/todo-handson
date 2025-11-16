#!/bin/bash

# ToDo Handson Project Setup Script
# This script sets up the development environment for both backend and frontend

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  ToDo App Development Setup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if Python is installed
echo -e "${YELLOW}[1/8] Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2)
echo -e "${GREEN} Python $PYTHON_VERSION is installed${NC}"
echo ""

# Check if Node.js is installed
echo -e "${YELLOW}[2/8] Checking Node.js installation...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}Error: Node.js is not installed. Please install Node.js 18 or higher.${NC}"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN} Node.js $NODE_VERSION is installed${NC}"
echo ""

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo -e "${RED}Error: npm is not installed.${NC}"
    exit 1
fi

NPM_VERSION=$(npm --version)
echo -e "${GREEN} npm $NPM_VERSION is installed${NC}"
echo ""

# Setup Backend
echo -e "${YELLOW}[3/8] Setting up Backend (Python/FastAPI)...${NC}"
cd backend

# Create Python virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN} Virtual environment created${NC}"
else
    echo -e "${GREEN} Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo -e "${YELLOW}[4/8] Installing Python dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN} Python dependencies installed${NC}"
echo ""

# Create .env file if it doesn't exist
echo -e "${YELLOW}[5/8] Setting up backend environment variables...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN} Created .env file from .env.example${NC}"
    echo -e "${YELLOW}  Please update .env file with your actual configuration${NC}"
else
    echo -e "${GREEN} .env file already exists${NC}"
fi
echo ""

cd ..

# Setup Frontend
echo -e "${YELLOW}[6/8] Setting up Frontend (Next.js/React)...${NC}"
cd frontend

# Install Node.js dependencies
echo -e "${YELLOW}[7/8] Installing Node.js dependencies...${NC}"
npm install
echo -e "${GREEN} Node.js dependencies installed${NC}"
echo ""

# Create .env.local file if it doesn't exist
echo -e "${YELLOW}[8/8] Setting up frontend environment variables...${NC}"
if [ ! -f ".env.local" ]; then
    cp .env.local.example .env.local
    echo -e "${GREEN} Created .env.local file from .env.local.example${NC}"
    echo -e "${YELLOW}  Please update .env.local file if needed${NC}"
else
    echo -e "${GREEN} .env.local file already exists${NC}"
fi
echo ""

cd ..

# Final instructions
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN} Setup completed successfully!${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo ""
echo -e "1. Update environment variables:"
echo -e "   - ${BLUE}backend/.env${NC}"
echo -e "   - ${BLUE}frontend/.env.local${NC}"
echo ""
echo -e "2. Start the development servers:"
echo ""
echo -e "   ${YELLOW}Backend (FastAPI):${NC}"
echo -e "   cd backend"
echo -e "   source venv/bin/activate"
echo -e "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo -e "   ${YELLOW}Frontend (Next.js):${NC}"
echo -e "   cd frontend"
echo -e "   npm run dev"
echo ""
echo -e "   ${YELLOW}Or use Docker Compose:${NC}"
echo -e "   docker-compose up -d"
echo ""
echo -e "${GREEN}Happy coding! =€${NC}"
