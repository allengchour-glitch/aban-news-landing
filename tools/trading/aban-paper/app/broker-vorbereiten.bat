@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 t4_vorbereiten.py --installieren --starten
goto ende
:python
python t4_vorbereiten.py --installieren --starten
:ende
if errorlevel 1 pause
