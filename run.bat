@echo off
title Easy Emotion - Telegram Stars Bot
cd /d "%~dp0"
echo ==============================================
echo   Easy Emotion Bot ishga tushmoqda...
echo ==============================================
if exist "C:\Users\NM\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
    "C:\Users\NM\AppData\Local\Python\pythoncore-3.14-64\python.exe" main.py
) else (
    python main.py
)
pause
