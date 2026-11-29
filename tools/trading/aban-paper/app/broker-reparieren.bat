@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 t4_vorbereiten.py --reparieren --starten
if errorlevel 1 goto fehler
exit /b 0
:python
python t4_vorbereiten.py --reparieren --starten
if errorlevel 1 goto fehler
exit /b 0
:fehler
pause
exit /b 1
