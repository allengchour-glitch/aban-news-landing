@echo off
rem Macht aus den UE5-Bildern (C:\Gitarrenlehrer\render\<clip>\0000.png ...) vier MP4 in C:\Gitarrenlehrer\fertig.
rem Braucht ffmpeg: einmal in der Eingabeaufforderung "winget install Gyan.FFmpeg" und neu starten.
setlocal
set RENDER=C:\Gitarrenlehrer\render
set FERTIG=C:\Gitarrenlehrer\fertig
where ffmpeg >nul 2>nul || (echo ffmpeg fehlt. Bitte "winget install Gyan.FFmpeg" ausfuehren. & pause & exit /b 1)
if not exist "%FERTIG%" mkdir "%FERTIG%"
for %%n in (ruhe spricht spielt lob) do (
  if exist "%RENDER%\%%n\0000.png" (
    ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i "%RENDER%\%%n\%%04d.png" -an -c:v libx264 -crf 24 -pix_fmt yuv420p -movflags +faststart "%FERTIG%\ue5-%%n.mp4"
    echo ok ue5-%%n.mp4
  ) else (echo fehlt: %%n)
)
echo.
echo Fertig. Jetzt die MP4 aus %FERTIG% auf GitHub in den Ordner gitarrenstudio-ue5-eingang hochladen (Anleitung).
if defined OHNE_PAUSE exit /b 0
explorer "%FERTIG%"
pause
