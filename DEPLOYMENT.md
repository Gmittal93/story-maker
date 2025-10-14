# Story Architect - Deployment Guide

## Overview

This guide covers deploying the Story Architect application in various environments, from local development to production cloud deployment.

## Prerequisites

- Docker and Docker Compose
- Git
- Basic knowledge of web application deployment

## Local Development

### Quick Start

1. **Clone and setup:**
   ```bash
   git clone <repository-url>
   cd story-architect
   ./setup-dev.sh
   ```

2. **Start the application:**
   ```bash
   ./start.sh
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/api/docs

### Manual Development Setup

1. **Backend setup:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. **Frontend setup:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Database setup:**
   ```bash
   docker-compose up -d postgres redis
   # Wait for database to be ready
   # Run migrations (handled automatically on startup)
   ```

## Production Deployment

### Docker Compose (Recommended)

1. **Prepare environment:**
   ```bash
   cp .env.example .env
   # Edit .env with production values
   ```

2. **Configure production settings:**
   ```bash
   # .env
   DEBUG=false
   SECRET_KEY=your-super-secret-key-here
   DATABASE_URL=postgresql://user:password@postgres:5432/story_architect
   REDIS_URL=redis://redis:6379
   ALLOWED_HOSTS=["your-domain.com", "www.your-domain.com"]
   ```

3. **Deploy:**
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

### Cloud Deployment

#### AWS ECS

1. **Create ECS cluster:**
   ```bash
   aws ecs create-cluster --cluster-name story-architect
   ```

2. **Create task definition:**
   ```json
   {
     "family": "story-architect",
     "networkMode": "awsvpc",
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "1024",
     "memory": "2048",
     "containerDefinitions": [
       {
         "name": "backend",
         "image": "your-registry/story-architect-backend:latest",
         "portMappings": [{"containerPort": 8000}],
         "environment": [
           {"name": "DATABASE_URL", "value": "postgresql://..."},
           {"name": "REDIS_URL", "value": "redis://..."}
         ]
       }
     ]
   }
   ```

3. **Create service:**
   ```bash
   aws ecs create-service \
     --cluster story-architect \
     --service-name story-architect-service \
     --task-definition story-architect \
     --desired-count 1
   ```

#### Google Cloud Run

1. **Build and push images:**
   ```bash
   # Build backend
   docker build -t gcr.io/your-project/story-architect-backend ./backend
   docker push gcr.io/your-project/story-architect-backend

   # Build frontend
   docker build -t gcr.io/your-project/story-architect-frontend ./frontend
   docker push gcr.io/your-project/story-architect-frontend
   ```

2. **Deploy services:**
   ```bash
   # Deploy backend
   gcloud run deploy story-architect-backend \
     --image gcr.io/your-project/story-architect-backend \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated

   # Deploy frontend
   gcloud run deploy story-architect-frontend \
     --image gcr.io/your-project/story-architect-frontend \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

#### DigitalOcean App Platform

1. **Create app spec:**
   ```yaml
   # .do/app.yaml
   name: story-architect
   services:
   - name: backend
     source_dir: /backend
     github:
       repo: your-username/story-architect
       branch: main
     run_command: uvicorn main:app --host 0.0.0.0 --port 8080
     environment_slug: python
     instance_count: 1
     instance_size_slug: basic-xxs
     envs:
     - key: DATABASE_URL
       value: ${db.DATABASE_URL}
     - key: REDIS_URL
       value: ${redis.REDIS_URL}
   
   - name: frontend
     source_dir: /frontend
     github:
       repo: your-username/story-architect
       branch: main
     run_command: npm start
     environment_slug: node-js
     instance_count: 1
     instance_size_slug: basic-xxs
     envs:
     - key: NEXT_PUBLIC_API_URL
       value: ${backend.PUBLIC_URL}
   
   databases:
   - name: db
     engine: PG
     version: "13"
   
   - name: redis
     engine: REDIS
     version: "6"
   ```

2. **Deploy:**
   ```bash
   doctl apps create --spec .do/app.yaml
   ```

### Database Setup

#### PostgreSQL with TimescaleDB

1. **Install TimescaleDB:**
   ```bash
   # Ubuntu/Debian
   sudo apt install timescaledb-2-postgresql-13

   # CentOS/RHEL
   sudo yum install timescaledb-2-postgresql-13
   ```

2. **Enable extensions:**
   ```sql
   CREATE EXTENSION IF NOT EXISTS timescaledb;
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

3. **Create database:**
   ```sql
   CREATE DATABASE story_architect;
   CREATE USER story_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE story_architect TO story_user;
   ```

#### Managed Database Services

**AWS RDS:**
- Use PostgreSQL 13+ with TimescaleDB extension
- Enable pgvector extension
- Configure security groups for application access

**Google Cloud SQL:**
- Use PostgreSQL 13+ with TimescaleDB
- Enable pgvector extension
- Configure authorized networks

**DigitalOcean Managed Databases:**
- Use PostgreSQL 13+ with TimescaleDB
- Enable pgvector extension
- Configure trusted sources

### Redis Setup

#### Self-hosted Redis

1. **Install Redis:**
   ```bash
   # Ubuntu/Debian
   sudo apt install redis-server

   # CentOS/RHEL
   sudo yum install redis
   ```

2. **Configure Redis:**
   ```bash
   # /etc/redis/redis.conf
   bind 127.0.0.1
   port 6379
   requirepass your_redis_password
   ```

#### Managed Redis Services

**AWS ElastiCache:**
- Use Redis 6+ cluster
- Configure security groups
- Enable encryption in transit

**Google Cloud Memorystore:**
- Use Redis 6+ instance
- Configure authorized networks
- Enable AUTH

**DigitalOcean Managed Redis:**
- Use Redis 6+ cluster
- Configure trusted sources
- Enable AUTH

### Environment Configuration

#### Required Environment Variables

```bash
# Application
DEBUG=false
SECRET_KEY=your-super-secret-key-here
ALLOWED_HOSTS=["your-domain.com"]

