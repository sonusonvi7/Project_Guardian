# Project Guardian Deployment Guide

## Overview
This guide covers deploying Project Guardian to various cloud platforms and environments.

## Prerequisites

### Required Services
- MongoDB database
- Redis cache (optional)
- Domain name (for production)
- SSL certificate (for HTTPS)

### Environment Variables
Ensure all required environment variables are set:
```env
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
JWT_SECRET_KEY=your-production-jwt-secret
MONGODB_URI=mongodb://your-mongo-host:27017/project_guardian
REDIS_URL=redis://your-redis-host:6379/0
DISCORD_CLIENT_ID=your-discord-client-id
DISCORD_CLIENT_SECRET=your-discord-client-secret
INSTAGRAM_CLIENT_ID=your-instagram-client-id
INSTAGRAM_CLIENT_SECRET=your-instagram-client-secret
```

## Docker Deployment

### 1. Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

### 2. Create docker-compose.yml
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - MONGODB_URI=mongodb://mongo:27017/project_guardian
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - mongo
      - redis
    volumes:
      - ./backend/ml_models:/app/ml_models

  mongo:
    image: mongo:4.4
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  mongo_data:
  redis_data:
```

### 3. Deploy with Docker Compose
```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Scale backend service
docker-compose up -d --scale backend=3
```

## Cloud Platform Deployment

### AWS Deployment

#### Using Elastic Beanstalk
1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize EB Application**
```bash
cd backend
eb init project-guardian
eb create production
```

3. **Configure Environment**
```bash
eb setenv MONGODB_URI=mongodb://your-mongo-host:27017/project_guardian
eb setenv SECRET_KEY=your-secret-key
```

4. **Deploy**
```bash
eb deploy
```

#### Using ECS with Fargate
1. **Create ECS Task Definition**
```json
{
  "family": "project-guardian",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "your-account.dkr.ecr.region.amazonaws.com/project-guardian:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "MONGODB_URI",
          "value": "mongodb://your-mongo-host:27017/project_guardian"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/project-guardian",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

2. **Create ECS Service**
```bash
aws ecs create-service \
  --cluster your-cluster \
  --service-name project-guardian \
  --task-definition project-guardian:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345],assignPublicIp=ENABLED}"
```

### Google Cloud Platform

#### Using App Engine
1. **Create app.yaml**
```yaml
runtime: python39

env_variables:
  MONGODB_URI: mongodb://your-mongo-host:27017/project_guardian
  SECRET_KEY: your-secret-key

automatic_scaling:
  min_instances: 1
  max_instances: 10

handlers:
- url: /.*
  script: auto
```

2. **Deploy**
```bash
gcloud app deploy
```

#### Using Cloud Run
1. **Build and Push Container**
```bash
gcloud builds submit --tag gcr.io/your-project/project-guardian
```

2. **Deploy to Cloud Run**
```bash
gcloud run deploy project-guardian \
  --image gcr.io/your-project/project-guardian \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Heroku Deployment

1. **Create Procfile**
```
web: gunicorn --bind 0.0.0.0:$PORT --workers 4 app:app
```

2. **Create requirements.txt**
```
Flask==2.3.3
gunicorn==21.2.0
# ... other dependencies
```

3. **Deploy**
```bash
# Install Heroku CLI
# Login to Heroku
heroku login

# Create app
heroku create project-guardian

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key
heroku config:set MONGODB_URI=mongodb://your-mongo-host:27017/project_guardian

# Deploy
git push heroku main
```

## Database Setup

### MongoDB Atlas (Recommended)
1. **Create Cluster**
   - Go to https://cloud.mongodb.com/
   - Create new cluster
   - Choose region and tier

2. **Configure Access**
   - Create database user
   - Whitelist IP addresses
   - Get connection string

3. **Update Environment**
```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/project_guardian
```

### Self-Hosted MongoDB
1. **Install MongoDB**
```bash
# Ubuntu/Debian
sudo apt-get install mongodb

# CentOS/RHEL
sudo yum install mongodb-server
```

2. **Configure Security**
```bash
# Enable authentication
sudo systemctl start mongodb
mongo
use admin
db.createUser({user: "admin", pwd: "password", roles: ["userAdminAnyDatabase"]})
```

3. **Create Database**
```bash
mongo -u admin -p
use project_guardian
db.createUser({user: "appuser", pwd: "apppassword", roles: ["readWrite"]})
```

## Mobile App Deployment

### Android App Store

1. **Generate Signed APK**
```bash
cd android
./gradlew assembleRelease
```

2. **Create App Bundle**
```bash
./gradlew bundleRelease
```

3. **Upload to Google Play Console**
   - Go to https://play.google.com/console
   - Create new app
   - Upload AAB file
   - Complete store listing

### iOS App Store

1. **Archive App**
```bash
cd ios
xcodebuild -workspace ProjectGuardian.xcworkspace \
  -scheme ProjectGuardian \
  -configuration Release \
  -archivePath ProjectGuardian.xcarchive \
  archive
```

2. **Upload to App Store**
   - Open Xcode
   - Go to Window > Organizer
   - Select archive
   - Click "Distribute App"
   - Choose "App Store Connect"

## Monitoring and Logging

### Application Monitoring

#### Using New Relic
1. **Install Agent**
```bash
pip install newrelic
```

2. **Configure**
```python
import newrelic.agent
newrelic.agent.initialize('newrelic.ini')
```

#### Using DataDog
1. **Install Agent**
```bash
pip install datadog
```

2. **Configure**
```python
from datadog import initialize, statsd

initialize(api_key='your-api-key', app_key='your-app-key')
```

### Log Management

#### Using ELK Stack
1. **Deploy ELK Stack**
```yaml
# docker-compose.yml
version: '3.8'
services:
  elasticsearch:
    image: elasticsearch:7.14.0
    environment:
      - discovery.type=single-node
    ports:
      - "9200:9200"

  logstash:
    image: logstash:7.14.0
    ports:
      - "5044:5044"

  kibana:
    image: kibana:7.14.0
    ports:
      - "5601:5601"
```

2. **Configure Log Shipping**
```python
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger()
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

## Security Configuration

### SSL/TLS Setup

#### Using Let's Encrypt
```bash
# Install Certbot
sudo apt-get install certbot

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com

# Configure nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Firewall Configuration
```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# iptables
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
iptables -A INPUT -j DROP
```

## Backup and Recovery

### Database Backup
```bash
# MongoDB backup
mongodump --uri="mongodb://username:password@host:port/database" --out=/backup/

# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
mongodump --uri="$MONGODB_URI" --out="/backup/mongodb_$DATE"
find /backup -name "mongodb_*" -mtime +7 -delete
```

### Application Backup
```bash
# Backup application data
tar -czf app_backup_$(date +%Y%m%d).tar.gz /app/data

# Backup configuration
cp -r /app/config /backup/config_$(date +%Y%m%d)
```

## Scaling

### Horizontal Scaling
```bash
# Docker Swarm
docker swarm init
docker service create --name project-guardian --replicas 3 -p 5000:5000 project-guardian

# Kubernetes
kubectl create deployment project-guardian --image=project-guardian:latest
kubectl scale deployment project-guardian --replicas=5
```

### Load Balancing
```nginx
upstream backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend;
    }
}
```

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check MongoDB service status
   - Verify connection string
   - Check network connectivity

2. **Memory Issues**
   - Monitor memory usage
   - Optimize ML model loading
   - Implement caching

3. **Performance Issues**
   - Enable database indexing
   - Implement connection pooling
   - Use CDN for static assets

### Health Checks
```python
@app.route('/health')
def health_check():
    try:
        # Check database connection
        db.command('ping')
        
        # Check ML models
        if not toxic_detector.model:
            raise Exception("ML models not loaded")
            
        return {'status': 'healthy'}, 200
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 500
```

## Maintenance

### Regular Tasks
- Monitor disk space
- Update dependencies
- Review security logs
- Backup data
- Performance optimization

### Updates
```bash
# Update application
git pull origin main
docker-compose down
docker-compose up -d --build

# Update dependencies
pip install -r requirements.txt --upgrade
```

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment variables
3. Test database connectivity
4. Check service status
5. Contact development team
