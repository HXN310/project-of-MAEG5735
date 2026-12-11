@echo off
cd /d "%~dp0"
python simulate_greenhouse.py
if errorlevel 1 (
  echo.
  echo Python not found. Install Python 3.10+ and NumPy, then retry.
)
echo.
pause
