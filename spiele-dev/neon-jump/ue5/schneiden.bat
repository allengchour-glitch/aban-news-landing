@echo off
rem Schneidet aus den Bildern in C:\NeonJump\render den Trailer mit Musik und Schlussbild.
setlocal enabledelayedexpansion
set Z=C:\NeonJump
if not exist "%Z%\teile" mkdir "%Z%\teile"
del /q "%Z%\teile\*.mp4" "%Z%\teile\liste.txt" 2>nul
for /d %%d in ("%Z%\render\*") do (
  if exist "%%d\0000.png" (
    ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i "%%d\%%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 "%Z%\teile\%%~nxd.mp4"
    echo file '%%~nxd.mp4'>>"%Z%\teile\liste.txt"
    echo ok %%~nxd
  )
)
ffmpeg -y -loglevel error -loop 1 -framerate 30 -t 4.2 -i "%~dp0schluss.png" -vf "scale=1920:1080,fade=t=in:st=0:d=0.3:color=white,fade=t=out:st=3.4:d=0.8,format=yuv420p" -c:v libx264 -crf 16 -r 30 "%Z%\teile\zz_schluss.mp4"
echo file 'zz_schluss.mp4'>>"%Z%\teile\liste.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "%Z%\teile\liste.txt" -i "%~dp0musik.mp3" -map 0:v -map 1:a -af "afade=t=in:d=0.2,afade=t=out:st=40.6:d=2" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "%Z%\neon-jump-trailer.mp4"
if not exist "%Z%\neon-jump-trailer.mp4" (echo Der Schnitt ging nicht. & pause & exit /b 1)
echo Fertig: %Z%\neon-jump-trailer.mp4 und die Titelbilder in %Z%\titelbilder
explorer "%Z%"
pause
