# BMI-UMS Deployment Guide

This guide covers deployment options for the BMI University Management System.

## Table of Contents

- [Quick Start with Docker](#quick-start-with-docker)
- [Manual Deployment](#manual-deployment)
- [Production Deployment](#production-deployment)
- [Environment Variables](#environment-variables)
- [Database Setup](#database-setup)
- [SSL/TLS Configuration](#ssltls-configuration)

## Quick Start with Docker

The fastest way to get started:

```bash
# Clone the repository
git clone <repository-url>
cd bmi-ums

# Start all services
docker-compose up -d

# Run migrations and create superuser
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000/api
# Django Admin: http://localhost:8000/admin
```

### Docker Services

- **db**: PostgreSQL 16 database
- **redis**: Redis for caching and sessions
- **backend**: Django application
- **frontend**: React + Vite development server
- **nginx** (optional): Reverse proxy for production

## Manual Deployment

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 16+
- Redis 7+

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../.env.example .env
# Edit .env with your configuration

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Start server
python manage.py runserver
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment
echo "VITE_API_BASE_URL=http://localhost:8000/api" > .env

# Start development server
npm run dev

# Build for production
npm run build
```

## Production Deployment

### 1. Environment Configuration

Create a `.env` file in the project root:

```env
# Production settings
DEBUG=False
SECRET_KEY=your-secure-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com

# Database
DB_NAME=bmi_ums_prod
DB_USER=bmiuser
DB_PASSWORD=secure-password-here
DB_HOST=your-db-host
DB_PORT=5432

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@bmi.edu
```

### 2. Docker Production Deployment

```bash
# Build and start production containers
docker-compose -f docker-compose.yml up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Collect static files
docker-compose exec backend python manage.py collectstatic --noinput
```

### 3. Manual Production Deployment

#### Backend

```bash
cd backend
source venv/bin/activate

# Install production dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static
python manage.py collectstatic --noinput

# Run with Gunicorn
gunicorn bmi_ums.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --threads 2 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile -
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm ci

# Build for production
npm run build

# Serve with nginx or copy to static server
```

### 4. Systemd Service (Linux)

Create `/etc/systemd/system/bmi-ums.service`:

```ini
[Unit]
Description=BMI-UMS Django Application
After=network.target

[Service]
Type=simple
User=bmiuser
Group=bmiuser
WorkingDirectory=/opt/bmi-ums/backend
Environment=DJANGO_SETTINGS_MODULE=bmi_ums.settings
Environment=DATABASE_URL=postgres://bmiuser:password@localhost:5432/bmi_ums
ExecStart=/opt/bmi-ums/backend/venv/bin/gunicorn bmi_ums.wsgi:application --bind 0.0.0.0:8000
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable bmi-ums
sudo systemctl start bmi-ums
```

## Database Setup

### PostgreSQL

```bash
# Create database
sudo -u postgres createdb bmi_ums

# Create user
sudo -u postgres createuser bmiuser --pwprompt

# Grant privileges
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE bmi_ums TO bmiuser;"

# Backup
docker-compose exec db pg_dump -U bmiuser bmi_ums > backup.sql

# Restore
docker-compose exec -T db psql -U bmiuser -d bmi_ums < backup.sql
```

### Redis

Redis is used for caching and session storage. Default configuration works for most deployments.

## SSL/TLS Configuration

### Using Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

### Nginx SSL Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # SSL settings
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # ... rest of configuration
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

## Health Checks

The application includes health check endpoints:

- Backend: `GET /api/health/`
- Frontend: Built-in in App.jsx

## Monitoring

### Log Aggregation

```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Log rotation (add to crontab)
0 0 * * * docker system prune -f
```

### Performance Monitoring

Consider adding:
- Sentry for error tracking
- Prometheus + Grafana for metrics
- Uptime monitoring (e.g., UptimeRobot)

## Troubleshooting

### Common Issues

1. **Database connection failed**
   - Check PostgreSQL is running
   - Verify credentials in `.env`
   - Ensure database exists

2. **Static files not loading**
   - Run `python manage.py collectstatic`
   - Check `STATIC_ROOT` and `STATIC_URL` settings

3. **CORS errors**
   - Update `CORS_ALLOWED_ORIGINS` in `.env`
   - Restart backend after changes

4. **Permission denied**
   - Check file permissions
   - Ensure proper ownership of directories

## Backup Strategy

### Automated Backups

Add to crontab:

```bash
# Daily database backup at 2 AM
0 2 * * * docker-compose exec -T db pg_dump -U bmiuser bmi_ums > /backup/bmi_ums_$(date +\%Y\%m\%d).sql

# Weekly media backup
0 3 * * 0 tar -czf /backup/media_$(date +\%Y\%m\%d).tar.gz /opt/bmi-ums/backend/media/
```

### Restore from Backup

```bash
# Restore database
docker-compose exec -T db psql -U bmiuser -d bmi_ums < backup_file.sql

# Restore media
tar -xzf media_backup.tar.gz -C /opt/bmi-ums/backend/
```

## Security Considerations

1. **Change default passwords** - Update all default credentials
2. **Use environment variables** - Never commit secrets to git
3. **Enable HTTPS** - Always use SSL in production
4. **Regular updates** - Keep dependencies updated
5. **Database security** - Use strong passwords, limit access
6. **File uploads** - Validate file types and sizes
7. **Rate limiting** - Consider adding rate limiting to API

## Support

For deployment issues:
- Check logs: `docker-compose logs`
- Review documentation: [README.md](./README.md)
- Open an issue in the repository
