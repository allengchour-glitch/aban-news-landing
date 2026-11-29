@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 daytrading_start.py --binance-live-anzeige --ohne-autobot --port 8783
goto ende
:python
python daytrading_start.py --binance-live-anzeige --ohne-autobot --port 8783
:ende
if errorlevel 1 pause
