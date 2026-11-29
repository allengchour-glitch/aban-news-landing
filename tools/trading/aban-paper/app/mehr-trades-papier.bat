@echo off
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 goto nodefehlt
where py >nul 2>&1
if errorlevel 1 goto python
py -3 daytrading_mehr_trades.py
goto ende
:python
python daytrading_mehr_trades.py
goto ende
:nodefehlt
echo Bitte zuerst Node.js ab Version 22.7 installieren.
echo Danach diesen Papier-Autobot erneut starten.
pause
exit /b 1
:ende
if errorlevel 1 pause
