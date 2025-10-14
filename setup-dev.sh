#!/bin/bash

# Story Architect Development Setup Script

echo "🛠️  Setting up Story Architect for development..."

# Check if Python 3.11+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11 or later."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $REQUIRED_VERSION or later is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION found"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18 or later."
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2)
REQUIRED_NODE_VERSION="18"

if [ "$(printf '%s\n' "$REQUIRED_NODE_VERSION" "$NODE_VERSION" | sort -V | head -n1)" != "$REQUIRED_NODE_VERSION" ]; then
    echo "❌ Node.js $REQUIRED_NODE_VERSION or later is required. Found: $NODE_VERSION"
    exit 1
fi

echo "✅ Node.js $NODE_VERSION found"

# Setup backend
echo "🐍 Setting up Python backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

cd ..

# Setup frontend
echo "📦 Setting up Node.js frontend..."
cd frontend

# Install dependencies
echo "Installing Node.js dependencies..."
npm install

cd ..

# Setup database
echo "🗄️  Setting up database..."

# Start PostgreSQL with TimescaleDB and pgvector
echo "Starting PostgreSQL with TimescaleDB and pgvector..."
docker-compose up -d postgres redis

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
sleep 15

# Run database migrations
echo "Running database migrations..."
cd backend
source venv/bin/activate
python -c "
import asyncio
from app.core.database import init_db

async def setup_db():
    await init_db()
    print('Database initialized successfully')

asyncio.run(setup_db())
"

cd ..

echo ""
echo "🎉 Development setup complete!"
echo ""
echo "To start the development servers:"
echo "  Backend:  cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo ""
echo "Or use the Docker setup:"
echo "  ./start.sh"
echo ""
echo "Happy coding! 🚀"