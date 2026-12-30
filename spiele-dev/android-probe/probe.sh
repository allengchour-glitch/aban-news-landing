set -eu
export PATH="$ANDROID_HOME/build-tools/35.0.0:$ANDROID_HOME/platform-tools:$PATH"
SITZUNG=$(printf "%s" "Android-$SITZUNG" | sha256sum | cut -c1-32)
jar="$ANDROID_HOME/platforms/android-35/android.jar"
p=spiele-dev/android-probe
mkdir -p apk/classes apk/res/drawable-nodpi apk/assets/www
cp icons/arcade-app-192.png apk/res/drawable-nodpi/icon.png
cp -r js css icons assets minispiele *.html apk/assets/www/
sed -i 's|<head>|<head><script src="/app.js"></script>|' apk/assets/www/*.html
cp "$p/lobby.html" apk/assets/www/spiele-duell.html
echo "window.TEST='$SITZUNG';window.GAST=$([ "$ROLLE" = Gast ] && echo true || echo false);" >apk/assets/www/app.js
cat "$p/app.js" "$p/probe.js" >>apk/assets/www/app.js
javac -source 8 -target 8 -cp "$jar" -d apk/classes "$p"/*.java
d8 --min-api 26 --lib "$jar" --output apk apk/classes/com/abannews/spiele/*.class
aapt2 compile --dir apk/res -o apk/res.zip
aapt2 link -o apk/probe.apk -I "$jar" --manifest "$p/AndroidManifest.xml" apk/res.zip
cd apk
zip -qr probe.apk classes.dex assets
zipalign -f 4 probe.apk test.apk
keytool -genkeypair -keystore debug.p12 -storepass android -alias debug -keyalg RSA -validity 2 -dname CN=Emulator
apksigner sign --ks debug.p12 --ks-pass pass:android test.apk
adb install -g test.apk
adb logcat -c
pkg=com.abannews.spiele
adb shell am start -n "$pkg/.Spiele" -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT https://abannews.com/spiele-duell#duo
status(){ adb logcat -d -s chromium:I | grep -oE 'PROBE [A-Za-z0-9_-]+' || true; }
pause=0
for i in {1..155};do
  out=$(status)
  if grep -q 'PROBE Fertig' <<<"$out";then echo "$out";exit 0;fi
  if grep -q 'PROBE Fehler' <<<"$out";then break;fi
  if [[ "$ROLLE" == Gast && "$pause" == 0 ]] && grep -q 'PROBE Wechsel' <<<"$out";then
    pause=1
    adb shell input keyevent 3
    sleep 8
    adb shell dumpsys notification --noredact | grep -q "Spieleinladung" || { echo "Meldung fehlt";exit 1; }
    echo MeldungOK
    sleep 27
    adb shell am start -n "$pkg/.Spiele" -a android.intent.action.MAIN
  fi
  sleep 2
done
status
adb logcat -d | grep -oE 'FATAL EXCEPTION: [a-z]+|Uncaught [A-Za-z]+Error|net::[A-Z_]+' |sort -u || true
exit 1
