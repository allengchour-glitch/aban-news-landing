@echo off
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 goto nodefehlt
where py >nul 2>&1
if errorlevel 1 goto python
py -3 daytrading_start.py --daueranalyse --autobot-starten --autobot-profil scalping-aggressiv-v1 --port 8781
goto ende
:python
python daytrading_start.py --daueranalyse --autobot-starten --autobot-profil scalping-aggressiv-v1 --port 8781
goto ende
:nodefehlt
echo Bitte zuerst Node.js ab Version 22.7 installieren.
echo Danach diesen Papier-Autobot erneut starten.
pause
exit /b 1
:ende
if errorlevel 1 pause
