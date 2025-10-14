#!/bin/bash

# Story Architect Application Startup Script
# Single command to spin up the entire application

set -e

echo "🚀 Story Architect Application Startup"
echo "======================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cat > .env << EOF
# AI Provider Configuration
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
LOCALAI_URL=
LOCALAI_BASE_URL=
OLLAMA_BASE_URL=
AI_PROVIDER=openai
AI_CACHE_TTL=3600

# Database Configuration (for unified container)
DATABASE_URL=postgresql://story_user:story_password@localhost:5432/story_architect
REDIS_URL=redis://localhost:6379

# Frontend Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
EOF
    echo "✅ Created .env file. Please edit it with your API keys."
fi

# Parse command line arguments
MODE="production"
INCLUDE_LOCALAI=false
INCLUDE_DEV=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --dev)
            MODE="development"
            INCLUDE_DEV=true
            shift
            ;;
        --localai)
            INCLUDE_LOCALAI=true
            shift
            ;;
        --help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --dev       Start in development mode with separate dev services"
            echo "  --localai   Include LocalAI service for local AI inference"
            echo "  --help      Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                    # Start production mode"
            echo "  $0 --dev             # Start development mode"
            echo "  $0 --localai         # Start with LocalAI"
            echo "  $0 --dev --localai   # Start development mode with LocalAI"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Build the docker-compose command
COMPOSE_CMD="docker-compose up --build -d"

if [ "$INCLUDE_LOCALAI" = true ]; then
    COMPOSE_CMD="$COMPOSE_CMD --profile localai"
fi

if [ "$INCLUDE_DEV" = true ]; then
    COMPOSE_CMD="$COMPOSE_CMD --profile dev"
fi

echo "🔧 Starting in $MODE mode..."
if [ "$INCLUDE_LOCALAI" = true ]; then
    echo "   - Including LocalAI service"
fi
if [ "$INCLUDE_DEV" = true ]; then
    echo "   - Including development services"
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || true

# Start the application
echo "🏗️ Building and starting containers..."
eval $COMPOSE_CMD

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if the main service is running
if docker-compose ps story-architect | grep -q "Up"; then
    echo ""
    echo "✅ Story Architect Application is running!"
    echo ""
    echo "🌐 Access the application at:"
    echo "   Frontend: http://localhost"
    echo "   API: http://localhost/api"
    echo "   Health Check: http://localhost/health"
    echo ""
    if [ "$INCLUDE_LOCALAI" = true ]; then
        echo "🤖 LocalAI: http://localhost:8080"
    fi
    if [ "$INCLUDE_DEV" = true ]; then
        echo "🗄️ Dev Database: localhost:5433"
        echo "🔴 Dev Redis: localhost:6380"
    fi
    echo ""
    echo "📊 View logs with: docker-compose logs -f"
    echo "🛑 Stop with: docker-compose down"
    echo ""
else
    echo "❌ Failed to start the application. Check logs with: docker-compose logs"
    exit 1
fi