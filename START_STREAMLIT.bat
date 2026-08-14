@echo off
title DRISHTI — Streamlit Prototype
echo.
echo  ██████╗ ██████╗ ██╗███████╗██╗  ██╗████████╗██╗
echo  ██╔══██╗██╔══██╗██║██╔════╝██║  ██║╚══██╔══╝██║
echo  ██║  ██║██████╔╝██║███████╗███████║   ██║   ██║
echo  ██║  ██║██╔══██╗██║╚════██║██╔══██║   ██║   ██║
echo  ██████╔╝██║  ██║██║███████║██║  ██║   ██║   ██║
echo  ╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚═╝  ╚═╝  ╚═╝   ╚═╝
echo.
echo  Streamlit Prototype Frontend
echo  ─────────────────────────────
echo.

REM Check if streamlit is installed
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo [!] Streamlit not found. Installing...
    pip install streamlit>=1.35.0
)

echo [*] Launching DRISHTI Streamlit Prototype...
echo [*] Opening at: http://localhost:8501
echo.
echo Press Ctrl+C to stop.
echo.

cd /d "%~dp0"
streamlit run app.py --server.port 8501 --server.headless false --theme.base dark

pause
