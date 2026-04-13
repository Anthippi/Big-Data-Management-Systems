@echo off
chcp 65001 > NUL
color 0A

echo     Redis Event Manager - Auto Starter
echo.

echo [ΒΗΜΑ 1/3] Φορτωση δοκιμαστικων δεδομενων στη Redis
python create_test_data.py
echo.

echo [ΒΗΜΑ 2/3] Εκκινηση του Flask API Server
start "Redis Backend Server" cmd /k "python app.py"

echo [ΒΗΜΑ 3/3] Ανοιγμα της εφαρμογης στον browser
timeout /t 3 /nobreak > NUL
start http://127.0.0.1:5000

echo.
echo  Η εφαρμογη ανοιξε στον browser.
echo.
pause