# Database
DATABASE_URL=postgresql://user:password@host:port/database
REDIS_URL=redis://user:password@host:port

# AI Providers (optional)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
LOCALAI_URL=http://localhost:8080
AI_PROVIDER=openai

# File Storage
UPLOAD_DIR=/app/data/uploads
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=["image/jpeg", "image/png", "text/plain"]

# Performance
CACHE_TTL=3600
BATCH_SIZE=100
MAX_CONCURRENT_REQUESTS=10
```

#### Security Considerations

1. **Use strong secrets:**
   ```bash
   # Generate a strong secret key
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Configure CORS properly:**
   ```bash
   ALLOWED_HOSTS=["your-domain.com", "www.your-domain.com"]
   ```

3. **Use HTTPS in production:**
   - Configure SSL certificates
   - Redirect HTTP to HTTPS
   - Use secure cookies

4. **Database security:**
   - Use strong passwords
   - Enable SSL connections
   - Restrict network access
   - Regular backups

### Monitoring and Logging

#### Application Monitoring

1. **Health checks:**
   ```bash
   curl http://your-domain.com/health
   ```

2. **Log monitoring:**
   ```bash
   # Docker Compose
   docker-compose logs -f

   # Kubernetes
   kubectl logs -f deployment/story-architect-backend
   ```

3. **Metrics collection:**
   - Use Prometheus for metrics
   - Configure Grafana dashboards
   - Set up alerting

#### Database Monitoring

1. **PostgreSQL monitoring:**
   - Enable query logging
   - Monitor connection counts
   - Track slow queries

2. **TimescaleDB monitoring:**
   - Monitor hypertable performance
   - Track compression ratios
   - Monitor retention policies

### Backup and Recovery

#### Database Backups

1. **Automated backups:**
   ```bash
   # Daily backup script
   #!/bin/bash
   pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql
   ```

2. **Point-in-time recovery:**
   - Enable WAL archiving
   - Configure backup retention
   - Test recovery procedures

#### Application Backups

1. **File storage backups:**
   ```bash
   # Backup uploads directory
   tar -czf uploads_$(date +%Y%m%d).tar.gz /app/data/uploads
   ```

2. **Configuration backups:**
   - Version control all configs
   - Document all changes
   - Test configuration changes

### Scaling

#### Horizontal Scaling

1. **Load balancing:**
   - Use nginx or HAProxy
   - Configure sticky sessions if needed
   - Monitor backend health

2. **Database scaling:**
   - Use read replicas for queries
   - Implement connection pooling
   - Consider database sharding

3. **Caching:**
   - Use Redis for session storage
   - Implement application-level caching
   - Use CDN for static assets

#### Vertical Scaling

1. **Resource monitoring:**
   - Monitor CPU usage
   - Track memory consumption
   - Monitor disk I/O

2. **Performance tuning:**
   - Optimize database queries
   - Tune PostgreSQL settings
   - Optimize application code

### Troubleshooting

#### Common Issues

1. **Database connection errors:**
   - Check connection string
   - Verify network connectivity
   - Check authentication credentials

2. **AI features not working:**
   - Verify API keys
   - Check network connectivity
   - Review error logs

3. **Performance issues:**
   - Check database query performance
   - Monitor resource usage
   - Review application logs

#### Debug Mode

1. **Enable debug logging:**
   ```bash
   DEBUG=true
   LOG_LEVEL=debug
   ```

2. **Database query logging:**
   ```sql
   -- Enable query logging
   ALTER SYSTEM SET log_statement = 'all';
   SELECT pg_reload_conf();
   ```

### Maintenance

#### Regular Tasks

1. **Database maintenance:**
   - Vacuum and analyze tables
   - Update statistics
   - Clean up old data

2. **Application updates:**
   - Update dependencies
   - Apply security patches
   - Test new features

3. **Monitoring:**
   - Review logs regularly
   - Check system health
   - Update monitoring dashboards

#### Security Updates

1. **Dependency updates:**
   ```bash
   # Backend
   pip install --upgrade -r requirements.txt

   # Frontend
   npm audit fix
   ```

2. **System updates:**
   - Update base images
   - Apply OS patches
   - Update Docker images

### Support

For deployment issues:

1. Check the logs first
2. Review this documentation
3. Check the GitHub issues
4. Create a new issue with:
   - Environment details
   - Error messages
   - Steps to reproduce

### Production Checklist

- [ ] Environment variables configured
- [ ] Database properly set up with extensions
- [ ] Redis configured and accessible
- [ ] SSL certificates installed
- [ ] CORS properly configured
- [ ] Monitoring set up
- [ ] Backups configured
- [ ] Security measures in place
- [ ] Performance testing completed
- [ ] Documentation updated