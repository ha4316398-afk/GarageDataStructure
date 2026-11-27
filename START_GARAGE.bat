@echo off
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
 echo Python was not found. Install Python and add it to PATH.
 pause
 exit /b 1
)
python -c "import flask" >nul 2>&1
if errorlevel 1 (
 echo Flask is missing. Run: python -m pip install -r requirements.txt
 pause
 exit /b 1
)
echo Open http://127.0.0.1:5000 in your browser.
python app.py
pause
