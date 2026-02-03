# CEPV Desktop Build Script for Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CEPV Desktop Application Builder" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$desktopPath = "C:\tmp\projects\CEPV\desktop-app"

# Check if PyInstaller is installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
try {
    $pyinstallerVersion = pyinstaller --version 2>&1
    Write-Host "✓ PyInstaller found: $pyinstallerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ PyInstaller not found. Installing..." -ForegroundColor Yellow
    pip install pyinstaller
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ PyInstaller installed successfully!" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to install PyInstaller" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""

# Navigate to desktop-app directory
Set-Location $desktopPath

# Clean previous builds
Write-Host "Cleaning previous builds..." -ForegroundColor Yellow
if (Test-Path "dist") { 
    Remove-Item -Recurse -Force "dist" 
    Write-Host "  Removed dist folder" -ForegroundColor Gray
}
if (Test-Path "build") { 
    Remove-Item -Recurse -Force "build" 
    Write-Host "  Removed build folder" -ForegroundColor Gray
}
if (Test-Path "*.spec") { 
    Remove-Item -Force "*.spec" 
    Write-Host "  Removed spec files" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Building Application" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Build options
Write-Host "Select build option:" -ForegroundColor Yellow
Write-Host "1. Single File (slower startup, easier to distribute)" -ForegroundColor White
Write-Host "2. Directory (faster startup, folder to distribute)" -ForegroundColor White
Write-Host ""
$buildOption = Read-Host "Enter your choice (1 or 2)"

Write-Host ""
Write-Host "Building executable..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray
Write-Host ""

if ($buildOption -eq "1") {
    # Single file build
    pyinstaller --onefile `
        --windowed `
        --name "CEPV-Desktop" `
        --clean `
        main.py
} else {
    # Directory build
    pyinstaller --onedir `
        --windowed `
        --name "CEPV-Desktop" `
        --clean `
        main.py
}

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Build Successful!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    
    if ($buildOption -eq "1") {
        Write-Host "Executable created:" -ForegroundColor Yellow
        Write-Host "  Location: dist\CEPV-Desktop.exe" -ForegroundColor White
        Write-Host ""
        Write-Host "File size:" -ForegroundColor Yellow
        $size = (Get-Item "dist\CEPV-Desktop.exe").Length / 1MB
        Write-Host "  $([math]::Round($size, 2)) MB" -ForegroundColor White
        Write-Host ""
        Write-Host "To distribute:" -ForegroundColor Yellow
        Write-Host "  - Share the CEPV-Desktop.exe file" -ForegroundColor White
        Write-Host "  - Users can run it directly" -ForegroundColor White
    } else {
        Write-Host "Executable created:" -ForegroundColor Yellow
        Write-Host "  Location: dist\CEPV-Desktop\" -ForegroundColor White
        Write-Host ""
        
        # Calculate folder size
        $folderSize = (Get-ChildItem "dist\CEPV-Desktop" -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
        Write-Host "Folder size:" -ForegroundColor Yellow
        Write-Host "  $([math]::Round($folderSize, 2)) MB" -ForegroundColor White
        Write-Host ""
        
        # Create zip file
        Write-Host "Creating distribution package..." -ForegroundColor Yellow
        $version = Get-Date -Format "yyyyMMdd"
        $zipName = "CEPV-Desktop-v1.0-$version.zip"
        Compress-Archive -Path "dist\CEPV-Desktop\*" -DestinationPath $zipName -Force
        
        $zipSize = (Get-Item $zipName).Length / 1MB
        Write-Host "  Package: $zipName" -ForegroundColor White
        Write-Host "  Size: $([math]::Round($zipSize, 2)) MB" -ForegroundColor White
        Write-Host ""
        Write-Host "To distribute:" -ForegroundColor Yellow
        Write-Host "  - Share the $zipName file" -ForegroundColor White
        Write-Host "  - Users extract and run CEPV-Desktop.exe" -ForegroundColor White
    }
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Next Steps" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Test the application:" -ForegroundColor Yellow
    if ($buildOption -eq "1") {
        Write-Host "   cd dist" -ForegroundColor White
        Write-Host "   .\CEPV-Desktop.exe" -ForegroundColor White
    } else {
        Write-Host "   cd dist\CEPV-Desktop" -ForegroundColor White
        Write-Host "   .\CEPV-Desktop.exe" -ForegroundColor White
    }
    Write-Host ""
    Write-Host "2. Distribute:" -ForegroundColor Yellow
    Write-Host "   - Upload to Google Drive/Dropbox" -ForegroundColor White
    Write-Host "   - Share link with users" -ForegroundColor White
    Write-Host "   - Or upload to GitHub Releases" -ForegroundColor White
    Write-Host ""
    Write-Host "3. Users need:" -ForegroundColor Yellow
    Write-Host "   - Windows 10/11 (64-bit)" -ForegroundColor White
    Write-Host "   - Internet connection" -ForegroundColor White
    Write-Host "   - Backend API accessible" -ForegroundColor White
    Write-Host ""
    
    # Open dist folder
    Write-Host "Opening dist folder..." -ForegroundColor Gray
    Start-Process explorer.exe -ArgumentList (Get-Location).Path\dist
    
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Build Failed!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check the error messages above." -ForegroundColor Yellow
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  - Missing dependencies" -ForegroundColor White
    Write-Host "  - Syntax errors in main.py" -ForegroundColor White
    Write-Host "  - Missing imports" -ForegroundColor White
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
