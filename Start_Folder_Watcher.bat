@echo off
title Bearing Inspection Folder Watcher
cd /d "%~dp0"
echo ============================================
echo   Starting Bearing PDF Folder Watcher
echo ============================================
echo.
echo Activating Virtual Environment...
if exist venv\Scripts\activate (
    call venv\Scripts\activate
) else (
    echo Warning: Virtual environment 'venv' not found. Running using system python.
)
echo.
echo Checking and installing new requirements...
pip install -r requirements.txt
echo.
echo Starting Folder Watcher Service...
python watch_folder.py

