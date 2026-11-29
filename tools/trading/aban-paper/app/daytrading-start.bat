@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 daytrading_start.py
goto ende
:python
python daytrading_start.py
:ende
if errorlevel 1 pause
