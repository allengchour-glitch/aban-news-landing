@echo off
rem Neon Jump: Doppelklick. Unreal rendert zwoelf Szenen und zwoelf grosse Titelbilder, daraus entsteht der Trailer.
rem Es entsteht ein eigenes kleines Projekt in C:\NeonJump. Deine anderen Projekte bleiben unberuehrt.
setlocal
set NEONJUMP_ORDNER=%~dp0.
set NEONJUMP_ZIEL=C:\NeonJump
if not exist "%~dp0paket\strand.json" (echo Bitte zuerst die ZIP-Datei ganz entpacken: Rechtsklick, Alle extrahieren. & pause & exit /b 1)
set UE=
for %%p in ("%USERPROFILE%\Epic Games" "%ProgramFiles%\Epic Games" "D:\Epic Games") do for %%v in (5.4 5.5 5.6 5.7 5.8 5.9) do if exist "%%~p\UE_%%v\Engine\Binaries\Win64\UnrealEditor.exe" set UE=%%~p\UE_%%v\Engine\Binaries\Win64\UnrealEditor.exe
if not defined UE (echo Unreal Engine nicht gefunden. Bitte den Pfad in dieser Datei bei "set UE=" eintragen. & pause & exit /b 1)
echo Unreal: %UE%
set PROJEKT=%NEONJUMP_ZIEL%\Projekt
if not exist "%PROJEKT%\Config" mkdir "%PROJEKT%\Config"
if not exist "%PROJEKT%\NeonJump.uproject" copy /y "%~dp0projekt\NeonJump.uproject" "%PROJEKT%\" >nul
if not exist "%PROJEKT%\Config\DefaultEngine.ini" copy /y "%~dp0projekt\DefaultEngine.ini" "%PROJEKT%\Config\" >nul
echo 1/2 Unreal startet, liest alles ein und rendert. Das dauert beim ersten Mal lange. Das Fenster schliesst sich am Ende selbst.
start "" /wait "%UE%" "%PROJEKT%\NeonJump.uproject" -ExecutePythonScript="%~dp0neonjump_trailer.py" -NeonJumpAuto -nosound
if not exist "%NEONJUMP_ZIEL%\render\00_strand\0000.png" (echo Es sind keine Bilder entstanden. Der Grund steht in %NEONJUMP_ZIEL%\protokoll.txt & start "" notepad "%NEONJUMP_ZIEL%\protokoll.txt" & pause & exit /b 1)
echo 2/2 Trailer schneiden
where ffmpeg >nul 2>nul || (echo ffmpeg fehlt. Einmal "winget install Gyan.FFmpeg" ausfuehren, dann schneiden.bat doppelklicken. & pause & exit /b 1)
call "%~dp0schneiden.bat"
