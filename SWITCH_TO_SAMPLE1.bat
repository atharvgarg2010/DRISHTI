@echo off
echo Switching DRISHTI livestream to: sample.mp4 (Highway Cattle Collision)
curl -X POST "http://localhost:8000/api/switch-video?source=sample.mp4"
echo.
echo Switch command sent successfully!
timeout /t 3
