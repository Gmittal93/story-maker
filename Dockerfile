# Multi-stage Dockerfile for Story Architect Application
# This creates a single container that can run all services

FROM node:18-alpine AS frontend-builder

# Set working directory for frontend
WORKDIR /app/frontend

# Copy frontend package files
COPY frontend/package*.json ./

# Install frontend dependencies
RUN npm ci --only=production

# Copy frontend source code
COPY frontend/ ./

# Build the frontend application
RUN npm run build

# Main application stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    git \
    wget \
    gnupg2 \
    software-properties-common \
    redis-server \
    postgresql-client \
    supervisor \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# Install PostgreSQL
RUN wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | apt-key add - \
    && echo "deb http://apt.postgresql.org/pub/repos/apt/ $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list \
    && apt-get update \
    && apt-get install -y postgresql-15 postgresql-contrib-15 postgresql-15-pgvector \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy backend requirements and install Python dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application
COPY backend/ ./backend/

# Copy built frontend from builder stage
COPY --from=frontend-builder /app/frontend/.next ./frontend/.next
COPY --from=frontend-builder /app/frontend/public ./frontend/public
COPY --from=frontend-builder /app/frontend/package*.json ./frontend/
COPY frontend/next.config.js ./frontend/
COPY frontend/tailwind.config.js ./frontend/
COPY frontend/postcss.config.js ./frontend/

# Install frontend production dependencies
WORKDIR /app/frontend
RUN npm ci --only=production

# Go back to app directory
WORKDIR /app

# Copy database initialization script
COPY init-db.sql ./

# Copy configuration files
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY docker/nginx.conf /etc/nginx/nginx.conf
COPY docker/start-services.sh ./
RUN chmod +x start-services.sh

# Create necessary directories
RUN mkdir -p /app/data /app/uploads /var/log/supervisor /var/run/postgresql

# Set up PostgreSQL
RUN chown -R postgres:postgres /var/run/postgresql /var/lib/postgresql
RUN su - postgres -c "initdb -D /var/lib/postgresql/data"

# Configure PostgreSQL
RUN echo "host all all 0.0.0.0/0 md5" >> /var/lib/postgresql/data/pg_hba.conf
RUN echo "listen_addresses = '*'" >> /var/lib/postgresql/data/postgresql.conf
RUN echo "port = 5432" >> /var/lib/postgresql/data/postgresql.conf

# Configure Redis
RUN echo "bind 0.0.0.0" >> /etc/redis/redis.conf
RUN echo "port 6379" >> /etc/redis/redis.conf
RUN echo "daemonize yes" >> /etc/redis/redis.conf

# Expose only the necessary ports
EXPOSE 80 443

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost/health || exit 1

# Start all services
CMD ["./start-services.sh"]