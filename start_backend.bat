@echo off
cd /d C:\Users\RAMPRAVEEN\Desktop\FINAL\backend
echo Starting Educational Animation Video Generator Backend...
echo Backend will be available at: http://127.0.0.1:8000
echo.
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
