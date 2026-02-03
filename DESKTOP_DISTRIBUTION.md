# Desktop Application Distribution Guide

## Overview

This guide shows you how to package the PyQt5 desktop application as a standalone executable for Windows users.

---

## Quick Start

### Option 1: Using PyInstaller (Recommended)

#### Step 1: Install PyInstaller
```bash
cd desktop-app
pip install pyinstaller
```

#### Step 2: Create Executable
```bash
# Single file executable (slower startup)
pyinstaller --onefile --windowed --name "CEPV-Desktop" --icon=icon.ico main.py

# Directory with dependencies (faster startup)
pyinstaller --onedir --windowed --name "CEPV-Desktop" --icon=icon.ico main.py
```

#### Step 3: Find Your Executable
The executable will be in:
- `desktop-app/dist/CEPV-Desktop.exe` (single file)
- `desktop-app/dist/CEPV-Desktop/CEPV-Desktop.exe` (directory version)

#### Step 4: Distribute
- **Single File**: Just share the `.exe` file
- **Directory**: Zip the entire `CEPV-Desktop` folder and share

---

## Detailed Steps

### 1. Create Application Icon (Optional)

Create or download an icon file (`.ico` format, 256x256px) and save as `icon.ico` in `desktop-app/`.

You can use online converters: https://convertio.co/png-ico/

### 2. Create Build Configuration

Create `desktop-app/build.spec`:

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PyQt5.QtCore',
        'PyQt5.QtGui', 
        'PyQt5.QtWidgets',
        'matplotlib',
        'matplotlib.backends.backend_qt5agg',
        'pandas',
        'requests',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CEPV-Desktop',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # Add your icon
)
```

### 3. Build with Spec File

```bash
cd desktop-app
pyinstaller build.spec
```

---

## Option 2: Using cx_Freeze

### Install cx_Freeze
```bash
pip install cx_Freeze
```

### Create setup.py

Create `desktop-app/setup.py`:

```python
from cx_Freeze import setup, Executable
import sys

# Dependencies
build_exe_options = {
    "packages": ["PyQt5", "matplotlib", "pandas", "requests", "numpy"],
    "excludes": ["tkinter"],
    "include_files": []
}

# Base for Windows GUI
base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(
    name="CEPV Desktop",
    version="1.0.0",
    description="Chemical Equipment Parameter Visualizer",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base=base,
            target_name="CEPV-Desktop.exe",
            icon="icon.ico"
        )
    ]
)
```

### Build
```bash
python setup.py build
```

Executable will be in `build/exe.win-amd64-3.13/`

---

## Option 3: Auto-py-to-exe (GUI Tool)

### Install
```bash
pip install auto-py-to-exe
```

### Run
```bash
auto-py-to-exe
```

This opens a GUI where you can:
1. Select `main.py`
2. Choose "One File" or "One Directory"
3. Choose "Window Based" (no console)
4. Add icon file
5. Click "Convert .py to .exe"

---

## Creating an Installer

### Using Inno Setup (Windows)

#### Step 1: Download Inno Setup
https://jrsoftware.org/isdl.php

#### Step 2: Create Installer Script

Create `desktop-app/installer.iss`:

```iss
[Setup]
AppName=Chemical Equipment Visualizer
AppVersion=1.0.0
DefaultDirName={autopf}\CEPV
DefaultGroupName=CEPV
OutputDir=installer-output
OutputBaseFilename=CEPV-Desktop-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\CEPV-Desktop\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{group}\CEPV Desktop"; Filename: "{app}\CEPV-Desktop.exe"
Name: "{autodesktop}\CEPV Desktop"; Filename: "{app}\CEPV-Desktop.exe"

[Run]
Filename: "{app}\CEPV-Desktop.exe"; Description: "Launch CEPV Desktop"; Flags: postinstall nowait skipifsilent
```

#### Step 3: Compile
1. Open Inno Setup
2. Load `installer.iss`
3. Click "Compile"
4. Find installer in `installer-output/CEPV-Desktop-Setup.exe`

---

## Build Script (Windows)

Create `desktop-app/build.ps1`:

```powershell
# CEPV Desktop Build Script

Write-Host "Building CEPV Desktop Application..." -ForegroundColor Cyan
Write-Host ""

# Check if PyInstaller is installed
try {
    pyinstaller --version | Out-Null
} catch {
    Write-Host "Installing PyInstaller..." -ForegroundColor Yellow
    pip install pyinstaller
}

# Clean previous builds
Write-Host "Cleaning previous builds..." -ForegroundColor Yellow
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }

# Build application
Write-Host "Building executable..." -ForegroundColor Yellow
pyinstaller --onedir --windowed --name "CEPV-Desktop" main.py

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Build successful!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Executable location:" -ForegroundColor Yellow
    Write-Host "  dist\CEPV-Desktop\CEPV-Desktop.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "To distribute:" -ForegroundColor Yellow
    Write-Host "  1. Zip the 'dist\CEPV-Desktop' folder" -ForegroundColor White
    Write-Host "  2. Share the zip file with users" -ForegroundColor White
    Write-Host "  3. Users extract and run CEPV-Desktop.exe" -ForegroundColor White
    Write-Host ""
    
    # Create zip
    Write-Host "Creating distribution package..." -ForegroundColor Yellow
    Compress-Archive -Path "dist\CEPV-Desktop\*" -DestinationPath "CEPV-Desktop-v1.0.0.zip" -Force
    Write-Host "Package created: CEPV-Desktop-v1.0.0.zip" -ForegroundColor Green
} else {
    Write-Host "Build failed!" -ForegroundColor Red
}
```

Run:
```bash
cd desktop-app
.\build.ps1
```

---

## Distribution Methods

### 1. Direct Download

**GitHub Releases:**
1. Create repository on GitHub
2. Go to "Releases" → "Create new release"
3. Upload the `.zip` or `.exe` file
4. Users download from releases page

### 2. Cloud Storage

Upload to:
- **Google Drive**: Share link with "Anyone with link can download"
- **Dropbox**: Create shareable link
- **OneDrive**: Share link
- **WeTransfer**: For large files

### 3. Website Hosting

Create a download page:
```html
<!DOCTYPE html>
<html>
<head>
    <title>Download CEPV Desktop</title>
