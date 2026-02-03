# Production Deployment Preparation Script

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CEPV Production Deployment Prep" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$backendPath = "C:\tmp\projects\CEPV\backend"
$frontendPath = "C:\tmp\projects\CEPV\web-frontend"

Write-Host "This script will prepare your application for production deployment." -ForegroundColor Yellow
Write-Host ""

# Backend Preparation
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "1. Backend Preparation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Set-Location $backendPath

# Add production packages
Write-Host "Adding production packages..." -ForegroundColor Yellow
$prodPackages = @(
    "gunicorn==21.2.0",
    "whitenoise==6.6.0",
    "python-decouple==3.8",
    "dj-database-url==2.1.0"
)

foreach ($package in $prodPackages) {
    if (-not (Select-String -Path "requirements.txt" -Pattern $package.Split("==")[0] -Quiet)) {
        Add-Content -Path "requirements.txt" -Value $package
        Write-Host "  Added: $package" -ForegroundColor Green
    }
}

# Create production settings template
Write-Host ""
Write-Host "Creating production settings template..." -ForegroundColor Yellow

$prodSettingsTemplate = @"
# Production Settings Template
# Copy this to settings.py and update values

import os
from decouple import config
import dj_database_url

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=False, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=lambda v: [s.strip() for s in v.split(',')])

# Database
DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL')
    )
}

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATIC_URL = '/static/'

# Middleware for WhiteNoise
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add after SecurityMiddleware
    # ... rest of your middleware
]

# WhiteNoise settings
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# CORS for production
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', cast=lambda v: [s.strip() for s in v.split(',')])
"@

Set-Content -Path "settings_production_template.py" -Value $prodSettingsTemplate
Write-Host "  Created: settings_production_template.py" -ForegroundColor Green

# Create .env template
$envTemplate = @"
# Environment Variables for Production
# Copy to .env and fill in your values

SECRET_KEY=your-super-secret-key-here-change-this-immediately
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,your-server-ip

# Database (PostgreSQL recommended for production)
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# CORS (add your frontend URLs)
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
"@

Set-Content -Path ".env.example" -Value $envTemplate
Write-Host "  Created: .env.example" -ForegroundColor Green

# Create Procfile for Heroku
$procfile = "web: gunicorn chemical_equipment.wsgi:application --log-file -"
Set-Content -Path "Procfile" -Value $procfile
Write-Host "  Created: Procfile" -ForegroundColor Green

# Create runtime.txt
Set-Content -Path "runtime.txt" -Value "python-3.11.0"
Write-Host "  Created: runtime.txt" -ForegroundColor Green

Write-Host ""

# Frontend Preparation
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "2. Frontend Preparation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Set-Location $frontendPath

Write-Host "Creating production build..." -ForegroundColor Yellow
Write-Host "This will take a few minutes..." -ForegroundColor Gray
Write-Host ""

# Create .env.production template
$envProdTemplate = @"
# Frontend Production Environment Variables
REACT_APP_API_URL=https://your-backend-domain.com/api
"@

Set-Content -Path ".env.production" -Value $envProdTemplate
Write-Host "  Created: .env.production (UPDATE the API URL!)" -ForegroundColor Green

Write-Host ""
Write-Host "Building production bundle..." -ForegroundColor Yellow
npm run build

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Production build created in: build/" -ForegroundColor Green
    $buildSize = (Get-ChildItem "build" -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
    Write-Host "  Build size: $([math]::Round($buildSize, 2)) MB" -ForegroundColor White
} else {
    Write-Host "  ✗ Build failed. Check errors above." -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Backend Files Created:" -ForegroundColor Yellow
Write-Host "  ✓ settings_production_template.py" -ForegroundColor White
Write-Host "  ✓ .env.example" -ForegroundColor White
Write-Host "  ✓ Procfile (for Heroku)" -ForegroundColor White
Write-Host "  ✓ runtime.txt" -ForegroundColor White
Write-Host ""

Write-Host "Frontend Files:" -ForegroundColor Yellow
Write-Host "  ✓ build/ folder ready for deployment" -ForegroundColor White
Write-Host "  ✓ .env.production template" -ForegroundColor White
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Next Steps" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "1. BACKEND DEPLOYMENT OPTIONS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "   Option A - Heroku (Easiest):" -ForegroundColor Cyan
Write-Host "   ---------------------------" -ForegroundColor Gray
Write-Host "   a) Install Heroku CLI" -ForegroundColor White
Write-Host "   b) cd backend" -ForegroundColor White
Write-Host "   c) heroku login" -ForegroundColor White
Write-Host "   d) heroku create your-app-name" -ForegroundColor White
Write-Host "   e) heroku addons:create heroku-postgresql:mini" -ForegroundColor White
Write-Host "   f) git init && git add . && git commit -m 'Deploy'" -ForegroundColor White
Write-Host "   g) git push heroku main" -ForegroundColor White
Write-Host "   h) heroku run python manage.py migrate" -ForegroundColor White
Write-Host ""
Write-Host "   Option B - DigitalOcean/AWS/Azure:" -ForegroundColor Cyan
Write-Host "   -----------------------------------" -ForegroundColor Gray
Write-Host "   - Follow the detailed guide in DEPLOYMENT.md" -ForegroundColor White
Write-Host ""

Write-Host "2. FRONTEND DEPLOYMENT OPTIONS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "   Option A - Netlify (Easiest):" -ForegroundColor Cyan
Write-Host "   -----------------------------" -ForegroundColor Gray
Write-Host "   a) Go to https://app.netlify.com/" -ForegroundColor White
Write-Host "   b) Drag & drop the 'build' folder" -ForegroundColor White
Write-Host "   c) Done!" -ForegroundColor White
Write-Host ""
Write-Host "   Option B - Vercel:" -ForegroundColor Cyan
Write-Host "   ------------------" -ForegroundColor Gray
Write-Host "   a) npm i -g vercel" -ForegroundColor White
Write-Host "   b) cd web-frontend" -ForegroundColor White
Write-Host "   c) vercel" -ForegroundColor White
Write-Host ""

Write-Host "3. UPDATE API URL:" -ForegroundColor Yellow
Write-Host "   - In web-frontend/.env.production" -ForegroundColor White
Write-Host "   - Change to your deployed backend URL" -ForegroundColor White
Write-Host "   - Rebuild: npm run build" -ForegroundColor White
Write-Host ""

Write-Host "4. DESKTOP APP:" -ForegroundColor Yellow
Write-Host "   - Run: .\desktop-app\build-desktop.ps1" -ForegroundColor White
Write-Host "   - Upload executable to Google Drive/GitHub" -ForegroundColor White
Write-Host "   - Share download link" -ForegroundColor White
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Important Security Notes" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "⚠ BEFORE deploying to production:" -ForegroundColor Red
Write-Host "  1. Generate a new SECRET_KEY" -ForegroundColor Yellow
Write-Host "  2. Set DEBUG=False" -ForegroundColor Yellow
Write-Host "  3. Update ALLOWED_HOSTS" -ForegroundColor Yellow
Write-Host "  4. Use PostgreSQL (not SQLite)" -ForegroundColor Yellow
Write-Host "  5. Enable HTTPS/SSL" -ForegroundColor Yellow
Write-Host "  6. Set up regular backups" -ForegroundColor Yellow
Write-Host ""

Write-Host "📚 For detailed instructions, see:" -ForegroundColor Cyan
Write-Host "   - DEPLOYMENT.md" -ForegroundColor White
Write-Host "   - DESKTOP_DISTRIBUTION.md" -ForegroundColor White
Write-Host ""

Set-Location "C:\tmp\projects\CEPV"
