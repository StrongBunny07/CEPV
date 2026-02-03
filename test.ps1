# Quick Test Script for CEPV Application

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Testing CEPV Application" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Test Backend
Write-Host "Testing Backend API..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/datasets/" -Method Get -ErrorAction Stop
    Write-Host "✓ Backend API is working!" -ForegroundColor Green
    Write-Host "  Found $($response.Count) datasets" -ForegroundColor White
} catch {
    Write-Host "✗ Backend API not responding. Is it running?" -ForegroundColor Red
    Write-Host "  Start it with: cd backend; python manage.py runserver" -ForegroundColor Yellow
}

Write-Host ""

# Test Web Frontend
Write-Host "Testing Web Frontend..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✓ Web Frontend is accessible!" -ForegroundColor Green
} catch {
    Write-Host "✗ Web Frontend not responding. Is it running?" -ForegroundColor Red
    Write-Host "  Start it with: cd web-frontend; npm start" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
