@echo off
setlocal
cd /d "%~dp0"
title Spike Clipper

where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo ffmpeg is not installed. Install it by running this, then start again:
  echo.
  echo     winget install Gyan.FFmpeg
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo First run: setting up Python packages...
  py -3 -m venv .venv 2>nul || python -m venv .venv
  if not exist ".venv\Scripts\python.exe" (
    echo Couldn't set up Python. Install Python 3.10 or newer from python.org, then start again.
    pause
    exit /b 1
  )
  ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
  if errorlevel 1 (
    echo Installing packages failed.
    pause
    exit /b 1
  )
)

rem Set up before automatic facecam finding existed? Add OpenCV now. The app still runs without it.
".venv\Scripts\python.exe" -c "import cv2" >nul 2>nul
if errorlevel 1 (
  echo Installing OpenCV, used to find the streamer's facecam...
  ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
)

".venv\Scripts\python.exe" app.py %*
if errorlevel 1 pause
