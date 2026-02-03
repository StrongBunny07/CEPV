# Chemical Equipment Parameter Visualizer - Setup and Run Script
# Run this script to start all components

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Chemical Equipment Visualizer Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$projectRoot = "c:\tmp\projects\CEPV"

# Function to check if port is in use
function Test-Port {
    param($port)
    $connection = Test-NetConnection -ComputerName localhost -Port $port -WarningAction SilentlyContinue -InformationLevel Quiet
    return $connection
}

Write-Host "Checking prerequisites..." -ForegroundColor Yellow
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found. Please install Node.js 14+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Backend (Django)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Start Backend
if (Test-Port 8000) {
    Write-Host "⚠ Port 8000 already in use. Backend may already be running." -ForegroundColor Yellow
} else {
    Write-Host "Starting Django backend on http://localhost:8000..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd $projectRoot\backend; python manage.py runserver 0.0.0.0:8000"
    Start-Sleep -Seconds 3
    Write-Host "✓ Backend started!" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Web Frontend (React)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Start Web Frontend
if (Test-Port 3000) {
    Write-Host "⚠ Port 3000 already in use. Frontend may already be running." -ForegroundColor Yellow
} else {
    Write-Host "Starting React web app on http://localhost:3000..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd $projectRoot\web-frontend; npm start"
    Start-Sleep -Seconds 5
    Write-Host "✓ Web Frontend started!" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the application:" -ForegroundColor Yellow
Write-Host "  • Backend API: http://localhost:8000/api/" -ForegroundColor White
Write-Host "  • Web App: http://localhost:3000/" -ForegroundColor White
Write-Host "  • Admin Panel: http://localhost:8000/admin/" -ForegroundColor White
Write-Host ""
Write-Host "Default credentials:" -ForegroundColor Yellow
Write-Host "  Username: admin" -ForegroundColor White
Write-Host "  Password: admin123" -ForegroundColor White
Write-Host ""
Write-Host "To start Desktop App:" -ForegroundColor Yellow
Write-Host "  cd desktop-app" -ForegroundColor White
Write-Host "  python main.py" -ForegroundColor White
Write-Host ""
Write-Host "Sample data file: sample_equipment_data.csv" -ForegroundColor Yellow
Write-Host ""
