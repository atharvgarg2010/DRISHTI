@echo off
echo =======================================================
echo          STARTING DRISHTI AI INTELLIGENCE BRAIN        
echo =======================================================
cd backend
echo Checking dependencies and starting Uvicorn Server...
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
