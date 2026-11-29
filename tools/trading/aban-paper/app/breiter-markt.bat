@echo off
cd /d "%~dp0"
echo Bitte den bisherigen Papier-Server vorher mit Strg+C beenden.
where node >nul 2>&1
if errorlevel 1 goto nodefehlt
where py >nul 2>&1
if errorlevel 1 goto python
py -3 daytrading_start.py --breiter-markt --papier-maximum --autobot-profil scalping-aggressiv-v1 --port 8781
goto ende
:python
python daytrading_start.py --breiter-markt --papier-maximum --autobot-profil scalping-aggressiv-v1 --port 8781
goto ende
:nodefehlt
echo Bitte Node.js ab Version 22.7 installieren.
:ende
if errorlevel 1 pause
