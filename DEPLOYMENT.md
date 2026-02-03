# Production Deployment Guide

## Overview

This guide covers deploying the Chemical Equipment Visualizer to production environments.

## Table of Contents
- [Backend Deployment](#backend-deployment)
- [Web Frontend Deployment](#web-frontend-deployment)
- [Database Setup](#database-setup)
- [Domain & SSL](#domain--ssl)
- [Deployment Options](#deployment-options)

---

## Backend Deployment

### Option 1: Deploy to Heroku (Easiest)

#### Prerequisites
```bash
# Install Heroku CLI
# Windows: https://devcenter.heroku.com/articles/heroku-cli
```

#### Steps
```bash
cd backend

# Create Procfile
echo "web: gunicorn chemical_equipment.wsgi:application --log-file -" > Procfile

# Create runtime.txt
echo "python-3.11.0" > runtime.txt

# Update requirements.txt
pip freeze > requirements.txt

# Add to requirements.txt:
# gunicorn==21.2.0
# whitenoise==6.6.0
# psycopg2-binary==2.9.9  # For PostgreSQL

# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set SECRET_KEY='your-production-secret-key'
heroku config:set DEBUG=False
heroku config:set ALLOWED_HOSTS='your-app-name.herokuapp.com'

# Add PostgreSQL
heroku addons:create heroku-postgresql:mini

# Deploy
git init
git add .
git commit -m "Initial commit"
git push heroku main

# Run migrations
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

### Option 2: Deploy to DigitalOcean/AWS/Azure

#### Install Dependencies on Server
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx

# Clone repository
git clone https://github.com/yourusername/CEPV.git
cd CEPV/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

#### Update Django Settings for Production
```python
# backend/chemical_equipment/settings.py

import os
from pathlib import Path

DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com', 'your-server-ip']

# Security settings
SECRET_KEY = os.environ.get('SECRET_KEY')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True

# Static files
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_URL = '/static/'

# WhiteNoise for static files
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add this
    # ... rest of middleware
]

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Database (use PostgreSQL for production)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

#### Create Gunicorn Service
```bash
sudo nano /etc/systemd/system/cepv-backend.service
```

```ini
[Unit]
Description=CEPV Django Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/CEPV/backend
Environment="PATH=/path/to/CEPV/backend/venv/bin"
Environment="SECRET_KEY=your-secret-key"
Environment="DEBUG=False"
ExecStart=/path/to/CEPV/backend/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/path/to/CEPV/backend/cepv.sock \
          chemical_equipment.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
# Start service
sudo systemctl start cepv-backend
sudo systemctl enable cepv-backend
sudo systemctl status cepv-backend
```

#### Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/cepv
```

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location /static/ {
        alias /path/to/CEPV/backend/staticfiles/;
    }

    location /media/ {
        alias /path/to/CEPV/backend/media/;
    }

    location / {
        proxy_pass http://unix:/path/to/CEPV/backend/cepv.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/cepv /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

---

## Web Frontend Deployment

### Option 1: Netlify (Easiest)

#### Steps
```bash
cd web-frontend

# Update API URL in src/services/api.js
const API_BASE_URL = 'https://your-backend-domain.com/api';

# Build
npm run build

# Deploy to Netlify
# 1. Go to https://app.netlify.com/
# 2. Drag & drop the 'build' folder
# OR
npm install -g netlify-cli
netlify deploy --prod
```

### Option 2: Vercel

```bash
cd web-frontend

# Update API URL
# Edit src/services/api.js with production backend URL

# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

### Option 3: Nginx on Same Server

```bash
cd web-frontend

# Update API URL
nano src/services/api.js
# Change: const API_BASE_URL = 'https://yourdomain.com/api';

# Build
npm run build

# Copy to web directory
sudo cp -r build/* /var/www/html/cepv/
```

Add to Nginx config:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /var/www/html/cepv;
        try_files $uri /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://unix:/path/to/CEPV/backend/cepv.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /admin/ {
        proxy_pass http://unix:/path/to/CEPV/backend/cepv.sock;
        proxy_set_header Host $host;
    }

    location /static/ {
        alias /path/to/CEPV/backend/staticfiles/;
    }
}
```

---

## Database Setup

### PostgreSQL (Recommended for Production)

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Create database
sudo -u postgres psql
CREATE DATABASE cepv_db;
CREATE USER cepv_user WITH PASSWORD 'secure_password';
ALTER ROLE cepv_user SET client_encoding TO 'utf8';
ALTER ROLE cepv_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE cepv_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE cepv_db TO cepv_user;
\q

# Update Django settings with database credentials
```

---

## Domain & SSL

### SSL Certificate with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already set up by certbot)
sudo certbot renew --dry-run
```

---

## Environment Variables

Create `.env` file:

```bash
# Backend .env
SECRET_KEY=your-super-secret-key-change-this
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

DB_NAME=cepv_db
DB_USER=cepv_user
DB_PASSWORD=secure_password
DB_HOST=localhost
DB_PORT=5432
```

---

## Quick Production Checklist

### Backend
- [ ] Set `DEBUG = False`
- [ ] Update `SECRET_KEY`
- [ ] Set `ALLOWED_HOSTS`
- [ ] Configure PostgreSQL
- [ ] Set up Gunicorn
- [ ] Configure Nginx
- [ ] Enable SSL/HTTPS
- [ ] Run `collectstatic`
- [ ] Run migrations
- [ ] Create superuser
- [ ] Set up backups

### Frontend
- [ ] Update API URL to production backend
- [ ] Build production bundle (`npm run build`)
- [ ] Deploy to hosting service
- [ ] Configure CORS on backend
- [ ] Test all features

### Security
- [ ] Enable HTTPS only
- [ ] Set secure cookies
- [ ] Configure CSRF protection
- [ ] Set up firewall
- [ ] Regular backups
- [ ] Monitor logs

---

## Docker Deployment (Alternative)

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: cepv_db
      POSTGRES_USER: cepv_user
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    command: gunicorn chemical_equipment.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - ./backend:/app
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://cepv_user:secure_password@db:5432/cepv_db
    depends_on:
      - db

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    depends_on:
      - backend

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

Deploy:
```bash
docker-compose up -d
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

---

## Monitoring & Maintenance

### Set up logging
```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/cepv/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

### Regular Backups
```bash
# PostgreSQL backup
pg_dump -U cepv_user cepv_db > backup_$(date +%Y%m%d).sql

# Restore
psql -U cepv_user cepv_db < backup_20260202.sql
```

---

## Cost Estimates

### Free Tier Options
- **Backend**: Heroku (Free tier) or Railway
- **Frontend**: Netlify or Vercel (Free tier)
- **Database**: Heroku PostgreSQL Hobby Dev (Free)
- **Total**: $0/month

### Budget Option
- **VPS**: DigitalOcean Droplet ($6/month)
- **Domain**: Namecheap ($10/year)
- **Total**: ~$7/month

### Professional
- **VPS**: DigitalOcean/AWS ($20-50/month)
- **Database**: Managed PostgreSQL ($15/month)
- **CDN**: CloudFlare (Free)
- **Total**: ~$35-65/month

---

## Support & Troubleshooting

Common issues:
1. **Static files not loading**: Run `python manage.py collectstatic`
2. **CORS errors**: Update `CORS_ALLOWED_ORIGINS` in settings
3. **Database connection**: Check credentials and firewall
4. **502 Bad Gateway**: Check Gunicorn service status

For more help: Check logs
```bash
# Django logs
sudo journalctl -u cepv-backend -f

# Nginx logs
sudo tail -f /var/log/nginx/error.log
```
