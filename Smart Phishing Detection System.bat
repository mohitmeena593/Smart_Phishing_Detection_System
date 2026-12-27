from pathlib import Path

bat = r'''@echo off
setlocal
title Smart Phishing Detection System - Frontend

cd /d "E:\BCA Cyber Security\PROJECT BY ME\Smart Phishing Detection System\frontend"
if errorlevel 1 (
    echo ERROR: Could not open the project frontend folder.
    echo Please check that the project exists at:
    echo E:\BCA Cyber Security\PROJECT BY ME\Smart Phishing Detection System\frontend
    pause
    exit /b 1
)

if not exist "package.json" (
    echo ERROR: package.json was not found in the frontend folder.
    pause
    exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
    echo ERROR: Node.js is not installed or is not available in PATH.
    pause
    exit /b 1
)

echo.
echo Starting Smart Phishing Detection System...
echo Keep this window open while using the website.
echo.

call npm.cmd run dev
echo.
echo The development server has stopped.
pause
'''
path = Path("/mnt/data/Run_Smart_Phishing_Detection_System.bat")
path.write_text(bat, encoding="utf-8")
print(f"Created: {path}")
