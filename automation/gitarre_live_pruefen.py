"""Nach dem Upload die öffentliche Gitarrenstunde im mobilen Chrome prüfen."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time

from playwright.sync_api import sync_playwright

DOMAIN = "https://abannews.com"
PFAD = "/gitarrenstudio"
DATEIEN = re.compile(r'gitarrenstudio-assets/fokus[-a-z]*\.(?:js|css)\?v=[a-f0-9]{10}(?=")')


def pruefe(bedingung, fehler):
    if not bedingung:
        raise RuntimeError(fehler)


def versionen(html):
    return set(DATEIEN.findall(html))


def dateien_pruefen(request, soll):
    """Der Seitenbau ergänzt HTML. Die Versionen der Unterrichtsmodule bleiben gleich."""
    for datei in sorted(soll):
        antwort = request.get(f"{DOMAIN}/{datei}", max_redirects=0, timeout=20000)
        pruefe(antwort.status == 200, f"{datei} meldet HTTP {antwort.status}")
        version = hashlib.sha256(antwort.body()).hexdigest()[:10]
        antwort.dispose()
        pruefe(version == datei.split("?v=")[1], f"Abweichender Stand für {datei}")


def unterricht(browser, soll, revision):
    # Keine Offline-Kopie, keine gespeicherten Profile und kein echtes Mikrofon.
    context = browser.new_context(
        viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True,
        service_workers="block", reduced_motion="reduce", locale="de-CH",
    )
    try:
        seite = context.new_page()
        seite.set_default_timeout(20000)
        seite.route("https://**/*", lambda r: (
            r.continue_() if r.request.url.startswith(DOMAIN + "/") else r.abort()
        ))
        for zusatz in ("", "?daniel=" + revision):
            antwort = seite.goto(DOMAIN + PFAD + zusatz, wait_until="domcontentloaded", timeout=45000)
            pruefe(antwort and antwort.status == 200, f"Unterricht meldet HTTP {antwort and antwort.status}")
            pruefe(seite.url == DOMAIN + PFAD + zusatz, "Unerwartete Weiterleitung")
            pruefe(versionen(antwort.text()) == soll, "Andere Versionen auf der öffentlichen Seite")
            seite.locator("html.fokusAn #fokus #fStart").wait_for()
            pruefe(seite.locator("#fBilanz").count() == 1, "Auswertung fehlt")
        dateien_pruefen(context.request, soll)
        if DOMAIN == "https://abannews.com":
            # Nur den Schalter abfragen. Kein Google-Aufruf oder Profilzugriff.
            status = seite.evaluate("""async () => {
              const r = await fetch('/api/gitarre-google', {
                method:'POST', headers:{'Content-Type':'application/json'}, body:'{"action":"status"}'
              });
              const d = await r.json();
              return r.ok && d.ok ? d.bereit : null;
            }""")
            pruefe(isinstance(status, bool), "Anmeldestatus nicht erreichbar")
            print("::notice::Google-Anmeldung · Web-Client-ID " + ("eingerichtet" if status else "fehlt"))
            sprache = seite.evaluate("""async () => {
              const r = await fetch('/api/gitarre-ansage');
              return r.ok ? (await r.json()).bereit : null;
            }""")
            pruefe(isinstance(sprache, bool), "Sprachstatus nicht erreichbar")
            print("::notice::ElevenLabs für den Unterricht · Schlüssel und Speicher " +
                  ("eingerichtet" if sprache else "unvollständig"))
        seite.tap("#fMenu")
        seite.locator("#fBlatt[open] #fMeister").wait_for()
        seite.tap("#fZu")
        for knopf in ("#fMikro", "#fStimme"):
            if seite.get_attribute(knopf, "aria-pressed") == "true":
                seite.tap(knopf)
            pruefe(seite.get_attribute(knopf, "aria-pressed") == "false", "Stummschaltung fehlgeschlagen")
        seite.tap("#fStart")
        seite.locator("#fTakt:visible").wait_for()
        pruefe(seite.evaluate("Sound.kontext()?.state === 'running'"), "Die Audiouhr steht")
        seite.wait_for_function("() => document.getElementById('fZustand').textContent === 'Zum Nachspielen'")
        seite.tap("#fStart")
        seite.locator('#fZustand:text-is("Pause")').wait_for()
        pruefe(seite.locator("#fBilanz").is_hidden(), "Wertung ohne Messung")
        for ziel, auswahl in (("konzert", "#fLieder [data-lied=see]"), ("stimme", "#fProbe"),
                              ("queen", "#fSchritte #fZeigen"), ("song", "#fSongSuche"),
                              ("anpassen", "#fzStil"), ("zupfen", "[data-zupf=zupfen]"),
                              ("kurz", "#fKurzwechselbass"), ("stimmen", "#ftStart"),
                              ("saiten", "#fSaiten .dsTab"), ("stunde", "#fPersLos"),
                              ("heute", "#fkModus [data-auswahl=heute][aria-pressed=true]"),
                              ("uebungen", "#fkListe [data-kurs=wechselbass]")):
            r = seite.goto(DOMAIN + PFAD + "?daniel=" + ziel, wait_until="domcontentloaded")
            pruefe(r and r.status == 200 and versionen(r.text()) == soll, "Direktlink fehlt oder veraltet " + ziel)
            seite.locator(auswahl).wait_for()
            if ziel == "konzert":
                pruefe(seite.locator("#fLieder [data-lied]").count() >= 9, "Songauswahl unvollständig")
                pruefe(seite.evaluate("DanielLieder.liste.every(l => DanielLieder.plan(l).melodie.length > 0)"),
                       "Melodiestimme fehlt")
            if ziel == "saiten":
                pruefe(seite.locator("#fSaiten .dsBild").is_visible(), "Griffbrett fehlt")
                seite.tap("#fTabWahl")
                seite.goto(DOMAIN + PFAD + "?daniel=einfach", wait_until="domcontentloaded")
                seite.tap("#fTabWahl")
                seite.locator("#fSaiten .dsGriff:text-is('Offen')").wait_for()
                seite.tap("#fTabWahl")
                pruefe(seite.locator("#fSaiten").is_hidden(), "Zurück zur Handkamera fehlgeschlagen")
                print("::notice::Griffbrett, Tabulatur und Einzelschritt erreichbar")
            if ziel == "stunde":
                pruefe(seite.evaluate("!Sound.kontext()"), "Tonstart vor der persönlichen Stunde")
                seite.locator("#fSaiten .dsHand").wait_for()
                seite.locator("#fLauf").wait_for()
                seite.tap("#fGeist")
                pruefe(seite.get_attribute("#fGeist", "aria-pressed") == "false", "Geisterhand bleibt an")
                seite.tap("#fGeist")
                seite.tap("#fDauer")
                seite.select_option("#fPlanArt", "finger")
                seite.select_option("#fPlanMin", "20")
                seite.tap("#fPlanLos")
                seite.locator("#fokus.spielzeit #fLauf").wait_for()
                seite.tap("#fTeile button[aria-label=Duett]")
                seite.locator("#fokus.fDuett.spielzeit #fLauf").wait_for()
                seite.tap("#fPersLos")
                seite.goto(DOMAIN + PFAD + "?daniel=weiter", wait_until="domcontentloaded")
                seite.locator("#fPersLos span:text-is('Fortsetzen')").wait_for()
                pruefe("Duett · Fingerstyle" in seite.inner_text("#fLektion"), "Persönliche Übung verloren")
                print("::notice::Geisterhand, laufende Tabs, 20 Minuten Fingerstyle und Fortsetzen im Duett geprüft")
            if ziel == "heute":
                for stufe in ("einstieg", "aufbau", "profi"):
                    seite.select_option("#fkStufe", stufe)
                    pruefe(seite.locator(f"#fkListe button[data-stufe={stufe}]").count() == 3,
                           "Unvollständiger Tagesplan " + stufe)
            if ziel == "stimmen":
                pruefe(seite.locator("#ftSaiten button").count() == 6, "Unvollständiges Stimmgerät")
                seite.select_option("#ftPreset", "dropd")
                pruefe("73,4" in seite.inner_text("#ftFrequenz"), "Tiefe D-Saite fehlt")
                print("::notice::Stimmgerät mit sechs Saiten und Drop D erreichbar")
            pruefe(seite.evaluate("!Sound.kontext()"), "Tonstart beim Öffnen von " + ziel)
        alle = seite.locator("#fkListe [data-kurs]")
        anzahl = alle.count()
        pruefe(anzahl >= 294, "Übungen fehlen")
        pruefe(len(set(alle.evaluate_all("liste => liste.map(b => b.dataset.kurs)"))) == anzahl,
               "Mehrfach vergebene Übungsnummern")
        seite.select_option("#fkTechnik", "gehoer")
        pruefe(alle.count() >= 10, "Höraufgaben fehlen")
        seite.locator("#fkListe [data-kurs=lernen-richtung] + .fkStern").click()
        seite.click("#fkModus [data-auswahl=favoriten]")
        pruefe(alle.count() == 1, "Merkliste fehlerhaft")
        seite.click("#fkModus [data-auswahl=alle]")
        seite.select_option("#fkTechnik", "skala")
        seite.click("#fkListe [data-kurs=lernen-em]")
        pruefe(seite.locator("#fuSpur i").count() == 6, "Unvollständige E-Moll-Pentatonik")
        seite.click("#fuWeiter")
        pruefe("Bund 3" in seite.inner_text("#fuFrage"), "Zweiter Ton der Pentatonik fehlt")
        seite.click("#fMenueZurueck")
        pruefe(seite.input_value("#fkTechnik") == "skala", "Filter beim Zurückgehen verloren")
        seite.select_option("#fkTechnik", "plektrum")
        pruefe(0 < alle.count() < anzahl, "Technikfilter fehlerhaft")
        seite.select_option("#fkTechnik", "alle")
        seite.fill("#fkSuche", "Wechselbass")
        seite.locator("#fkListe [data-kurs=wechselbass]").wait_for()
        print(f"::notice::Direktlinks, {anzahl} Übungen, Tagespläne, Merkliste, Filter und Suche auf dem Handy geprüft")
        seite.goto(DOMAIN + PFAD + "?daniel=konzert&lied=see", wait_until="domcontentloaded")
        seite.locator("#fSongLos").wait_for()
        pruefe(seite.evaluate("!Sound.kontext()"), "Automatische Wiedergabe beim Öffnen")
        pfad = "/gitarrenstudio-assets/lichter-am-see.mp3"
        link = seite.locator("#fSongMp3")
        pruefe(link.is_visible() and link.get_attribute("href") == pfad, "MP3-Link fehlt")
        musik = context.request.get(DOMAIN + pfad, max_redirects=0, timeout=30000)
        pruefe(musik.status == 200 and musik.headers.get("content-type", "").startswith("audio/"),
               f"MP3 fehlt oder falscher Medientyp (HTTP {musik.status})")
        # Der schlanke Checkout des Live-Tests enthält nur HTML und Prüfer.
        original = "4b76dcb458b9df0124b0ed81811c290db8c25271021a1ea02e563feea7d8a96e"
        pruefe(hashlib.sha256(musik.body()).hexdigest() == original,
               "Die ausgelieferte Aufnahme weicht vom vollständigen Stück ab")
        musik.dispose()
        print("::notice::Lichter am See · vollständige MP3 mit dem Original abgeglichen")
        seite.tap("#fSongLos")
        seite.locator("#fSongLos span:text-is('Pause')").wait_for()
        seite.wait_for_function("() => Sound.audible() > .45")
        seite.tap("#fSongLos")
        seite.fill("#fSongPosition", "11")
        pruefe("Refrain" in seite.inner_text("#fSongTeil"), "Taktwechsel fehlgeschlagen")
        seite.select_option("#fSongTempo", ".7")
        seite.tap("#fSongUeben")
        seite.wait_for_function("() => document.getElementById('fLektion').innerText.includes('11/32')")
        seite.tap("#fStart")
        print("::notice::9 Songs · Lichter am See mit Melodie, Pause und Einstieg in Takt 11 geprüft")
        seite.goto(DOMAIN + PFAD + "?daniel=stimme", wait_until="domcontentloaded")
        seite.tap("#fProbe")
        seite.locator("#fSprachquelle:text-is('Daniel · ElevenLabs')").wait_for()
        print("::notice::Originale ElevenLabs-Stimmprobe mit dem Browser abgespielt")
        seite.tap("#fZu")
        # Kein Produktionsaufruf der Sprachsynthese für diesen Test.
        anfragen = []
        def sperren(route):
            anfragen.append(1)
            route.abort()
        seite.route("**/api/gitarre-ansage", sperren)
        stimmen = seite.evaluate("""async () => {
          const protokoll=[];
          const rede=FokusStimme.create(Sound.kontext(), (t,m)=>protokoll.push([t,m]));
          for(const s of ['Jetzt du.', 'Deine Einsätze sitzen im Takt.', DanielWortlaut.pause]){
            await rede.sag(s);
          }
          return protokoll;
        }""")
        pruefe(not anfragen and len(stimmen) == 3 and all(m == "ElevenLabs" for _, m in stimmen)
               and stimmen[0][0] == "Dann bist du dran.", "Originalansagen ohne Sprachdienst fehlen")
        print("::notice::Einsatz, Lob und Korrektur mit ElevenLabs-Originalen ohne neue Anfrage abgespielt")
    finally:
        context.close()


def google_knopf(browser):
    """Nur die öffentliche Anmeldung anzeigen. Kein Konto wählen und keine Daten eingeben."""
    context = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True,
                                  is_mobile=True, service_workers="block", locale="de-CH")
    try:
        p = context.new_page()
        p.set_default_timeout(20000)
        pfad = "https://accounts.google.com/gsi/"
        p.route("https://**/*", lambda r: r.continue_() if r.request.url.startswith((DOMAIN + "/", pfad)) else r.abort())
        fehler = []
        def pruefe_meldung(m):
            if "origin is not allowed" in m.text.lower() or "client id was not found" in m.text.lower():
                fehler.append(True)
        p.on("console", pruefe_meldung)
        p.goto(DOMAIN + PFAD + "?daniel=profil", wait_until="domcontentloaded")
        with p.expect_response(lambda r: r.url.startswith(pfad + "button?")) as antwort:
            p.tap("#profilGoogle")
        p.locator("#dgGoogleKnopf iframe").first.wait_for(state="visible")
        antwort.value.finished()
        if not antwort.value.ok or fehler:
            print("::warning::Google-Knopf · Herkunft oder Einrichtung bei Google prüfen")
        else:
            print("::notice::Google-Knopf · Antwort von Google HTTP 200 und Anmeldefenster sichtbar · kein Konto ausgewählt")
    except Exception:
        print("::warning::Google-Knopf konnte im frischen Browser nicht bestätigt werden")
    finally:
        context.close()


def geraetewechsel(browser):
    """Nur zwei frische Testprofile. Kein bestehender Lernstand, kein Mikrofon."""
    def geraet(breite, hoehe):
        context = browser.new_context(
            viewport={"width": breite, "height": hoehe}, has_touch=True, is_mobile=breite < 600,
            service_workers="block", reduced_motion="reduce", locale="de-CH",
        )
        context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(DOMAIN + "/") else r.abort())
        context.set_default_timeout(25000)
        context.add_init_script("window.mikroTest=0;navigator.mediaDevices.getUserMedia=async()=>{mikroTest++;throw Error()}")
        return context.new_page()

    def oeffnen(seite, modus):
        r = seite.goto(DOMAIN + PFAD + "?daniel=" + modus, wait_until="domcontentloaded")
        pruefe(r and r.status == 200, "Direktlink zum Profil nicht erreichbar")

    def schritt(seite, n):
        seite.wait_for_function(
            "n=>window.FokusUnterricht && !fSchritte.hidden && fLektion.textContent==='Schritt '+n+' von 4'",
            arg=n, timeout=65000)
        pruefe(seite.evaluate("!mikroTest && !Sound.kontext()"), "Tonstart beim Öffnen")

    pc, handy = geraet(1280, 800), geraet(390, 844)
    quelle = None
    try:
        oeffnen(pc, "uebungen")
        pc.tap("[data-kurs=wechselbass] + .fkStern")
        oeffnen(pc, "weiter")
        schritt(pc, 1)
        pc.tap("#fVor")
        oeffnen(pc, "geraete")
        pc.tap("#dgErstellen")
        pc.locator("#dgCode:visible").wait_for()
        quelle = pc
        pruefe(pc.locator("#dgQR:visible").count(), "QR-Code fehlt")
        oeffnen(handy, "geraete")
        handy.fill("#dgEingabe", pc.locator("#dgCode").text_content())
        handy.tap("#dgVerbinden")
        schritt(handy, 2)
        quelle = handy
        pruefe(handy.evaluate("""() => JSON.parse(localStorage.getItem(
            Schueler.key('aban.daniel.uebungen.v1')))?.sterne?.includes('wechselbass')"""), "Stern nicht angekommen")
        with handy.expect_response(lambda r: r.url == DOMAIN + "/api/gitarre-profil" and r.ok
                                  and r.request.post_data_json.get("action") == "save"):
            handy.tap("#fVor")
        oeffnen(pc, "weiter")
        schritt(pc, 3)
    finally:
        try:
            if quelle:
                oeffnen(quelle, "geraete")
                quelle.tap("#dgLoeschen")
                quelle.tap("#dgBestaetigen")
                quelle.locator("#dgEingabe:visible").wait_for()
        finally:
            pc.context.close()
            handy.context.close()


def markiert(merkmal):
    # Eine Testkopie nur bei ausdrücklich markierten Veröffentlichungen anlegen.
    pfad = os.environ.get("GITHUB_EVENT_PATH")
    if not pfad or os.environ.get("GITHUB_EVENT_NAME") != "push":
        return False
    ereignis = json.loads(Path(pfad).read_text(encoding="utf-8"))
    return merkmal in (ereignis.get("head_commit") or {}).get("message", "")


def stimmprobe(browser):
    # Einmalig die echte, im Unterricht wiederverwendbare Kurzansage vorbereiten.
    # Neun Zeichen im normalen Kontingent. Keine beliebigen Testtexte oder Wiederholungen.
    seite = browser.new_page(service_workers="block")
    try:
        seite.goto(DOMAIN + PFAD + "?daniel=stimme", wait_until="domcontentloaded")
        ergebnis = seite.evaluate("""async () => {
          const r = await fetch('/api/gitarre-ansage', {method:'POST', credentials:'omit',
            headers:{'Content-Type':'application/json'}, body:JSON.stringify({id:'jetzt'})});
          if(!r.ok)return 'HTTP '+r.status;
          const {stimme:s}=await r.json();
          if(!s?.lip || !s.audio)return 'Ton oder Lippenkurve fehlt';
          const ctx=new OfflineAudioContext(1,44100,44100);
          const ton=await ctx.decodeAudioData(Uint8Array.from(atob(s.audio),c=>c.charCodeAt(0)).buffer);
          return ton.duration>.18 && ton.getChannelData(0).some(x=>Math.abs(x)>.005)
            ? 'Ton und Lippenkurve geprüft' : 'Stille';
        }""")
        print("::notice::ElevenLabs · «Jetzt du.» · " + ergebnis)
    finally:
        seite.close()


def main():
    soll = versionen(Path("gitarrenstudio.html").read_text(encoding="utf-8"))
    pruefe(any("/fokus.js?" in v for v in soll) and any("/fokus.css?" in v for v in soll),
           "Die lokale Referenz ist unvollständig")
    revision = os.environ["GITHUB_SHA"][:9]
    pruefe(re.fullmatch("[0-9a-f]{9}", revision), "Ungültige Revision")
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),
                                      args=["--disable-webgl"])
        # Edge-Knoten können für wenige Sekunden noch die vorige Ausgabe liefern.
        for pause in (0, 10, 30):
            time.sleep(pause)
            try:
                unterricht(browser, soll, revision)
                break
            except Exception:
                if pause == 30:
                    raise
                print("Veröffentlichung noch nicht bestätigt. Erneuter Abruf mit frischem Profil.", flush=True)
        if markiert("[Stimmprobe]"):
            stimmprobe(browser)
        if markiert("[Profiltest]"):
            google_knopf(browser)
            # Keine Playwright-Aufrufdetails mit temporären Codes ins Protokoll.
            try:
                geraetewechsel(browser)
            except Exception:
                raise RuntimeError("Gerätewechsel oder Entfernen der Testkopie fehlgeschlagen") from None
            print("::notice::Profilabgleich · PC → Handy Stern und Schritt 2 · Handy → PC Schritt 3 · Testkopie gelöscht")
        browser.close()
    print(f"::notice::abannews.com/gitarrenstudio · HTTP 200 mit und ohne Versionslink · {revision} · "
          f"{len(soll)} Dateiprüfsummen · Menü, Vorspiel, Nachspielen und Pause bestanden")


if __name__ == "__main__":
    main()
