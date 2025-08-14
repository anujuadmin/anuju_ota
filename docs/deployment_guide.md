# Anuju OTA Deployment Guide

## 🚀 Production Deployment Options

### Option 1: Cloud Platform Deployment (Recommended)

#### Backend Deployment (Flask)
1. **Heroku Deployment**
   ```bash
   # Install Heroku CLI
   # Create Procfile
   echo "web: gunicorn -w 4 -b 0.0.0.0:\$PORT src.main:app" > Procfile
   
   # Deploy
   heroku create anuju-ota-backend
   heroku config:set FLASK_ENV=production
   heroku config:set DATABASE_URL=postgresql://...
   git push heroku main
   ```

2. **Railway Deployment**
   ```bash
   # Install Railway CLI
   railway login
   railway init
   railway up
   ```

3. **DigitalOcean App Platform**
   - Connect GitHub repository
   - Configure build settings
   - Set environment variables
   - Deploy automatically

#### Frontend Deployment (React)
1. **Vercel Deployment**
   ```bash
   # Install Vercel CLI
   npm i -g vercel
   
   # Build and deploy
   npm run build
   vercel --prod
   ```

2. **Netlify Deployment**
   ```bash
   # Build project
   npm run build
   
   # Deploy to Netlify
   netlify deploy --prod --dir=dist
   ```

3. **AWS S3 + CloudFront**
   ```bash
   # Build project
   npm run build
   
   # Upload to S3
   aws s3 sync dist/ s3://anuju-ota-frontend
   ```

### Option 2: VPS/Server Deployment

#### Prerequisites
- Ubuntu 20.04+ server
- Domain name configured
- SSL certificate (Let's Encrypt)

#### Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3 python3-pip nodejs npm nginx postgresql -y

# Install PM2 for process management
sudo npm install -g pm2

# Install Certbot for SSL
sudo apt install certbot python3-certbot-nginx -y
```

#### Backend Deployment
```bash
# Clone repository
git clone https://github.com/your-repo/anuju-ota.git
cd anuju-ota/anuju_ota_backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Set up environment variables
cp .env.example .env
# Edit .env with production values

# Start with PM2
pm2 start "gunicorn -w 4 -b 127.0.0.1:5000 src.main:app" --name anuju-backend
pm2 save
pm2 startup
```

#### Frontend Deployment
```bash
# Navigate to frontend
cd ../anuju_ota_frontend

# Install dependencies
npm install

# Build for production
npm run build

# Copy build files to web directory
sudo cp -r dist/* /var/www/anuju-ota/
```

#### Nginx Configuration
```nginx
# /etc/nginx/sites-available/anuju-ota
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Frontend
    location / {
        root /var/www/anuju-ota;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    # Backend API
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/anuju-ota /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Option 3: Docker Deployment

#### Docker Compose Setup
```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./anuju_ota_backend
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://user:pass@db:5432/anuju_ota
    depends_on:
      - db
    volumes:
      - ./anuju_ota_backend:/app

  frontend:
    build: ./anuju_ota_frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=anuju_ota
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend

volumes:
  postgres_data:
```

#### Deploy with Docker
```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Scale services
docker-compose up -d --scale backend=3
```

## 🔧 Environment Configuration

### Production Environment Variables
```env
# Application
FLASK_ENV=production
DEBUG=False
SECRET_KEY=your-super-secret-production-key

# Database
DATABASE_URL=postgresql://user:password@host:port/database

# API Keys (Production)
AMADEUS_CLIENT_ID=prod_client_id
AMADEUS_CLIENT_SECRET=prod_client_secret
AMADEUS_ENVIRONMENT=production

# Payment Gateways (Live Keys)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
PAYPAL_CLIENT_ID=live_client_id
PAYPAL_CLIENT_SECRET=live_client_secret
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-...

# SMS Services (Production)
TWILIO_ACCOUNT_SID=prod_account_sid
TWILIO_AUTH_TOKEN=prod_auth_token
AFRICASTALKING_USERNAME=prod_username
AFRICASTALKING_API_KEY=prod_api_key

# Security
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
JWT_SECRET_KEY=your-jwt-secret-key
```

## 📊 Monitoring & Logging

### Application Monitoring
```bash
# Install monitoring tools
pip install sentry-sdk[flask]
npm install @sentry/react

# Configure Sentry
export SENTRY_DSN=your-sentry-dsn
```

### Log Management
```bash
# Configure log rotation
sudo nano /etc/logrotate.d/anuju-ota

# Content:
/var/log/anuju-ota/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
    postrotate
        systemctl reload nginx
    endscript
}
```

### Health Checks
```python
# Add to Flask app
@app.route('/health')
def health_check():
    return {'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}
```

## 🔒 Security Checklist

### Pre-Deployment Security
- [ ] Update all dependencies
- [ ] Remove debug mode
- [ ] Set secure secret keys
- [ ] Configure HTTPS/SSL
- [ ] Set up CORS properly
- [ ] Enable rate limiting
- [ ] Configure firewall
- [ ] Set up monitoring
- [ ] Backup strategy in place

### SSL/TLS Configuration
```bash
# Strong SSL configuration for Nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
ssl_prefer_server_ciphers off;
ssl_session_cache shared:SSL:10m;
ssl_session_timeout 10m;
```

## 🗄️ Database Migration

### PostgreSQL Setup
```sql
-- Create production database
CREATE DATABASE anuju_ota;
CREATE USER anuju_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE anuju_ota TO anuju_user;
```

### Data Migration
```bash
# Export from development
pg_dump sqlite_database > backup.sql

# Import to production
psql -h hostname -U username -d anuju_ota < backup.sql
```

## 📈 Performance Optimization

### Backend Optimization
```python
# Add caching
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})

# Database connection pooling
from sqlalchemy import create_engine
engine = create_engine(DATABASE_URL, pool_size=20, max_overflow=0)
```

### Frontend Optimization
```javascript
// Code splitting
const AdminDashboard = lazy(() => import('./components/AdminDashboard'));

// Service worker for caching
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js');
}
```

### CDN Configuration
```bash
# Configure CloudFlare or AWS CloudFront
# Cache static assets
# Optimize images
# Enable compression
```

## 🔄 CI/CD Pipeline

### GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy Backend
        run: |
          # Deploy backend to production
          
      - name: Deploy Frontend
        run: |
          # Deploy frontend to production
```

## 🆘 Troubleshooting

### Common Issues
1. **CORS Errors**: Check CORS_ORIGINS configuration
2. **Database Connection**: Verify DATABASE_URL
3. **API Keys**: Ensure all keys are set correctly
4. **SSL Issues**: Check certificate configuration
5. **Performance**: Monitor resource usage

### Debugging Commands
```bash
# Check application logs
pm2 logs anuju-backend

# Check Nginx logs
sudo tail -f /var/log/nginx/error.log

# Check system resources
htop
df -h
free -m
```

## 📞 Support

For deployment support:
- **Email**: devops@anuju.com
- **Documentation**: https://docs.anuju.com
- **Status Page**: https://status.anuju.com

---

**Deployment completed successfully! 🎉**

