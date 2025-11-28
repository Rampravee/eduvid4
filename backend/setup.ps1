# Quick Start Script for Educational Animation Video Generator
# This PowerShell script automates the setup process

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Educational Animation Video Generator" -ForegroundColor Cyan
Write-Host "Quick Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.1[1-9]") {
    Write-Host "✓ Python version OK: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python 3.11+ required. Found: $pythonVersion" -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
Write-Host ""
Write-Host "Checking virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "✓ Virtual environment found" -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
Write-Host "✓ Virtual environment activated" -ForegroundColor Green

# Upgrade pip
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "✓ pip upgraded" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies (this may take a few minutes)..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check FFmpeg
Write-Host ""
Write-Host "Checking FFmpeg..." -ForegroundColor Yellow
$ffmpegCheck = ffmpeg -version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ FFmpeg is installed" -ForegroundColor Green
} else {
    Write-Host "⚠ FFmpeg not found. Please install from https://ffmpeg.org/" -ForegroundColor Yellow
    Write-Host "  FFmpeg is required for Manim video rendering" -ForegroundColor Yellow
}

# Check Manim
Write-Host ""
Write-Host "Checking Manim..." -ForegroundColor Yellow
$manimCheck = manim --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Manim is installed: $manimCheck" -ForegroundColor Green
} else {
    Write-Host "✗ Manim not found (should have been installed with dependencies)" -ForegroundColor Red
}

# Create .env if it doesn't exist
Write-Host ""
Write-Host "Checking configuration..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file found" -ForegroundColor Green
} else {
    Write-Host "Creating .env from example..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created (please review and configure)" -ForegroundColor Green
}

# Create output directories
Write-Host ""
Write-Host "Creating output directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "output" | Out-Null
New-Item -ItemType Directory -Force -Path "output\videos" | Out-Null
New-Item -ItemType Directory -Force -Path "output\tmp" | Out-Null
Write-Host "✓ Output directories created" -ForegroundColor Green

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Review and configure .env file if needed" -ForegroundColor White
Write-Host "2. Start the server with:" -ForegroundColor White
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Access the API at:" -ForegroundColor White
Write-Host "   http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "4. View API docs at:" -ForegroundColor White
Write-Host "   http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "For help, see README.md or DEBUG.md" -ForegroundColor Yellow
Write-Host ""