</head>
<body>
    <h1>Chemical Equipment Visualizer - Desktop</h1>
    <p>Download the latest version for Windows</p>
    <a href="CEPV-Desktop-v1.0.0.zip" download>
        <button>Download v1.0.0 (Windows)</button>
    </a>
    
    <h2>Installation</h2>
    <ol>
        <li>Download the zip file</li>
        <li>Extract the zip file</li>
        <li>Run CEPV-Desktop.exe</li>
    </ol>
    
    <h2>System Requirements</h2>
    <ul>
        <li>Windows 10/11 (64-bit)</li>
        <li>4GB RAM minimum</li>
        <li>Internet connection for API access</li>
    </ul>
</body>
</html>
```

---

## User Instructions

Create `desktop-app/USER_GUIDE.md`:

```markdown
# CEPV Desktop - User Guide

## Installation

### Windows Users
1. Download `CEPV-Desktop-v1.0.0.zip`
2. Extract the zip file to a folder (e.g., `C:\Program Files\CEPV`)
3. Double-click `CEPV-Desktop.exe` to run

**Note**: Windows may show a warning since the app is not signed. Click "More info" → "Run anyway"

## First-Time Setup

1. Make sure the backend API is running:
   - If using cloud deployment: Backend should be already running
   - If using local: Start backend with `python manage.py runserver`

2. Update API URL (if needed):
   - In the app, go to Settings
   - Change API URL to your backend URL
   - Default: `http://localhost:8000/api`

## Features

### Upload CSV Files
1. Click "Upload CSV" button
2. Select your equipment data CSV file
3. Wait for upload to complete
4. Data will appear in the dataset list

### View Data & Charts
1. Select a dataset from the list
2. View data table
3. Switch between chart tabs:
   - Bar Chart (Flowrate)
   - Pie Chart (Equipment Types)
   - Line Chart (Pressure & Temperature)

### Generate PDF Reports
1. Select a dataset
2. Click "Generate PDF" button
3. Choose save location
4. PDF report will be created

### Login
1. Click "Login" button
2. Enter credentials:
   - Default: admin / admin123
3. Click "Login"

## Troubleshooting

**App won't start:**
- Make sure you extracted the entire folder, not just the .exe
- Run as Administrator (right-click → Run as administrator)

**Can't connect to API:**
- Check if backend is running
- Verify API URL in settings
- Check firewall settings

**CSV upload fails:**
- Ensure CSV has required columns: Equipment Name, Type, Flowrate, Pressure, Temperature
- File size must be under 5MB

## Support

For issues or questions:
- Email: support@yourdomain.com
- GitHub: https://github.com/yourusername/CEPV/issues
```

---

## Automated Build & Release

Create `desktop-app/.github/workflows/build-desktop.yml` (if using GitHub):

```yaml
name: Build Desktop App

on:
  push:
    tags:
      - 'v*'

jobs:
  build-windows:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd desktop-app
        pip install -r requirements.txt
        pip install pyinstaller
    
    - name: Build executable
      run: |
        cd desktop-app
        pyinstaller --onedir --windowed --name "CEPV-Desktop" main.py
    
    - name: Create zip
      run: |
        cd desktop-app/dist
        Compress-Archive -Path CEPV-Desktop -DestinationPath CEPV-Desktop-Windows.zip
    
    - name: Create Release
      uses: softprops/action-gh-release@v1
      with:
        files: desktop-app/dist/CEPV-Desktop-Windows.zip
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

---

## File Size Optimization

### Reduce executable size:

```bash
# Exclude unnecessary modules
pyinstaller --onefile --windowed \
    --exclude-module tkinter \
    --exclude-module unittest \
    --exclude-module test \
    --name "CEPV-Desktop" \
    main.py

# Use UPX compression
pip install upx-windows
pyinstaller --onefile --windowed --upx-dir=path/to/upx --name "CEPV-Desktop" main.py
```

---

## Testing the Build

```bash
cd desktop-app/dist

# Test single file version
.\CEPV-Desktop.exe

# Test directory version
cd CEPV-Desktop
.\CEPV-Desktop.exe
```

**Test checklist:**
- [ ] Application starts without errors
- [ ] Can connect to backend API
- [ ] Can upload CSV files
- [ ] Data displays correctly in table
- [ ] Charts render properly
- [ ] PDF generation works
- [ ] Login functionality works

---

## Summary

**Easiest Method:**
```bash
cd desktop-app
pip install pyinstaller
pyinstaller --onefile --windowed --name "CEPV-Desktop" main.py
```

**Result**: `dist/CEPV-Desktop.exe` (single executable file)

**Distribution**: 
- Upload to Google Drive/Dropbox
- Share link with users
- Users download and run

**Professional Distribution**:
- Use Inno Setup to create installer
- Sign the executable (optional, $$$)
- Upload to GitHub Releases
- Provide download link on website
