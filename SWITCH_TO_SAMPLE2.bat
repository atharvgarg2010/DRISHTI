@echo off
echo Switching DRISHTI livestream to: Sample2.mp4 (HD Shoulder Cattle and Traffic)
curl -X POST "http://localhost:8000/api/switch-video?source=Sample2.mp4"
echo.
echo Switch command sent successfully!
timeout /t 3
