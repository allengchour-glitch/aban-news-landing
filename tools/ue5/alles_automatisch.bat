@echo off
rem Ein Doppelklick: Unreal rendert Beat01, schliesst sich, daraus wird ue5-spielt.mp4,
rem dann oeffnet sich die Upload-Seite auf GitHub. Pfade unten bei Bedarf anpassen.
setlocal
set UE=C:\Users\allen\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe
set PROJEKT=C:\Users\allen\Downloads\GPStudio-Auto-5.9\GPStudio-5.9\GPStudio.uproject
set SKRIPT=%~dp0beat01_rendern.py
if not exist "%UE%" (echo Unreal nicht gefunden: %UE% & echo Pfad oben in dieser Datei anpassen. & pause & exit /b 1)
if not exist "%PROJEKT%" (echo Projekt nicht gefunden: %PROJEKT% & echo Pfad oben in dieser Datei anpassen. & pause & exit /b 1)
if not exist "%SKRIPT%" (echo beat01_rendern.py fehlt neben dieser Datei. & pause & exit /b 1)
echo 1/3 Unreal startet und rendert. Das Fenster schliesst sich danach von selbst (einige Minuten).
start "" /wait "%UE%" "%PROJEKT%" -ExecutePythonScript="%SKRIPT%" -GitarreAuto -nosound
if not exist "C:\Gitarrenlehrer\render\spielt\0000.png" (echo Keine Bilder entstanden. Output-Log in Unreal pruefen. & pause & exit /b 1)
echo 2/3 MP4 machen
set OHNE_PAUSE=1
call "%~dp0mp4_machen.bat"
echo 3/3 Hochladen: ue5-spielt.mp4 aus dem geoeffneten Ordner in die GitHub-Seite ziehen und "Commit changes" klicken.
start "" "https://github.com/allengchour-glitch/aban-news-landing/upload/main/gitarrenstudio-ue5-eingang"
explorer "C:\Gitarrenlehrer\fertig"
pause
