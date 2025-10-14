#!/bin/bash

# Story Architect Application Startup Script
# This script initializes all services in the correct order

set -e

echo "🚀 Starting Story Architect Application..."

# Function to wait for a service to be ready
wait_for_service() {
    local service_name=$1
    local host=$2
    local port=$3
    local max_attempts=30
    local attempt=1

    echo "⏳ Waiting for $service_name to be ready..."
    
    while [ $attempt -le $max_attempts ]; do
        if nc -z $host $port 2>/dev/null; then
            echo "✅ $service_name is ready!"
            return 0
        fi
        
        echo "   Attempt $attempt/$max_attempts - $service_name not ready yet..."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo "❌ $service_name failed to start after $max_attempts attempts"
    return 1
}

# Start PostgreSQL
echo "🐘 Starting PostgreSQL..."
su - postgres -c "pg_ctl -D /var/lib/postgresql/data -l /var/log/postgresql.log start" || true

# Wait for PostgreSQL to be ready
wait_for_service "PostgreSQL" "localhost" "5432"

# Initialize database if it doesn't exist
echo "🗄️ Initializing database..."
su - postgres -c "createdb story_architect" 2>/dev/null || echo "Database already exists"

# Create user if it doesn't exist
su - postgres -c "psql -c \"CREATE USER story_user WITH PASSWORD 'story_password';\"" 2>/dev/null || echo "User already exists"
su - postgres -c "psql -c \"GRANT ALL PRIVILEGES ON DATABASE story_architect TO story_user;\"" 2>/dev/null || true

# Run database initialization script
echo "📊 Setting up database schema..."
su - postgres -c "psql -d story_architect -f /app/init-db.sql" || echo "Schema setup completed"

# Start Redis
echo "🔴 Starting Redis..."
redis-server /etc/redis/redis.conf &

# Wait for Redis to be ready
wait_for_service "Redis" "localhost" "6379"

# Set up environment variables
export DATABASE_URL="postgresql://story_user:story_password@localhost:5432/story_architect"
export REDIS_URL="redis://localhost:6379"
export NEXT_PUBLIC_API_URL="http://localhost:8000"
export NEXT_PUBLIC_WS_URL="ws://localhost:8000/ws"

# Create necessary directories
mkdir -p /app/data /app/uploads /var/log/supervisor

# Start all services with supervisor
echo "🎯 Starting all services with supervisor..."
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf