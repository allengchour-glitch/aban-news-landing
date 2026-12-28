## 🆕 18.12.2026 abends (Betreiber «ja») — Microsoft-Store 50042597: Feed aus Google Merchant Center importieren
Befund (Cowork-Bericht): Store hat 0 Produkte, einziger Feed «Default Catalog» (manuell, DE/Deutschland, leer). Darum liefern die 3 Shopping-Kampagnen nichts aus.
AUFGABE (ändern erlaubt, nur dies): ads.microsoft.com → Tools → Merchant Center → Manage stores → Store 50042597 → Feeds → Feed hinzufügen → «Aus Google Merchant Center importieren» (Google-Konto 5797470070; Google-Anmeldung/Zustimmung macht der Betreiber selbst, kein Passwort an Claude). Einstellungen: Land Schweiz, Sprache Deutsch, Feedbezeichnung CH, tägliche Aktualisierung, Name «Google-Import CH». Den bestehenden Feed «Default Catalog» NICHT löschen oder ändern. KEINE Kampagnen ändern. Danach nach 10–30 Minuten berichten: Produktzahl gesamt/aktiv/abgelehnt, die häufigsten Ablehnungsgründe, Screenshot der Feed-Seite. Wichtig: der Import kann sehr viele Produkte bringen (Google-Konto hat ~250'000) — NICHT einschränken, nur melden; die Einschränkung auf Uhren/Schmuck macht die Sitzung danach in den Produktgruppen.
Die Microsoft-Seite «Überprüfung der Identität des Inserenten» NICHT ausfüllen: sie betrifft nur Werbung für EU/Australien; wir werben nur in CH/LI. Keine Ausweise hochladen.

## 🆕 18.12.2026 abends — Microsoft Merchant Center prüfen (nur ansehen, nichts ändern)
Befund aus Cowork: In der Shopping-Kampagne «Uhren-Test 1205» (Konto G107RP8C) ist die Option «Nach Land/Region des Angebots filtern» ausgegraut; Meldung «Mindestens eine Feedbezeichnung oder ein Verkaufsland muss ausgewählt werden». Die drei Shopping-Kampagnen haben seit Start 0 Impressionen, Store-ID 50042597. Vermutung: Der Store im Microsoft Merchant Center hat keinen Feed mit Land/Feedbezeichnung oder keine genehmigten Produkte.
AUFGABE: Microsoft Merchant Center (ads.microsoft.com (Microsoft Advertising, Konto G107RP8C) → linkes Menü Tools → Merchant Center → Manage stores (Warenkorb-Symbol); eine eigene Merchant-Center-Adresse gibt es nicht, laut Microsoft-Hilfe https://help.ads.microsoft.com/#apex/ads/en/51085/1) → Stores → Store 50042597: (1) Status des Stores, (2) Anzahl Produkte gesamt / genehmigt / abgelehnt, (3) Registerkarte Feeds: Feedname, Quelle (Google-Import oder Shopify), Land, Feedbezeichnung, Fehler, letztes Update, (4) Registerkarte Diagnose: die häufigsten Ablehnungsgründe, (5) Verknüpfung mit dem Werbekonto G107RP8C. Alles als kurzen Bericht in dropship/COWORK-QUITTUNG.md (oder dem Betreiber im Chat), mit Screenshots der Feed- und Diagnoseseite. NICHTS ändern, nichts löschen, kein Feed neu anlegen.

# COWORK-BEFEHL — Fassung 21.09.2026, 09:40 UTC (für heute Abend)

## ✅ 18.12.2026 — Portal-Aufgaben: STAND 16:40 UTC (nichts mehr für Cowork offen)
- CJ-Disputes LX1066 (SH2612181304191336100) und LX1062 (zurückgezogen, Ersatz angenommen) per CJ-API von der Cloud-Sitzung erledigt; im Portal unter «Dispute» sichtbar, kein weiteres Ticket nötig. Tickets T202612131732483771 und T202612181040023531 vom Betreiber beantwortet.
- Meta Ads Manager: «Adapter mit USB-Ladung» steht auf Off, nichts zu veröffentlichen (Cowork bestätigt).
- Instagram: Bio gespeichert (Cowork). **Offen nur für den Betreiber in der App:** Name `LuxeStyle | Schmuck & Uhren Schweiz` und «Auffälliger Folgen-Button».
- Quittungsdatei `COWORK-QUITTUNG.md` entfällt (Cowork hat auf dem PC kein Git/Shell).

## 🆕 26.11.2026 abends — Microsoft + Trustpilot in DEINEM Browser (diesen Block 1:1 in Claude/Cowork auf dem PC einfügen)
> Warum über dich: Die Cloud-Sitzung hat keinen Login bei Microsoft und Trustpilot. Trustpilot hat einen Bot-Schutz, der nicht umgangen werden darf.
> Dein PC ist für die Cloud nicht erreichbar («MSI»: Ordner nicht freigegeben; meist hilft ein Update der Claude-App unter Windows).

```
Du arbeitest in meinem eingeloggten Browser. Nichts bezahlen, keine Kampagne, kein Guthaben, keine Identitätsprüfung mit Ausweis.
Passwort/2FA gebe ich selbst ein. Jede Aufgabe mit Screenshot quittieren.

1) SHOPIFY (admin.shopify.com, Shop LuxeStyle): Onlineshop → Einstellungen (Preferences) → «Bild für soziale Medien und SEO» →
   Meta-Beschreibung ersetzen durch genau diesen Text und speichern:
   LuxeStyle aus Belp: Mode, Beauty, Technik und Wohnen. Lieferung nur in die Schweiz und nach Liechtenstein. 30 Tage Rückgabe, ausser selbst gestaltete Artikel.

2) MICROSOFT (ads.microsoft.com, Werbekonto «LuxeStyle» G1203U3V): Tools → Merchant Center → Store 50042597 «LuxeStyle CH» → Edit →
   Store-Beschreibung ersetzen durch genau diesen Text und speichern:
   LuxeStyle aus Belp, Schweiz. Mode, Beauty, Technik und Wohnen. Lieferung nur in die Schweiz und nach Liechtenstein. Lieferzeit ab Schweizer Lager meist 2 bis 3 Werktage, sonst 7 bis 20 Werktage, nach Liechtenstein 15 bis 45 Tage. 30 Tage Rückgabe, ausser selbst gestaltete Artikel. Kontakt info@luxestyle.ch.
   ERST DANACH: Merchant Center → Summary → Reiter «Product issues» → «Request a review» (es gibt nur EINEN Versuch).
   Fehlt der Knopf: Screenshot, nichts anderes klicken. NICHT: Geldmittel, Kampagne, Performance Max, App «Microsoft Channel», Autopilot verbinden.

3) TRUSTPILOT (signup.business.trustpilot.com/create-account): Land Switzerland, Firma «LuxeStyle», Website luxestyle.ch,
   E-Mail info@luxestyle.ch, Kontaktdaten wie im Impressum (luxestyle.ch/policies/legal-notice). Kein Abo, nur Gratisplan.
   Aktivierungslink aus dem Postfach info@luxestyle.ch öffnen. AGB zeige ich mir an und bestätige selbst.
   Danach: Invitations → Emails → «Automatic Feedback Service (AFS)» → Set up → die eindeutige AFS-E-Mail-Adresse kopieren und MIR melden.
   Keine Einladungen selbst verschicken, keine Kontakte hochladen.
```
**Quittung an die Cloud-Sitzung:** (1) «Shopify gespeichert» → ich prüfe `shop.description`. (2) «Review beantragt» → ich schaue 5 Tage ins Postfach. (3) Die AFS-Adresse → ich baue die Einladung an ALLE Besteller (nicht selektiv) und den Datenschutz-Satz.
**ChatGPT-Profil** geht nur mit deinem Ausweis (Persona) — Schritte in `dropship/KUNDEN-WEGE-2611.md` Punkt 2.

## ✅ 20.10. 21:40 UTC — HETZNER-BOT LÄUFT WIEDER (erledigt, nichts mehr zu tun; nur eine Empfehlung unten)
**Nachgemessen im Repo (nicht nur am Bildschirm):** `Bot-Puls` von `luxe-agent` um 21:35:45 UTC (Commit `0820b260b9`), dazu die vier Auftrags-Claims (`cj-reelquellen`, `server-zustand`, `storefront-18.`/`19.10.`) — `bot_puls.py`: «Puls frisch, keine hängenden Aufträge». Der Token ist gültig und schreibberechtigt, **läuft nicht ab** (GitHub meldet kein Ablaufdatum; im Puls steht `token_ablauf: keiner`). Die Web-Konsole hatte beim Einfügen `_` in `-` getauscht (3×) — das Skript hat es selbst zurückgetauscht.
**Empfehlung (kein Muss, 3 Minuten):** der Token stand im Chat. Wenn dich das stört: bei GitHub einen neuen anlegen (gleiche Einstellungen), den alten löschen, auf dem Server `bash t.sh` erneut (die Datei `t.sh` liegt noch in /root; sonst die zwei Zeilen von oben) und den neuen Token einfügen. Danach `history -c`.
**Was jetzt wieder läuft:** Reel-Quellvideos vom CJ-Server (blockiert seit 18.10., Reel-Motor bekommt Nachschub), Storefront-Wahrheit von einer echten Besucher-IP, Server-Zustand, Pinterest-Pins (frische Tagesaufträge), Wartungsaktionen.

## 🆕 20.10. 20:20 UTC — URSACHE DES STUMMEN BOTS GEFUNDEN (dein Journal-Auszug): der Agent läuft, aber GitHub-Zugang fehlt → neuer Token nötig (5 Min, einmalig)
**Was dein Journal beweist:** `luxe-agent` läuft alle 5 Minuten (19:53, 19:58 …), legt seine Aufträge an — und **jeder Push scheitert** mit `fatal: could not read Username for 'https://github.com'`. Die Remote-URL der Klone trägt keinen gültigen Token mehr. Folge: kein Auftrag wird geclaimt, kein Puls, der Wächter pusht auch nichts (seit 16.10. 06:08 UTC). **Wahrscheinlichste Ursache:** ein fein abgestufter GitHub-Token (30 Tage Laufzeit) ist abgelaufen — dasselbe Muster hat dein `github_key` in der Cloud-Sitzung: der läuft **am 21.10. 02:04 UTC ab** (gemessen). Warum mein Skript vom 19.10. «grün» meldete: Lesen geht bei einem öffentlichen Repo auch ohne Anmeldung — `ls-remote` und die Push-Probe (`--dry-run`) beweisen **nur Lesen**. Das ist jetzt behoben (echte Schreibprobe).
**Schritt 1 — Token anlegen** (github.com, am Handy oder PC, Konto allengchour-glitch): Settings → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token · Name `luxe-hetzner` · **Ablauf: 1 Jahr** (Termin in 11 Monaten in den Kalender) · Repository access: **Only select repositories → aban-news-landing** · Repository permissions → **Contents: Read and write** · Generate · den Token **einmal kopieren** (beginnt mit `github_pat_`). *(Alternative ohne Ablauf: «Tokens (classic)», Haken `repo`, «No expiration» — gilt dann aber für ALLE deine Repos.)*
**Schritt 2 — auf dem Server** (SSH-Terminal am PC, wie vorhin — dort geht das Einfügen; zwei Zeilen, jede mit Enter):
```
curl -fsSL -o t.sh raw.githubusercontent.com/allengchour-glitch/aban-news-landing/claude/luxestyle-status-tztnn1/server/token-setzen.sh
bash t.sh
```
Dann fragt es **«GitHub-Token einfügen (Eingabe bleibt unsichtbar)»** → Token einfügen → Enter. Es prüft den Token gegen GitHub (Gültigkeit, Ablauf, Schreibrecht), setzt die Remote-URL der drei Klone, startet Agent und Wächter einmal und sagt am Ende **«✅ Der Agent hat ohne Push-Fehler gearbeitet»** — oder zeigt die Fehlerzeilen. Der Token wird nie ausgegeben und landet nicht im Verlauf. Die letzten ~15 Zeilen als Bild schicken genügt.
**Was danach von selbst passiert:** in ~10 Min ein Commit «Bot-Puls» im Repo, die Zeile «BOT STILL» verschwindet; der Server merkt sich das Ablaufdatum, und die Ampel warnt **14 Tage vorher** («BOT-TOKEN läuft in n Tagen ab») — das war die Lücke. Die 20 veralteten Pinterest-Aufträge vom 18./19.10. habe ich verworfen (sonst wären sie als 20-Pin-Stoss gelaufen; die Queue bleibt, der nächste Tagesplan legt frische an); der Video-Download-Auftrag für die Reels und die Storefront-Prüfungen laufen nach dem Fix an.
**Auch dein `github_key` in der Claude-Umgebung läuft am 21.10. 02:04 UTC ab** — in den Umgebungs-Einstellungen durch einen neuen ersetzen (gleiche Anleitung, 1 Jahr), falls du ihn für etwas brauchst (ich nutze ihn nur lesend; Pushen läuft über den Sitzungs-Proxy).
**Wenn `token-setzen.sh` die Schreibprobe fälschlich ablehnt** (der Positivpfad war in der Cloud nicht prüfbar): `OHNE_PROBE=1 bash t.sh` — den Beweis liefert dann der Agentenlauf am Ende.

## 🆕 20.10. 19:45 UTC — Nachtrag zu «luxe-agent.timer WIE FIX» (dein Screenshot): der Lauf vom 19.10. hat geklappt, aber kein Puls kam — und der neue Befehl wurde in der Konsole zerhackt
**Was dein Screenshot zeigt (gemessen):** Oben steht der ALTE Lauf vom **19.10. ~04:40 UTC** (Beleg: `60d72254` ist unser Commit «Ledger-Drift auto» von 19.10. 04:38) — Timer an, Platte 88 → 83 %, Push-Probe ohne Fehler. **Trotzdem kam seither kein Bot-Puls** (letzter `luxe-agent`-Commit im Repo: 16.10. 06:08). Das Wiederbeleben allein hat es also nicht gelöst; es gibt einen zweiten Grund, und der steht im Journal des Agenten (bisher wurde die Fehlermeldung nach 100 Zeichen abgeschnitten — nur der Befehl, nie GitHubs Antwort; seit heute behoben, siehe unten).
**Unten ist der neue Versuch gescheitert:** `curl: (6) Could not resolve host: https` und `-bash: //raw.githubusercontent.com/…: No such file or directory`. Das Fehlerbild passt dazu, dass die Konsole beim Einfügen aus **`:` ein `;`** und aus **`|` ein `\`** gemacht hat (Umschalttaste geht für diese Zeichen verloren — Ableitung aus der Fehlermeldung, nicht gemessen). Darum jetzt Befehle **ohne `:` `|` `_` `&` `>`** — jede Zeile einzeln, danach Enter.
**Schritt 1 (30 Sekunden, nur lesen) — das ist die Antwort auf «warum kein Puls»:** in der Hetzner-Konsole eingeben (Buchstaben, Bindestriche, Punkte — nichts Heikles):
```
journalctl -u luxe-agent.service -n 60 --no-pager
```
und **ein Foto/Screenshot der letzten ~25 Zeilen schicken.** Dort steht nach «Puls nicht gepusht» der Grund (Berechtigung 403? Netz? Platte?).
**Schritt 2 (nur falls du ihn noch einmal laufen lassen willst; zwei Zeilen, jede mit Enter):**
```
curl -fsSL -o wb.sh raw.githubusercontent.com/allengchour-glitch/aban-news-landing/claude/luxestyle-status-tztnn1/server/server-wiederbeleben.sh
bash wb.sh
```
(Ohne «https://» nimmt curl zuerst http und folgt der Weiterleitung auf https — gemessen 20.10.: HTTP 200, Datei byte-gleich mit dem Repo, `bash -n` ok.) Das Skript hat ab heute einen neuen Abschnitt **«4c) Warum kein Puls?»**: er zeigt am Ende die Fehlerzeilen des Agenten und ob im Klon ungepushte Commits liegen — das Foto davon genügt.
**Zeigt das Journal «Permission … denied / 403»** → Token-Recht fehlt. Dann schick mir nur das Foto; für den neuen Token nenne ich dir einen Weg, der ohne `_` und `|` auskommt (ein Token enthält `_` und würde in dieser Konsole vermutlich zerhackt). **Zeigt es «Could not resolve host»** → Hetzner-Netz (Wartung läuft seit 15.10.).

## 🆕 20.10. 19:00 UTC — «luxe-agent.timer WIE FIX» (Betreiber 20.10.): Hetzner-Agent steht seit 16.10. 06:08 UTC — EIN Befehl in der Hetzner-Konsole (2 Min)
**Was gemessen ist:** letzter Puls 16.10. 06:08 UTC, Agent UND Wächter stehen gleichzeitig (108 h); die Cloud-Sitzung kommt nicht auf den Server (Port 22 gesperrt) — von hier ist nur das Prüfen/Vorbereiten möglich, das Starten geht nur bei dir.
**Wahrscheinliche Ursachen (das Skript prüft alle drei und behandelt, was es findet):** (1) **Hetzner-Netz** — status.hetzner.com (QUELLE, abgerufen 20.10. 18:30 UTC): «Urgent maintenance on all core routers» seit 15.10. 10:00 UTC *läuft noch*, dazu «vSwitch MAC learning» seit 19.10. 21:00 UTC (untersucht); ein Server ohne Route zu GitHub kann weder holen noch pushen; (2) abgelaufener GitHub-Token im Git-Remote der Klone (`ghp_…`), dann scheitert schon `git fetch`; (3) Platte voll («/» stand 13.10. auf 90 %).
**Schritte (Hetzner-Konsole, nicht SSH-Terminal am PC nötig):** console.hetzner.cloud → Projekt → Server 46.225.75.125 → Symbol «>_» (Konsole), als root diesen EINEN Befehl einfügen (das «echo;» fängt ab, dass die Konsole die ersten Zeichen verschluckt):
```
echo; curl -fsSL https://raw.githubusercontent.com/allengchour-glitch/aban-news-landing/claude/luxestyle-status-tztnn1/server/server-wiederbeleben.sh | bash
```
Probelauf ohne Änderung: `… | DRY=1 bash` · Das Skript ist geprüft (`bash -n`, die GitHub-Fassung ist byte-gleich mit dem Repo, 20.10.).
**Was du am Ende liest:** «✅ Timer des Agenten und des Wächters laufen» → in ~10 Min erscheint im Repo ein Commit «Bot-Puls» und die Zeile «BOT STILL» verschwindet von selbst. Steht in Schritt 1b «**ZUGANG ABGELEHNT**» → Token erneuern (github.com/settings/tokens, Recht «repo») und `echo; TOKEN=ghp_… bash <(curl -fsSL …/server-wiederbeleben.sh)` (der Wert wird nie ausgegeben; **nie ins Repo/Chat schreiben**). Steht dort «**GitHub nicht erreichbar**» → es ist das Hetzner-Netz: das Skript startet systemd-networkd/-resolved neu; hilft das nicht, `REBOOT=1` an den Befehl hängen (Server startet nach 15 s neu) — und danach den Befehl noch einmal. Bleibt es auch nach dem Neustart bei «nicht erreichbar», ist es Hetzners Wartung (siehe oben): dann abwarten bzw. Ticket bei Hetzner; ich kann daran von hier nichts ändern.
**Wichtig:** Die Cloud-Seite läuft ohne den Bot weiter (Shop, Bestellungen, Posts, Wächter). Verloren ist nur: Browser-Aufträge (Pinterest-Politur, Storefront-Wahrheit, Konsolen-Anmeldungen). Nichts Dringendes hängt dran — aber die 3 Pinterest-Quittungen stehen seit 16.10. auf «laufend».

## 🆕 20.10. 16:00 UTC — Fortura-Storno #1027 + «Sichtbarkeit auf Maximum»: was nur DU kannst (5 Klicks, alle klein)
1. **Mail an Fortura senden (Entwurf liegt in Gmail, Antwort an Frau Gertsch, Betreff «Re: Bestellung LX1027»).** Die Frage: aus welchem Bestand werden Bestellungen über Kundennr. 544341 beliefert —
   nur «Lagerbestand Fortura» oder auch Bazar? Bis zur Antwort rechnet der Shop NUR mit «Lagerbestand Fortura» (minus 1 Puffer). **Wichtig:** Die Lagerstand-Hygiene draftet Fortura-Produkte bei Bestand 0 NICHT,
   solange `dropship/_fortura_hygiene_pause.txt` «BIS: 2026-10-27» trägt (683 Produkte, 11 Tage vor Halloween). Antwortet Fortura «Bazar wird nicht geliefert» → Datei löschen (die Hygiene darf dann draften) — ✅ ERLEDIGT 09.12.2026: Papini antwortete am 07.12. «ausschliesslich aus dem Bestand Fortura», Datei gelöscht;
   «Bazar wird geliefert» → in `fortura_bestand_sync.mjs` die Spalte auf Total zurückstellen (Rückfrage an mich genügt). **Der Entwurf sagt «Kundin erstattet» — die Erstattung (CHF 46.90, Mastercard) steht in Shopify noch auf «pending».**
2. **Social-Vorlauf endet So 25.10. 21:00 UTC** (`automation/data/vorlauf_regeln.json`, dein Auftrag «bis Sonntag 22:00»). Container-Ausfälle (15.–18.10.: 88 h ohne einen Post) schützt nur der Metricool-Vorlauf. **Entscheid:** rollierend weiterlaufen
   lassen (7 Tage voraus, gleiche Kadenz, ~520 von 700 Metricool-Einträgen/Monat)? Ja = ich stelle `fenster_ende_utc` auf «rollierend» um.
3. **Indexierung beantragen (Search Console, ~10/Tag):** nur das beschleunigt Google nachweislich (11/11 Anträge vom 19.10. binnen Minuten indexiert). Reihenfolge und Direktlinks: die tägliche Index-Routine; heute zusätzlich die neuen
   Such-Kollektionen — **seit 20.10. live**: luxestyle.ch/collections/ + `luftbefeuchter` (zuerst: Nov–Jan 18'100–22'200 Suchen/Mt), `lockenstaebe`, `glaetteisen`, `strickjacken-cardigans`, `strickkleider`, `handschuhe`, `uhrenarmbaender`, `aufbewahrungsboxen`, `handtuchhalter`.
4. **✅ erledigt 28.12.2026 (alle aus dem Verkauf, siehe `verkaufsverbot-2812/tierschutz.tsv`)** ~~Halsband-P-Ketten (Rechtsurteil, 4 Produkte aktiv):~~ «Hundehalsband P-Kette», «Semi-kontrolliertes P-Kettenhalsband aus Rindsleder», «Reflektierendes P-Kettenhalsband», «P-Kette für Hunde aus Edelstahl» —
   Zugkette/Würger? TSchV Art. 76 verbietet Stachel- und Würgehalsbänder. Das **Stachelhalsband** («Stimulationskette», Bild: Metallzacken) habe ich 20.10. gedraftet; die P-Ketten lasse ich bis zu deinem Urteil aktiv (Retrieverleine ≠ Würger?).
5. **CH-Lager-Profil Stufe 2 → 3** (747 Produkte, 499 Spielzeug; Vorbedingung erfüllt: 0 Meldungen «shipping»/«Inaccurate» für CH, nur `[LI]`): der Probelauf wurde vom Berechtigungsprüfer abgelehnt — Wirkung gering, Freigabe oder du setzt «stufe» 3 in `dropship/_ch_lager_profil_stufe.json`.

## 🆕 20.10. 07:00 UTC — Bewertungen: A ist entschieden — aber eine ZWEITE Sitzung hat trotz Stopp importiert (zuletzt 18.10.; kann jederzeit wieder, 1 Min.)
**Entschieden 20.10. (Betreiber «A und sonst weiter»):** Der Import-Stopp (`dropship/_bewertungen_stopp.txt`) bleibt, das Plan-Ziel «≥ 10 von 29 Top-Seiten bis 22.10.» entfällt.
Bewertungen kommen künftig nur von echten Käufern des Shops. Hinzu kommt: für die meisten der meistbesuchten Seiten gibt es bei CJ ohnehin keine Kommentare
(Messung 01.10., `dropship/BEWERTUNGEN-2026-10-01.md`) — auch eine Freigabe (B) hätte das Ziel nicht erreicht.

**Gemessen beim Gegenlesen (Judge.me-API, nur lesend, 20.10.): Der Stopp wurde umgangen.** Seit 18.10. 18:55 UTC ist nichts Neues dazugekommen (Gesamtzahl 16'891 unverändert, Zufluss 0 gemessen 07:12) — die Wache zeigt es sofort, falls es wieder losgeht (`SCHREIBT WEITER`).
- **1'191 Bewertungen** entstanden NACH dem Stopp (16.10. 19:10 bis 18.10. 18:55 UTC), **901 sichtbar**, 290 ausgeblendet (die Doppel-Wache). 223 Produkte, 351 mit Kundenfoto.
- **Ursache:** Die Sitzung auf dem Branch `claude/project-thread-shf90k` (Commits «Bewertungen: Tagesabschluss — 775 echte Reviews auf 152 Produkten», PRs #2674–#2680, 17.–18.10.)
  läuft auf `main`. Dort kennt der Importer die Stopp-Datei nicht und schreibt noch die alte Absenderform `cj-import+<Zufall>@luxestyle.ch`.
- **Zwei Probleme, beide vom Betreiber schon einmal entschieden:** (1) **Nur 4–5 Sterne** — 1'069 × 5★, 122 × 4★, kein einziger darunter. Das ist die Rosinenauswahl, die seit 23.08.
  als irreführend gilt (UWG Art. 3; seit dann holt der Import ALLE Sterne). (2) **1'190 erfundene Absenderadressen** — dieselbe Klasse, die am 04.09. 1'482 Karteileichen
  in Klaviyo erzeugte (Judge.me spiegelt Rezensenten dorthin; Mails an `@luxestyle.ch` prallen am eigenen Server ab, Absenderruf).
- Die Wache sah es nicht (`JUDGEME: 0 verdaechtig`), weil die Plus-Adresse ein erlaubtes Importer-Muster war. **Neu seit heute:** Zeile `NACH-STOPP: n veroeffentlicht …` in der
  Judge.me-Wache und in der Ampel (⭐), Selbsttest mit Mutationsprobe (`python3 automation/judgeme_fake_wache.py --selbsttest`).

**ENTSCHIEDEN 20.10. ~07:50 UTC (Betreiber «1 ja 2 ja und weiter») — beides erledigt bzw. vorbereitet:**
1. ✅ **Die andere Sitzung stoppen — «ja».** GEMESSEN: sie läuft nicht (`ListAgents`: keine weitere Sitzung; seit 18.10. 18:55 UTC kein neuer Import, Gesamtzahl 16'891 stabil), ihre Sitzungs-ID ist im Konto nicht abrufbar. Es gibt also nichts zu unterbrechen; die Wache meldet `SCHREIBT WEITER`,
   sobald sie wieder schreibt. **Wenn du den Branch `claude/project-thread-shf90k` wieder öffnest, gib ihr diesen Text:** «Der Bewertungs-Import ist vom Betreiber gestoppt (20.10., Entscheid A). Nicht mehr `cj_reviews_import.mjs` laufen lassen, keine Judge.me-Schreibzugriffe.
   Grund: nur 4–5★ (Rosinenauswahl, seit 23.08. verboten) und erfundene Absender `cj-import+…@luxestyle.ch`. `dropship/_bewertungen_stopp.txt` und die Prüfung gehören auch auf `main`.» (Auf `main` schreibe ich nicht.)
2. ✅ **Die 901 sichtbaren Nach-Stopp-Bewertungen ausgeblendet — «ja».** `automation/judgeme_nach_stopp_ausblenden.py`: Liste frisch gelesen (1'191 IDs), Trockenlauf (901 passend, 0 übersprungen), dann scharf: **901 ausgeblendet, 0 Fehler, 0 übersprungen**, je ID mit Rücklesen (`curated=spam`, `published=false`);
   Ledger `dropship/_judgeme_nach_stopp_ausgeblendet.tsv`. **Umkehrbar:** `python3 automation/judgeme_nach_stopp_ausblenden.py --zurueck`. Endgültig löschen geht nur in deinem Judge.me-Admin (Papierkorb) — optional, nicht nötig.
   Die älteren Importbewertungen (bis 12.10., 351 Produkte) bleiben sichtbar. Judge.me aktualisiert die Zahlen im Shop zeitverzögert.

## 🆕 14.10. 13:30 UTC — Umgebungsvariable SHOPIFY_CLIENT_SECRET korrigieren (1 Min., Einfügefehler)
**Gemessen:** In den Claude-Umgebungseinstellungen hat `SHOPIFY_CLIENT_SECRET` **60 Zeichen**, gültig sind **38** (Format `shpss_` + 32).
Die ersten 38 Zeichen stimmen, dahinter hängen 22 Zeichen zu viel. Shopify lehnt den Wert ab (HTTP 400), der Wert in
`/tmp/secrets_env.sh` funktioniert (HTTP 200). Betroffen waren der Aufseher und alles, was er startet (`alt_text_backfill`: 6'470 Fehler).
**Überbrückt:** `engine_keepalive.sh` prüft das seit 13:30 und verwendet den gültigen Wert; der Aufseher wurde damit neu gestartet.
**Klick:** claude.ai/code → Umgebung bearbeiten → Variable `SHOPIFY_CLIENT_SECRET` → die 22 Zeichen am Ende löschen (nur `shpss_…` mit
32 Zeichen danach) → speichern. Danach verschwindet die Zeile «⚠️ SHOPIFY-SECRET» aus der Keepalive-Meldung (nach dem nächsten Container-Neustart).

## 🆕 14.10. 10:39 UTC — Google: Halloween-Seite «Indexierung beantragen» (2 Min., am Handy möglich, eilt: Halloween in 17 Tagen)
**Gemessen (Search Console, URL-Prüfung):** `/collections/halloween` ist «Discovered – currently not indexed». Google hat die Seite
**noch nie abgerufen**, sie bekommt also keinen einzigen Besucher aus der Google-Suche. Seiten mit Link auf der Startseite wurden
dagegen gestern abgerufen: `kostueme-ch-lager` und `weihnachten-2026` am 13.10. um 20:04.
Seit heute verlinken das Band oben auf jeder Seite und die Startseiten-Reihe auf Halloween. Ein Antrag beschleunigt das um Tage.

**Klickweg:** search.google.com/search-console → Property `luxestyle.ch` → oben in die Suchleiste die Adresse einfügen → «Indexierung beantragen».
Der Reihe nach, je ~1 Min. (Google erlaubt ~10 am Tag):
1. `https://luxestyle.ch/collections/halloween`
2. `https://luxestyle.ch/collections/weihnachtspyjama-familie` (Google kennt die Adresse noch gar nicht)
3. `https://luxestyle.ch/collections/geschenke-fuer-sie`
4. `https://luxestyle.ch/products/abendkleid-sirene-high-slit-meerjungfrau-mit-schleppe` (letzter Abruf 18.08., vor dem neuen Text)

Ich messe am Do 15.10. mit dem Index-Messgerät nach (`tools/index_probe.py`, die vier stehen jetzt in der Liste).
**14.10. ~17:45 UTC (Betreiber):** «Kontingent überschritten» — Rest morgen. Erinnerung gesetzt für **15.10. 07:30 UTC** (`trig_01VESkjqwkZMfFjEpa8uAtii`): die Sitzung misst dann, welche Seiten noch nicht indexiert sind, und schickt nur diese als Links.

## 🆕 13.10. 17:00 UTC — vier kurze Entscheide (Verbesserungsrunde, alles Übrige macht die Sitzung) — Stand 18:15: 1 ✅ · 3 ✅ · 4 ✅ · **nur 2 offen**

1. ✅ **ERLEDIGT 13.10. (Betreiber-Klick «P1D ja»; API gemessen 18:10 UTC: `processingTime` = P1D; Transit nachgezogen in Commit 5e315c409).** ~~**Bearbeitungszeit 3 → 1 Werktag?**~~ (Admin → Einstellungen → Versand und Zustellung → Voraussichtliche Zustellung, ~1 Min.; per API nicht schreibbar.)
   - **Die CJ-Kasse bleibt gleich:** Die Lieferzeit-Wache zieht die Bearbeitungszeit vom Transit ab.
   - **Ware ab Schweizer Lager käme früher an:** In der Kasse etwa 2–4 statt 5–6 Werktage.
   - **Danach** setze ich AGB, FAQ und alle Texte auf eine einheitliche Zahl.
   - Antwort: «P1D ja» oder «bleibt 3».
2. **Google Merchant Center, zwei Blicke (~2 Min.):** Zuerst `kinder-sandalen-mit-bar-print-weiche-sohle-kle-628100` («Image under review») öffnen, danach `taktische-arbeitshosen-fur-herren-600400` («Inappropriate image»). Bei beiden den Status unter **Gratis-Einträge** ablesen (aktiv / ausstehend / abgelehnt) und mir den Wortlaut schicken.
   - Daran entscheide ich, ob die rund 670 Meldungen «in Prüfung» Ware aus der Google-Suche nehmen oder nicht.
3. ✅ **BEANTWORTET 13.10.: Feuerzeuge = Rauchzubehör** (Betreiber «3 ja und auch sonst normale feuerzeug»; Regel `google_sperrliste.ist_feuerzeug`, Durchsetzer `google_sperrtags_durchsetzen.py` täglich im Aufseher, Commit 428400779; gemessen 18:10 UTC: Tag `smoke-zubehoer`, nicht im Google-Kanal, Laden ACTIVE). ~~**Sturmfeuerzeug** (`handlicher-sturmfeuerzeug-brenner-618300`): Ist das für dich Raucherzubehör?~~
   - ~~Bis zu deiner Antwort … Bei «nein» gebe ich es wieder frei.~~ Überholt: Ein Freigeben von Hand hielte nicht — der tägliche Durchsetzer taggt jedes Feuerzeug über `ist_feuerzeug()` wieder. Ändern nur über die Regel.
4. ✅ **ENTSCHIEDEN 13.10. (Betreiber «4 entscheide du sauber») → Variante A umgesetzt:** «Arbeitsschuh» + PSA-Hinweis, `automation/psa_schuhe_wache.py` (Aufseher täglich), Bericht `dropship/PSA-SCHUHE-2026-10-13.md`. ~~**Sicherheitsschuhe ohne Normangabe:** Keiner der 105 Schuhe nennt EN ISO 20345.~~
   - (A) ✅ gewählt: «Arbeitsschuh/-stiefel» statt «Sicherheitsschuh», Hinweis «keine geprüfte PSA nach EN ISO 20345», Stahlkappe bleibt als Ausstattung.
   - (B) verworfen (dauert, und ohne geprüfte Unterlagen bliebe die Bezeichnung falsch).

Nach Stufe 3 (ab 17.10.) folgt noch eine Wortlaut-Freigabe: «Versand gratis für diesen Artikel» auf Produktseiten ab Schweizer Lager. In der Kasse ist das schon heute so.

## ✅ 13.10. 05:00 UTC — Hetzner: zwei alte Cron-Zeilen abschalten — ERLEDIGT 07:45 UTC von der Sitzung (Betreiber «mach du hetzner»; Wartungsaktion `alt_cron_aus`, Quittung `auftraege/erledigt/alt-cron-aus-2026-10-13.json`: aktiv 0, abgeschaltet 2, Sicherung auf dem Server). Nichts mehr zu tun.
Der Server startet jeden Morgen um 04:00 UTC alten Code aus `/opt/luxe/repo` (toter Zweig vom 06.09.). Dieser Code
schreibt in rund 750 Produkte «Lieferzeit … 🇺🇸 USA: 12–22 Tage» und fasst insgesamt rund 1'400 Produkte an.
```bash
crontab -l > /root/crontab-sicherung-2026-10-13.txt
crontab -l | sed '/^[^#].*\/opt\/luxe\/repo/ s/^/#aus-13.10. /' | crontab -
crontab -l | grep -c '^[^#].*/opt/luxe/repo'      # muss 0 ausgeben
```
Rückweg: `crontab /root/crontab-sicherung-2026-10-13.txt`. Belege und Hintergrund: `dropship/ZOMBIE-CRON-2026-10-13.md`.
Die Ampel-Zeile «📦 LIEFERBLOCK ALT» verschwindet, sobald der Cron aus ist und die Reparatur durch ist.




## ✅ 10.10. 16:30 UTC — Kasse verspricht zu frühes Lieferdatum: Bearbeitungszeit 1 → 3 Werktage — ERLEDIGT 17:24 (Betreiber: «Manuell» + 3 Werktage; API P3D; Kasse jetzt 29. Okt – 12. Nov)
**Gemessen (Kaufweg-Test am Handy, `tools/kaufweg_handy.mjs`):** Die Produktseite sagt «Lieferung voraussichtlich 26. Okt. – 9. Nov.», die Kasse beim Tarif
Standard CHF 7.00 dagegen «Voraussichtliche Zustellung **Di., 20. Okt**». Grund: `deliveryPromiseSettings.processingTime` = **P1D** (1 Werktag). CJ versendet gemessen nach **Median 2, bis 5 Werktagen**
(9 CJ-Bestellungen, `automation/kassen_lieferdatum_wache.py`; meine erste Angabe «4–7» waren Kalendertage). Die API kann den Wert NICHT schreiben (auch `unstable` nicht).
**Klickweg (am Handy des Betreibers geprüft 10.10. 17:30):** Einstellungen → **Versand und Zustellung** → Abschnitt «Voraussichtliche Lieferdaten» → **«Voraussichtliche Zustellung»** (›) → **«Manuell»** statt «Automatisiert» → Fulfillment-Zeit **3 Werktage** → Speichern. «Shop Promise» bleibt aus.
⚠️ Ursache war der Modus: **«Automatisiert» schätzt aus dem Fulfillment-Verlauf und ERSETZT die Transportzeit** (die 10–20 T am Tarif zählten nicht). Den Modus zeigt die API nicht (`DeliveryPromiseSetting` hat nur `deliveryDatesEnabled` + `processingTime`) — erst `processingTime` = P3D belegt die Umstellung.
Danach zeigt die Kasse eine Spanne ~28. Okt – 11. Nov (Produktseite 26. Okt – 9. Nov). Die Ampel meldet «KASSEN-DATUM», bis es stimmt. Ich messe mit `tools/kaufweg_handy.mjs` nach.

## 🆕 06.10. 16:00 UTC — Mail-Durchsicht (Stand 17:40: alle 3 ✅ — 1: Betreiber lud die Muster hoch → Stufe 2 live, `FORTURA-BESTELLAUTOMAT-STUFE2-2026-10-06.md`)
1. **Fortura hat die Bestell-Muster geschickt** (Papini, 06.10. 14:56: `Opacc_Orders_Muster.xml`, `Opacc_Orders_Template.xml`,
   `Opacc_Delvry_Template.xml`, `Art_DataFeed (Beispiel).CSV`). Der Gmail-Zugang hier kann **keine Anhänge herunterladen**.
   → In Gmail die Mail öffnen → bei den 3 XML-Dateien «In Drive speichern» (Ordner egal). Dann baut die nächste Runde Stufe 2 des
   Bestellautomaten (XML nach /home/ORDERS statt Ampel «im Portal bestellen»). Keine Antwort an Fortura nötig.
   ⚠️ 06.10. 17:10 geprüft: Muster liegen NICHT auf webtransfer.fortura.ch (/home/ORDERS und /home/DESADV leer) und NICHT in Drive;
   Gmail-Konnektor gibt keine Anhang-Bytes → nur der Drive-Klick (oder Papini legt sie in ORDERS) bringt sie hierher.
2. ✅ ERLEDIGT 07.10. (Mail-Check 20:55 UTC): #1021 versendet 07.10. 01:35 UTC, Tracking EQKPT8612951662YQ — die CJ-Mail vom 05.10. 17:18 kam VOR deiner Bestätigung (18:20). ~~**CJ-Ticket wartet auf deine Antwort** (CJ-Mail 05.10. 17:18 UTC «Awaiting your reply») — vermutlich #1021-Ersatzuhr
   T202610040937181221. → cjdropshipping.com/newmycj/ticket öffnen und bestätigen, damit #1021 rausgeht (6 Tage «Processing»).~~
3. **Ricardo**: Feed-Anbindung abgelehnt (Warteliste, «auch in naher Zukunft nicht»); Ricardo empfiehlt manuell einstellen
   (App «Ricardo AI», Foto → Titel/Text). Entscheid bei dir: ein paar Fortura-Artikel von Hand testen oder Ricardo ruhen lassen.
Erledigt ohne dich: Microsoft Advertising — **Sperre des Stores «LuxeStyle CH» aufgehoben** (Einspruch angenommen, 06.10. 12:54);
Metricool-Fehler 10:31 (IG-Bild nicht abrufbar) wurde automatisch neu geplant und veröffentlicht; Search Console meldet nur
nicht-kritische Hinweise (Produktdaten ohne Versand-/Rückgabeangaben, ohne Bewertungen) → nächste Google-Runde.

## 05.10. 21:30 — ✅ Google Search Console (Tag live), ✅ Bing Webmaster verifiziert (msvalidate 9023C06C…), ✅ Ahrefs Webmaster Tools bestätigt
✅ Sitemap in Bing (Success, 1.0M URLs) + Google (05.10. eingereicht; Abruf geprüft: 200, 55 Teil-Sitemaps, robots.txt verweist). Nächste Gratis-Klicks: Microsoft Merchant Center «erneut prüfen» (Ablehnung 01.10. behoben) · Clarity-Aufnahmen der Warenkorb-Sitzungen ansehen · Ahrefs Site Audit + GSC Insights · Coupler.io ↔ Search Console.

## 05.10. 21:00 — Semrush ✅ gekündigt (Bestätigungsmail 20:50). Nächster Schritt (gratis): Google Search Console einrichten
- https://search.google.com/search-console → Property `https://luxestyle.ch` → bestätigen (Shopify: Meta-Tag oder DNS).
- Danach in Coupler.io die Search Console als Quelle verbinden → Claude liest echte Klicks/Positionen täglich.
- Optional: https://www.bing.com/webmasters (Import aus der Search Console mit einem Klick).

## 05.10. 16:40 — #1021: Iris NICHT nötig — CJ-Ersatzware (Ticket T202610040937181221)
- Ursache gefunden (Screenshot Betreiber): Variante **CJZBNSSY02651 «Stainless steel blue» (Nibosi) bei CJ ausverkauft**;
  CJ bietet ein «similar style» an (Bild: blaues Zifferblatt, Marke TIBERAO statt Nibosi). Betreiber hat am 04.10. 14:21 und
  05.10. 18:20 (CJ-Zeit) zugestimmt; Status «Awaiting CJ Reply». Tracking EQKPT8612951662YQ: 0 Scans, «Processing» (16:15 UTC).
- Shop: «Nibosi Quarzuhr mit Edelstahlband» → **DRAFT** + Tags `ausverkauft-lieferant`, `cj-ersatz-1021` (16:35 UTC).
- ✅ ENTSCHIEDEN 05.10. ~22:00 (Betreiber «es ist ok kein mail senden»): KEINE Kunden-Info-Mail zu #1021. Entwurf unten nur noch Archiv.
- ⚠️ Nur Betreiber: Die Kundin/der Kunde bekommt eine ANDERE Marke als bestellt. Vorschlag — kurz informieren, bevor das
  Paket ankommt (Entwurf, NICHT gesendet):
  > Grüezi, kurzes Update zu Ihrer Bestellung #1021: Die bestellte Uhr in Blau ist beim Hersteller ausverkauft. Wir senden
  > Ihnen ein sehr ähnliches Modell (blaues Zifferblatt, Milanaise-Edelstahlband) ohne Aufpreis. Falls Sie lieber die volle
  > Rückerstattung möchten, antworten Sie einfach auf diese Mail. Danke für Ihre Geduld! — LuxeStyle

## 🆕 05.10. 08:25 UTC — #1021 ab heute 23:37 UTC bei Iris melden, falls dann noch nicht versendet (~2 Min, CJ-Chat)
> GEMESSEN 08:20 UTC (CJ `getTrackInfo`): **LX1021** (bezahlt 30.09. 23:37 UTC, CHF 45.90) Tracking EQKPT8612951662YQ = «Processing», 0 Scans;
> **LX1022** (CHF 80.82) EQKPT8612975206YQ = «Processing», 0 Scans. Normal sind 1–5 Tage bis zur Übergabe; die 120-h-Schwelle für
> #1021 fällt heute **23:37 UTC**. Die Bestell-Ampel und `versand_stillstand.py` melden es, sobald sie überschritten ist.
> Nur wenn #1021 dann immer noch «Processing» ist: CJ-App/Web → Chat (`https://chat.cjdropshipping.com/#/chat/openChat`) → Iris Huang:

```
Hi Iris, order LX1021 (tracking EQKPT8612951662YQ) was paid on 30 Sep and is still "Processing" with no carrier scan after 5 days.
Could you please check with the warehouse and let me know the expected ship date? If an item is out of stock, please tell me
which one so I can inform my customer. Thank you!
```
> Kundenmail mache ich NICHT von hier — wenn du willst, schreibe ich dir einen Entwurf, sobald Iris antwortet.


## 🆕 05.10. 06:35 UTC — Entscheid: terminierte Rabattcodes über deiner 15-%-Reserve (Black Friday / Weihnachten / Silvester) (~1 Min)
> ⚠️ KORREKTUR meiner Meldung von 03:45: Ich hatte «kein Rabattcode XMAS25 im Shop» gemeldet — das war eine FEHLMESSUNG
> (die Abfrage `code:XMAS25` filtert nicht, sie gab alle 109 Codes zurück). GEMESSEN 05.10. 06:10 UTC mit `codeDiscountNodes(query:"XMAS25")`:
> **XMAS25 existiert** — 25 %, Status TERMINIERT (SCHEDULED) für 01.12.–31.12.2026, ohne Nutzungslimit, angelegt am 21.05.2026.
> Die Seite weihnachtsgeschenke-last-minute («XMAS25 — 25 % Rabatt im Dezember») stimmt also mit dem Shop überein.
>
> Dazu gemessen (`status:scheduled` → 12 Codes, 11 davon über 15 %): deine Deaktivierung vom 02.10. traf nur die AKTIVEN Codes
> (51 aktiv, höchster Satz 15 %). Diese elf schalten sich von selbst ein:
> GIFT2026 20 % (01.11.–31.12.) · BLACKFRIDAY2026 40 % (25.–30.11.) · BLACKFRIDAY30 30 % (27.11.–01.12.) · BLACKFRIDAY40 40 % (27.–30.11.) ·
> BLACK30 30 % (27.–30.11.) · CYBER25 25 % (30.11.–02.12.) · CYBER30 30 % (01.–02.12.) · XMAS25 25 % (01.–31.12.) · XMAS30 30 % (01.–26.12.) ·
> XMAS20 20 % (01.–24.12.) · SILVESTER25 25 % (26.12.–02.01.). Nur NEWYEAR15 (15 %) liegt in der Reserve.
> Die Preise stehen seit 02.10. auf dem 15-%-Boden: bei 25–40 % Rabatt verkauft ein Teil der Ware unter Einstand.
> Ich habe NICHTS geändert — das ist dein Preis-Entscheid. Die Ampel zeigt bis dahin täglich «RABATT-TERMINE ℹ️: 11 …».

Drei Wege, ein Wort genügt:
- **«termine 15»** → ich setze alle elf auf 15 % (Namen/Codes/Zeiträume bleiben, Ledger mit Altwerten zum Zurückdrehen);
  die Seite weihnachtsgeschenke-last-minute bekommt «XMAS25 — 15 % Rabatt im Dezember» … oder sauberer: Code XMAS15 neu, XMAS25 deaktiviert.
- **«termine raus»** → ich deaktiviere die elf (wie am 02.10., Liste zum Wiedereinschalten) und streiche die XMAS25-Zeile auf der Seite;
  bleibt «Gratis Versand ab CHF 50» und der automatische Bündelrabatt 10 %.
- **«termine behalten»** → alles bleibt; ich lasse dann `preis_verlustschutz` mit RABATT=0.40 trocken laufen und melde dir, wie viele
  Produkte bei Black Friday 40 % unter Einstand gingen (Zahl, keine Änderung), damit du die Codes ggf. auf Kollektionen einschränkst.

## 🆕 02.10. 22:00 UTC — PC: alte Tagesaufgabe «LuxeMarketing» entschärfen (~2 Min, am PC)
> GEMESSEN: Die Windows-Aufgabe «LuxeMarketing» (täglich 10:00) startet `enrich_apparel_descriptions.mjs` von dem alten
> Branch `claude/luxestyle-product-CizQ6`. Sie hängte täglich bei 150 Kleidern einen ZWEITEN Block «Produktdetails» an,
> unter anderem auf den TikTok-Landeseiten. Ich habe es serverseitig abgefangen (Markierung). Sauber ist es erst, wenn der
> Aufruf auf dem PC weg ist.

Am PC: `C:\Users\allen\aban-news-landing\automation\local\run-follower-daily.ps1` in Notepad öffnen und die Zeile
`$env:MAX = "400"; node "automation/enrich_apparel_descriptions.mjs"; $env:MAX = $null`
mit `#` am Anfang auskommentieren. Speichern. Fertig. (Oder die ganze Aufgabe: Aufgabenplanung → «LuxeMarketing» → Deaktivieren,
falls du die übrigen PC-Schritte nicht mehr brauchst.)

## 🆕 02.10. 20:20 UTC — Filter auf den Kollektionsseiten: Farbe · Grösse · Kategorie (~5 Min, keine Kosten) · 1:1 in Cowork einfügen
> GEMESSEN 02.10.: Der Filter «Farbe» liest heute nur die Option «Farbe & Grösse» (8 Produkte) → bei 3'160 Kleidern zeigt
> er «Gelb», «Gelb-0XL» … und sonst nichts. Einen Grössen- und einen Kategorie-Filter gibt es nicht. Filter lassen sich
> NUR in der App einstellen (keine API). Vorbereitet ist alles: 13'906 Produkte tragen jetzt das genormte Farbfeld
> (19 Grundfarben mit Farbpunkt), der Produkttyp ist entdoppelt (2'620 Produkte umgelegt).

```
Du arbeitest in meinem eingeloggten Browser (admin.shopify.com, Shop LuxeStyle). Nichts bezahlen. Screenshot je Schritt.

Shopify Admin → Apps → «Search & Discovery» → «Filter» (Filters).

1) Den bestehenden Filter «Farbe» öffnen (Quelle: Produktoption «Farbe & Grösse») → LÖSCHEN.
2) «Filter hinzufügen» → Quelle «Kategorie-Metafeld / Category metafields» → «Farbe» (Color, shopify.color-pattern)
   → Bezeichnung «Farbe» → Darstellung «Farbfelder/Swatches», falls angeboten → Speichern.
3) «Filter hinzufügen» → Quelle «Produktoption» → «Grösse» → Bezeichnung «Grösse» → Speichern.
   (Falls angeboten: Optionen «Ringgrösse» in diese Gruppe aufnehmen.)
4) «Filter hinzufügen» → Quelle «Kategorie / Product category» → Bezeichnung «Kategorie» → Speichern.
5) Reihenfolge per Ziehen: Kategorie · Preis · Farbe · Grösse · Produkttyp · Verfügbarkeit.
   Den Filter «Anbieter» (Vendor) entfernen — er zeigt nur «LuxeStyle» und ist im Theme ohnehin ausgeblendet.
6) Screenshot der fertigen Filterliste. Danach eine Kollektion öffnen: luxestyle.ch/collections/sub-kleider → Screenshot
   der Filterleiste (Farbe muss Schwarz/Weiss/Blau … zeigen).
```
**Quittung:** Screenshot der Filterliste → ich messe die Facetten auf 5 Kollektionen nach (Werte + Treffer).
Hinweis: Kollektionen mit über 5'000 Produkten zeigen bei Shopify grundsätzlich keine Filter (Plattform-Grenze) —
dort helfen die Tag-Chips oben.

## 🆕 01.10. 20:10 UTC — Gratis-Reichweite: KI-Shopping + Bing · 1:1 in Cowork einfügen
> GEMESSEN 14 T (nur Menschen): ChatGPT 11 Sitzungen (und #1021 kam über ChatGPT!), Bing 4, Google 36. Beides kostet nichts.

```
Du arbeitest in meinem eingeloggten Browser. Nichts bezahlen, keine Abos, keine Anzeigen-Kampagne. Screenshot je Schritt.

1) SHOPIFY → admin.shopify.com/agentic  (Agentic Storefronts / «KI-Kanäle»)
   Screenshot der Seite. Für JEDEN Kanal (ChatGPT, Perplexity, Microsoft Copilot, Google AI Mode) notieren:
   verfügbar für die Schweiz? an/aus? Alles, was kostenlos und für die Schweiz verfügbar ist: EINSCHALTEN.
   Fragt ein Kanal nach Bezahlung oder einem Abo: NICHT einschalten, nur melden.
   Gibt es die Seite nicht: Einstellungen → Apps und Vertriebskanäle → nach «Agentic»/«ChatGPT» suchen, Screenshot.

2) MICROSOFT MERCHANT CENTER (ads.microsoft.com → Tools → Merchant Center) — gratis Bing-Shopping
   Neuen Shop anlegen «LuxeStyle CH», Land Schweiz, Website luxestyle.ch (Verifizierung über Shopify oder
   Meta-Tag — den Tag mir schicken, ich setze ihn im Theme). Danach «Import aus Google Merchant Center»
   (Konto 5797470070) wählen und «Free listings / kostenlose Einträge» aktivieren. KEINE Kampagne, KEIN Budget.
   Fragt Microsoft nach Zahlungsmittel für Anzeigen: abbrechen und melden.
```
**Quittungen:** (1) Screenshot → ich messe danach die Sitzungen aus ChatGPT/Perplexity/Copilot (ShopifyQL referrer).
(2) Meta-Tag/Bestätigung → ich setze den Tag und prüfe den Import.

## 🆕 01.10. 19:15 UTC — Nachkontrolle Merchant + zwei alte Punkte · diesen Block 1:1 in Cowork einfügen
> Betreiber hat die Merchant-Versandeinstellungen umgestellt. Dieser Auftrag PRÜFT das (nichts neu erfinden) und klärt die
> Deutschland-Quelle nur LESEND. Dazu die zwei Punkte, die seit Wochen offen sind (BigBuy EUR 1'000, TikTok-Bio-Link).

```
Du arbeitest in meinem eingeloggten Browser. Vier Aufgaben, der Reihe nach. Nichts bezahlen, nichts löschen,
keine Kampagne starten, nie «Complete remaining actions» für Deutschland. Passwort/2FA gebe ich selbst ein.
Jede Aufgabe mit Screenshot quittieren.

1) GOOGLE MERCHANT CENTER (merchants.google.com, Konto 5797470070) — NUR PRÜFEN
   Einstellungen → Versand und Rückgaben. Für JEDE Versandrichtlinie notieren: Land, Versandkosten,
   Gratis-ab-Betrag, Bearbeitungs- + Lieferzeit. Soll überall: nur Schweiz · CHF 7.00 · gratis ab CHF 50.00 ·
   Lieferzeit gesamt 10–20 Werktage. Weicht eine Richtlinie ab (z. B. noch 45, 60 oder 65): NICHT ändern,
   nur Screenshot + Name der Richtlinie melden. Danach Übersicht → Store-Qualität Schweiz: Screenshot.

2) DEUTSCHLAND — NUR LESEN, NICHTS LÖSCHEN
   a) Merchant Center → Produkte → Datenquellen (Data sources): ALLE Quellen auflisten mit Name,
      Typ (z. B. «Content API», «Shopify», «Website», «Datei»), Feed-Label/Land und Produktzahl.
      Gesucht ist die Quelle, die Deutschland liefert (die 6 Produkte).
   b) Merchant Center → Produkte → Alle Produkte → Filter Land/Feed-Label = Deutschland:
      die 6 Produkte mit Titel + Produkt-ID notieren.
   c) Shopify Admin → Apps → «Google & YouTube» → Einstellungen: Screenshot der Abschnitte
      Märkte/Länder und Versand (welche Länder sind dort angehakt?).
   Ergebnis als Liste melden. Ich entscheide danach, ob und wo DE entfernt wird.

3) BIGBUY (bigbuy.eu, Kundennummer 966388) — AM COMPUTER
   https://www.bigbuy.eu/en/contact → Reiter «Administration» (Invoices, refunds, tax information) → Ticket.
   Betreff und Text: Datei dropship/BIGBUY-1000-EURO.md, Abschnitt «Nachtrag 16.09.», Block ab
   «Subject: Customer 966388 – wallet balance EUR 1,000.00 …» (Englisch, unverändert). IBAN steht im
   BigBuy-Konto, nicht neu eintippen. Absenden, die Ticket-Referenz melden.

4) TIKTOK (tiktok.com, Konto @luxestyle.ch) → Profil bearbeiten → Website. Steht dort schon ein Link: nur
   Screenshot. Sonst eintragen und speichern:
   https://luxestyle.ch/collections/gerade-auf-instagram?utm_source=tiktok&utm_medium=social&utm_campaign=bio
   Fehlt das Feld «Website»: Einstellungen → Konto → auf «Business-Konto» wechseln (gratis), dann erneut.
   Profil neu laden, Screenshot.
```
**Quittungen:** (1) Liste der Richtlinien + Store-Qualität → Abweichungen behebe ich mit dir. (2) Quelle mit DE → ich sage, wo
und wie entfernen (oder lassen). (3) Ticket-Referenz → `dropship/_bigbuy_ticket_ref.txt`, ⭐ verschwindet aus der Ampel.
(4) Ampel prüft `bioLink` im Profil.

## 🆕 01.10. — ALLE Google-Merchant-Aufgaben in einem Auftrag → `dropship/COWORK-MERCHANT-2026-10-01.md`
> Ersetzt Punkt 1 des Blocks vom 29.09. (DE entfernen + 6 Produkte) und erweitert ihn: Versand an den Shop angleichen,
> Lieferzeit eintragen, Rückgabe/Unternehmensangaben prüfen, Diagnosen zählen, Store-Qualität zurückmelden.
> **Entschieden 01.10.: gratis ab CHF 50** (bei Google 7.00 / ab 50; Shop bleibt bei der 45er-Regel, die nach dem 10-%-Rabatt genau 50 ergibt).

## 🆕 29.09. 15:45 UTC — DREI Browser-Klicks für Cowork (am PC, eingeloggter Browser) · diesen Block 1:1 in Cowork einfügen

> Warum nicht aus der Cloud: alle drei brauchen einen eingeloggten Browser (Google-, TikTok-, BigBuy-Konto). Die
> Cloud-Session hat keinen, und `ListAgents`/Bridge zeigen am 29.09. keine erreichbare PC-Session. Cowork auf dem PC
> arbeitet in deinem Browser → kann alle drei. Passwörter/2FA gibst DU ein, nie in den Chat.

```
Du arbeitest in meinem eingeloggten Browser. Drei Aufgaben, der Reihe nach. Nichts bezahlen, nichts löschen.

1) GOOGLE MERCHANT CENTER (merchants.google.com, Konto von luxestyle.ch)
   a) Der Shop liefert NUR in die Schweiz. Finde, wo Deutschland als Land/Markt aktiv ist
      (Banner «Complete remaining actions … Germany», oder Einstellungen → Märkte/Business info/Versand).
      Deutschland ENTFERNEN bzw. deaktivieren. Auf KEINEN Fall «Complete actions» ausführen (das schaltet DE frei).
   b) Übersicht → «6 products need to be updated» öffnen. Mache einen Screenshot der Liste
      (Produktname + Grund) und speichere ihn / zeig ihn mir.

2) TIKTOK (tiktok.com, Konto @luxestyle.ch) → Profil bearbeiten → Website:
   https://luxestyle.ch/collections/gerade-auf-instagram?utm_source=tiktok&utm_medium=social&utm_campaign=bio
   Speichern. Fehlt das Feld «Website»: Einstellungen → Konto → auf «Business-Konto» wechseln (gratis),
   dann erneut. Danach das Profil neu laden und prüfen, dass der Link sichtbar ist.

3) BIGBUY (bigbuy.eu, Kundennummer 966388) — AM COMPUTER, nicht am Handy:
   https://www.bigbuy.eu/en/contact → Reiter «Administration» (Invoices, refunds, tax information) → Ticket.
   Betreff und Text: aus der Datei dropship/BIGBUY-1000-EURO.md, Abschnitt «Nachtrag 16.09.», Block ab
   «Subject: Customer 966388 – wallet balance EUR 1,000.00 …» (auf Englisch, unverändert).
   Die IBAN steht im BigBuy-Konto; nicht neu eintippen. Absenden, die Ticket-Referenz notieren und
   in dropship/_bigbuy_ticket_ref.txt eintragen (oder mir schicken).
```

**Quittungen:** (1) Screenshot der 6 Produkte in den Chat → ich behebe sie im Shop. (2) TikTok-Link → die Ampel prüft
`bioLink` im Profil. (3) Ticket-Referenz → `dropship/_bigbuy_ticket_ref.txt`, dann verschwindet ⭐ BigBuy aus der Ampel.

> **Fünf Schritte, in dieser Reihenfolge.** Jeder hat einen direkten Link, eine Anleitung und
> eine Quittung — trägst du die Quittung ein, verschwindet der Punkt von selbst aus der
> stündlichen Ampel. Alles andere hat die Cloud-Session bereits gemessen oder erledigt.

## 🆕 24.09. 05:25 UTC — Rabattcodes aufräumen (Preisentscheid, ~5 Min) · empfohlen, nicht dringend
**Gemessen (Admin-API, alle Seiten):** 76 aktive Rabattcodes. Eingelöst wurde je nur **WELCOME10 (2×)**. **19 Codes mit 20–25 % haben
kein Enddatum und wurden nie benutzt** — sie kosten nichts, bis einer auf einer Gutscheinseite landet; dann gilt er auf jede Bestellung,
auch auf Ware mit knapper Marge (der Verlust-Wächter kennt nur den Listenpreis, keine Codes). Dazu **DE10** und **AT10** für Länder,
die der Shop nicht mehr beliefert.

Die 19: BUNDLE20 · BEAUTYDUO · TIKTOK20 · WELCOMEBACK20 · GIFT20 · BDAY20 · FREUNDE20 · GO20 · MOTHERSDAY20 · FRIENDS20 · BABY20 ·
INFLUENCER25 · WEDDING25 · FIRST20 · VIP20 · BESTSELLER20 · INFLUENCER20 · AMBASSADOR25 · SOMMER20

**Vorschlag:** Shopify → Rabatte → diese 19 + DE10 + AT10 deaktivieren (nicht löschen; Wiedereinschalten = 1 Klick). WELCOME10 und
die 10-%-Codes bleiben. Sag «rabatte aus», dann erledige ich es per API und lese jeden Code zurück — oder nenne die, die bleiben sollen.
Ich ändere Rabatte nicht ohne dein Wort, weil sie Preise sind.

## 🆕 23.09. 18:55 UTC — Instagram-Bio-Link auf «Gerade auf Instagram» (1 Min) · ⏰ Meta-Zugang bis 05.10.

**K — Bio-Link:** Jede Caption sagt «Link im Profil», der Link führte aber auf die Startseite — dort steht das gezeigte
Produkt nicht (4 Website-Klicks in 28 Tagen). Neu gibt es die Kollektion **«📸 Gerade auf Instagram»**, die sich nach
jedem Post selbst füllt (Tagger `automation/ig_gepostet_tags.py`, 30 Tage). Instagram → Profil bearbeiten → Links →
Website ersetzen durch:
`https://luxestyle.ch/collections/gerade-auf-instagram?utm_source=instagram&utm_medium=social&utm_campaign=bio`
(Live geprüft 23.09. 18:50 UTC: Seite zeigt Damenuhr, Futterspender, EMS-Massagegerät, Solar-Lautsprecher, Gua-Sha-Set,
Aroma-Diffuser.) Der Profil-Link ist per API nicht setzbar.

**~~L — Meta-Datenzugang erneuern~~ ✅ ENTFÄLLT (27.09., Betreiber «meta brauch nicht habe ja metricool»; der Autopilot schaltet bei Ablauf auf Metricool um).** Alt: `debug_token` sagt: der Zugang des Seiten-Tokens endet am
**05.10.2026 18:50 UTC**. Danach posten Instagram/Facebook nichts mehr (TikTok/YouTube/Pinterest über Metricool laufen
weiter). Graph-Explorer → App «1680844973132194» → Seiten-Token neu erzeugen → im Chat geben. Die Ampel zählt die Tage.

## ✅ ERLEDIGT 23.09. ~16:55 UTC (Betreiber) — Judge.me: doppeltes Produkt-Schema ohne Preis abgeschaltet · an der API bestätigt `disable_json_ld: true`; Merchant «Missing product price» in ~3–7 Tagen nachmessen
Merchant Center meldet «Missing product price» für 1'220 Produkte. In Shopify hat **jede** aktive Variante einen
Preis (426'000 geprüft). Die Produktseiten bewerteter Artikel tragen aber zwei Produkt-Datensätze für Google:
Shopifys (mit Preis und Sternen) und einen von **Judge.me ohne Preis**. Die Einstellung heisst bei Judge.me
`disable_json_ld` (steht auf «aus»); über die API lässt sie sich nur lesen, nicht ändern.
**Klickweg:** Shopify-Admin → Apps → Judge.me → Settings → (Search «rich snippet» / «JSON-LD» / «SEO») →
«Google rich snippets / JSON-LD» für Produktseiten **ausschalten**. Die Sterne bei Google bleiben, weil unser
Theme sie selbst in Shopifys Datensatz schreibt.
**Gegenprobe:** Merchant → «Missing product price» → «View products»: sind es bewertete Artikel? Ein Screenshot
der ersten Zeilen genügt. «Sexual interests» (292) und «Over capacity CSS» betreffen nur **bezahlte** Shopping-Ads
(die aus sind) — keine Aktion nötig.

## 🆕 23.09. 11:40 UTC — Social-Profile («jede sozail profile verschönern»)

**J — Hetzner-Agent neu starten, dann läuft die Profil-Politur von selbst (2 Min):** Der Auftrag
`auftraege/offen/social-profil-politur-2026-09-23.json` (Skript `automation/browser/social_profil_politur.mjs`)
setzt Instagram (Name «LuxeStyle · Schweizer Shop», Bio in Laden-Sprache, Profilbild), TikTok (Name, Bio, Profilbild)
und Pinterest (Name, Info, Website) — nur, wenn der Agent läuft (still seit 22.09. 21:03 UTC, Punkt B:
`systemctl restart luxe-agent.service`). Ergebnis + Screenshots kommen nach `auftraege/erledigt/` und `auftraege/ergebnis/`.
Alternative ohne Server: auf dem PC `node automation/local/profil-politur-browser.mjs` (Brave mit Port 9222, eingeloggt).
✅ Facebook ist schon fertig (per API, 23.09. 11:35 UTC): Info, Beschreibung, Website https://luxestyle.ch, Profilbild
(dunkle Wortmarke), neues Titelbild (`social/brand/cover-fb-2026-09.jpg`).
**Nur du kannst:** TikTok-Bio-Link (Business-Konto → «Website» eintragen: luxestyle.ch) und bei Instagram unter
«Links bearbeiten» die Website auf https://luxestyle.ch (steht auf http).

## 🆕 22.09. 23:20 UTC — zwei kurze Dinge für TikTok und den Server-Bot

**A · ✅ ERLEDIGT 23.09. 04:25 UTC — der Token kam mit dem Container-Neustart an; erster TikTok-Post geplant (Metricool 380476730, 06:37 CH).** ~~Metricool-Token im Chat (TikTok, 1 Minute).~~ Du hast `METRICOOL_USER_TOKEN` in die Umgebungs-Einstellungen
eingetragen — gemessen 22:00 und 22:58 UTC: er erreicht die laufende Session nicht (Env leer, keine lokale Datei).
Bitte den Token **einmal hier im Chat einfügen**; ich lege ihn nur unter `/tmp/metricool.env` (600) ab, prüfe die
TikTok-Verbindung und setze den ersten Post ab. Bis dahin postet nur Instagram + Facebook.

**I · Groq-Schlüssel in den Umgebungs-Einstellungen falsch eingetragen (1 Minute):** der Schlüssel steht als Variablen-NAME mit leerem Wert. Bitte den Eintrag löschen und neu anlegen als Name `GROQ_API_KEY`, Wert = der Schlüssel. Wirkt nach dem nächsten Container-Neustart.

**B · Hetzner-Agent still seit 22.09. 21:03 UTC (2 Minuten auf dem Server).** Sein Puls kam 19:09, 20:07, 21:03 —
danach nichts mehr (zwei Stundenläufe fehlen), kein Browser-Auftrag wird erledigt (Pinterest-Pins ab morgen betroffen).
Von hier nicht prüfbar (kein SSH). Als root:
`systemctl status luxe-agent.timer luxe-agent.service --no-pager` · `journalctl -u luxe-agent -n 50 --no-pager` ·
hängt ein Lauf: `systemctl restart luxe-agent.service`. Der Auftrag `server-inventar-2026-09-22b` liegt in
`auftraege/offen/` und berichtet beim nächsten Lauf von selbst.

**C · Bankangaben stehen LIVE auf `main` (22.09., gemessen per raw-Abruf HTTP 200).** `dropship/_status_cowork.md`
Z. 36 trägt seit 18.09. 20:46 UTC (Squash 178ddbf4e, PR #2521) Bankinstitut + Kontoinhaber; auf unserem Zweig
`claude/luxestyle-status-tztnn1` ist die Zeile seit 19:50 UTC entfernt. **Entfernen auf main = PR #1608 mergen ODER die Zeile
auf GitHub direkt in `main` löschen** (1 Klick, kein Force-Push). Messung danach:
`curl -s raw.githubusercontent.com/…/main/dropship/_status_cowork.md | grep -ciE 'account holder|iban|bank'` → 0.
**Historie bereinigen (Commit 07a5b8c59 auf unserem Zweig + Squash auf main) ist DEIN Entscheid:** ein Force-Push beträfe
zwei Zweige, auf die der Hetzner-Agent pusht bzw. die der Deploy-Poller alle 3 Min hart zurücksetzt. Ohne dein Ja bleibt es
beim Live-Entfernen.

**~~D~~ ✅ ENTFÄLLT 27.09. (Metricool übernimmt IG/FB) · Meta-Datenzugang endet 05.10.2026 18:50 UTC (22.09. gemessen: `data_access_expires_at`).** Der Seiten-Token selbst
läuft nicht ab, aber der Datenzugang schon — vorher in Meta Business (Graph-Explorer / App 1680844973132194) erneuern und mir
den neuen Token im Chat geben, sonst stehen IG- und FB-Poster ab dem 05.10. still. Erinnerung ist als Routine gesetzt.

**E · Shopify Admin → Einstellungen → E-Mail-Marketing → Absender-E-Mail verifizieren (22.09.).** Shopify-Mail vom 19.09.
13:43 UTC (lag im Gmail-Papierkorb): ohne verifizierten Absender **stoppt Shopify ALLE E-Mail-Automationen — auch die
Warenkorb-Abbrecher-Mail** (Mission-Punkt; 5 Abbrecher gemessen, 0 Marketing-Aktivitäten). Optional dort Domain-
Authentifizierung (DNS ohne Shopify-SPF/DKIM). In derselben Mail: **Meta-Katalog neu teilen mit Branche «Handel»**;
Microsoft-Advertising-Anfrage nur, wenn du den Kanal willst.

**F · Shopify Admin → Apps → Google & YouTube → Einstellungen → Produktfeed (22.09.):** bitte ablesen und mir melden:
welche **Länder synchronisiert** sind und ob der **Versand automatisch importiert** wird oder manuell im Merchant Center
steht. Hintergrund: Zielland = Shopify Markets (nur CH), Versand = diese Kanal-Einstellung; die «1'698 Missing shipping» sind
im Produkt-Feedback nicht mehr vorhanden (0 Meldungen mit «shipping» über 51'326 aktive Produkte).

**G · BigBuy-Ticket (Punkt 2 unten), Frage schärfen (22.09.):** «Bestellnr. **18138327** (bezahlte SEPA-Aufladung 07.07.,
deine Mail 17:56) — geschlossen/ausgezahlt? Ist **18138523** (gleicher Tag, unbezahlt) ein Doppel-Datensatz?» — **NICHT
stornieren.** Vorher den Thread **1a00a46178541bba** (BigBuy-Bestätigung 16.08.) aus dem Gmail-Papierkorb holen, bevor
Gmail ihn endgültig löscht. Stand: 5 Mails gesendet, 3 wortgleiche Auto-Antworten (08./15./17.09.), Purse-API seit 16.09. 401.

**H · Vier Betreiber-Entscheide aus der Gegenprüfung (22.09.):**
1. **Gratisversand-Regel 45 vs 50.** Beworben ist überall CHF 50, strittig nur die Technik: Shopify prüft NACH dem
   10-%-Bündelrabatt (seit 01.06.). **Variante A** = Regel ≥45 behalten (heutiger Stand seit 10:47 UTC; Zusage 50 hält auch
   mit Rabatt). **Variante B** = Regel ≥50 UND Bündelrabatt abschalten ODER Zusage auf CHF 55 anheben. Eine fremde Session
   hatte am 22.09. 09:35 UTC die 50 gesetzt («ich dachte 50» — nur dort belegt). Falls du die 50 bewusst willst: sagen.
2. **23 Rabattcodes mit 20–25 % OHNE Mindestbestellwert** (TIKTOK20, FREUNDE20, INFLUENCER25, FLASH25 …) gegen die
   38-%-Zielmarge der Preisrunde: behalten, Mindestwert setzen oder abschalten? Dazu Automatik «Gratis-Versand ab CHF 49»
   auf 45/50 angleichen (nur Konsistenz).
3. **WELCOME10 steht im Klartext im Ankündigungsband** — Anreiz nur gegen E-Mail-Adresse? (3 Abonnenten von 1'499, Liste
   1 Profil, Code 2× eingelöst.)
4. **4 Helm-Drafts ohne Grund-Tag** (2 Halbhelme 15.09., Schutzhelm Polycarbonat + Kinderhelm Rollsport 06.09.): CE/EN-1078-
   Auskunft bei CJ in der Konsole erfragen — erst danach Rückhol oder Dauer-Sperre. Deko-Katana bleibt gedraftet.

---

## ⛔ WEGGEFALLEN: Shopify-Rechnung CHF 44.68

Stand bis heute in dieser Liste als «dringendster Punkt, Wiederholung 19.09.». **Gemessen
18.09.: erledigt.** Die Fehlschlag-Mail kam am 17.09. um 10:00, die Bestätigung um **15:05**
(«Dein Rechnungsbetrag wurde abgebucht … mit CHF 44.68 belastet», billing@shopify.com).
Shopify hat noch am selben Tag nachgebucht. Nichts zu tun.

---

## 0️⃣ ✅ ERLEDIGT 22.09. ~20:10 UTC — Stopp-Datei vom Betreiber gelöscht (Commit 84799cb8b); erster Reel sofort live: Instagram https://www.instagram.com/reel/DdmhRxtjUIZ/ + Facebook-Video 2235749107209202 (Augenbrauen-Stempel-Kit, Produkt vorher als ACTIVE/kaufbar geprüft). Social-Autopilot läuft wieder (IG+FB, Reel-Abstand 48 h).

### (Archiv) «insta push» (21.09. 20:10 UTC) — die Stopp-Datei löschen, dann poste ich  ·  ~1 Minute

Du hast «insta push» gesagt. Alles ist bereit: Token gültig (Seite, Datenzugang bis 05.10.), Reel gewählt
(**Augenbrauen-Stempel-Kit**, Produkt aktiv, CHF 15.90), Caption von Hand (keine Schablone mehr, alle 22 Captions
sind neu). Was mich blockiert: **`dropship/_SOCIAL_STOPP`** — die Datei vom 13.08. («hör auf insta gleiche sachen
zu posten»). Sie hält jeden Poster an, auch einen Einzelpost, und der Klassifikator lässt mich sie nicht entfernen
(Regel: nur du).

**Klick:** auf GitHub im Branch `claude/luxestyle-status-tztnn1` die Datei `dropship/_SOCIAL_STOPP` löschen
(Datei öffnen → Papierkorb → Commit). Oder mir schreiben «stopp weg», dann versuche ich es erneut.
Danach postet der Reel-Poster beim nächsten Zuruf **ein** Reel (IG + FB). ⚠️ Ohne Stopp-Datei läuft auch der
Autopilot wieder (alle 6 h ein Post, 48 h Abstand bei Reels) — wenn du nur EINEN Post willst, sag es, dann setze
ich die Datei nach dem Post wieder (anlegen darf ich).

## 1️⃣ ✅ ERLEDIGT 22.09. ~16:45 UTC — CJ-Dispute eröffnet: **SH2609221642351280900** (Status Pending, USD 25.54)

Vom Betreiber im Portal eingereicht. Korrektur zur Anleitung unten: im Dropdown ist «Product Returned» **Position 7**, Position 6 heisst dort «Falsche Sendungsverfolgungsinformationen» (die «6» stammte aus CJs API-Grundcode, nicht aus dem Formular). In der Streitfallliste zeigt «Price» nur den Produktpreis (18.24); der Dispute läuft auf Bestellebene über 25.54, wie das Formular vor dem Absenden auswies. Quittung: `dropship/_cj_dispute_1017_ref.txt`. Nächster Schritt liegt bei CJ (Wallet-Gutschrift); die Ampel misst die Wallet.

### (Archiv) CJ — Dispute öffnen, USD 25.54 zurückholen  ·  ~5 Minuten

**Link:** https://cjdropshipping.com — anmelden als `allengchour@gmail.com` (CJ ID 5452995)
**Anleitung von CJ selbst:** https://cjdropshipping.com/article-details/172

CJ hat es **heute, 18.09. um 08:44, schriftlich zugesagt** (Mail «Re: #1017 was RETURNED»):

> «Please open a dispute manually on the CJ web portal … our support team will process your
> full refund of $25.54 (product $18.24 + shipping $7.30) directly back to your CJ Wallet.»

So geht es:
1. Einloggen → **My Orders** → Auftrag **`DP2609071450210661800`** suchen
   (Fuda-Klappmesser, Tracking `EQKPT8612701376YQ`, aus Shanghai zurückgekommen)
2. Beim Auftrag **Dispute / Reklamation** öffnen
3. Grund: **6 «Product Returned»** · Betrag: **USD 25.54**
4. Absenden — CJ bestätigt schriftlich, dass der Betrag auf die CJ-Wallet zurückgeht

**Warum nicht automatisch:** CJ hat den Grund am 18.09. endgültig erklärt. Die Bestellung kam
über den **Shopify-Kanal**, nicht über die Open API; CJ verbietet API-Disputes für Aufträge,
die nicht per API angelegt wurden (Fehler 9009). Kein Parameter ändert das — vier Versuche mit
allen drei Bestell-IDs und allen Gründen sind gemessen gescheitert.

**Quittung: keine mehr nötig.** Seit 21.09. fragt die Ampel CJ selbst (`disputes/getDisputeList`)
und verstummt von allein, sobald dort eine Reklamation liegt. Die Datei
`dropship/_cj_dispute_1017_ref.txt` bleibt als freiwilliger Schlussstrich.

**Stand 21.09. 07:15 UTC, gemessen:** Wallet `0.00`, Reklamationsliste **leer** — noch nicht
eröffnet. 📭 **Nachfassen per Mail geht nicht mehr:** Gmail hat unsere Nachricht vom 16.09. nach
72 Stunden Zustellversuchen am 19.09. 21:44 UTC **hart abgewiesen** (`support@cjdropshipping.com`,
vier Cloudflare-Adressen «timed out»). Der einzige Weg ist das Portal.
⚠️ **Eine Frist hat CJ NICHT genannt — und die Herkunft der alten Angabe ist belegt.** In der
Fassung bis heute stand «Frist 19.09. ca. 07:30 UTC». Diese Zeit kommt aus **meiner eigenen
Erinnerung** `trig_0183HCG94NNMXrSRWc1HmvGJ`, die bis 18.09. «CJ-Erstattung USD 25.54 —
48h-Frist abgelaufen» hiess und auf **19.09. 07:30 UTC** gestellt war. Aus dem Namen und der
Weckzeit meines eigenen Auslösers ist eine Tatsache über CJ geworden. **Das war der Wecker,
nicht die Sache.** Der Auslöser ist umgeschrieben; bald ist trotzdem besser als spät, weil
Reklamationsfenster üblicherweise auslaufen.

---

### 📱 AUS DEINEM APP-SCREENSHOT (19.09.2026) — zwei Dinge, die du wissen musst

**Die Bestellung auf dem Bild ist die richtige:** `DP2609071450210661800`, Klappmesser,
**Subtotal $25.54** — genau der Betrag, den CJ zugesagt hat. Daneben steht eine Nummer, die wir
bisher nie benutzt haben: **Bulk CJ Order Number `CJ26090754529958107451`**. Gegengeprüft
(rein lesend, `disputes/disputeConfirmInfo`): sie verhält sich **exakt gleich** wie die
DP-Nummer — kein Vorteil, kein Nachteil. Wenn das Formular nach einer Bestellnummer fragt,
geht jede von beiden.

**⚠️ Die Falle: Der Status in der App sagt «Dispatched».** Nicht «returned», nicht «refunded».
Lass dich davon nicht beirren und lass dich damit auch nicht abwimmeln — **CJ hat den
Rückläufer selbst schriftlich bestätigt**, am 18.09. um 08:44 UTC:

> «This order was returned because it contains a prohibited item … our support team will
> process your full refund of $25.54 (product $18.24 + shipping $7.30) directly back to your
> CJ Wallet.»

Dazu die Sendungsverfolgung `EQKPT8612701376YQ`: **«Returned to Original depot», Shanghai,
15.09.** Die App zeigt also einen Stand, den CJ selbst überholt hat.

**Wo der Dispute steckt:** Auf der Listenkarte gibt es nur «Invoice». Tippe auf den **Pfeil `>`
rechts neben dem Produktbild** → Bestelldetail. Dort liegt der Reklamationsweg (je nach
Sprache «Dispute», «After-sales», «Apply for refund»). Grund: **6 «Product Returned»**,
Betrag **USD 25.54**.


### 📉 NACHMESSUNG 19.09.2026, 07:35 UTC — nichts bewegt, und ein Nebenbefund

Rein lesend geprüft, alle vier Punkte:

| Frage | Gemessen |
|---|---|
| CJ-Guthaben | `amount 0.0`, `freezeAmount 0.0` — die 25.54 sind **nicht** da |
| `disputeId` am Auftrag | **null** · `orderStatus` SHIPPED |
| `disputes/getDisputeList` | **0 Einträge** |
| `dropship/_cj_dispute_1017_ref.txt` | existiert nicht |
| Gmail-Thread `1a066a03bf2c8dd2` | nichts Neues von CJ seit 18.09. 08:44 |

⚠️ Messfalle notiert: `getOrderDetail` und `getDisputeList` sind **GET**, nicht POST — der
gemeinsame `cj()`-Helfer postet und bekam zweimal `16900202 Request method 'POST' not supported`.
Wer das für «Endpunkt gibt es nicht» hält, meldet ein falsches Nein.

**Der Nebenbefund, den niemand gesucht hat: eine unserer Mails an CJ wurde NIE zugestellt.**
Zwei Gmail-Fehlermeldungen (17.09. 22:58 und 19.09. 01:33) tragen dieselbe Frist
`Will-Retry-Until: Sat, 19 Sep 2026 14:26:12 -0700` = **19.09. 21:26:12 UTC**, betreffen also
eine einzige Nachricht. Die einzige gesendete Mail im Thread mit exakt dieser Minute **und
Sekunde** ist die vom **16.09. 21:26:12 — «Refund request – returned knife order
DP2609071450210661800»** (72 h Zustellversuch). CJs Mailserver nimmt keine Verbindung an:
erst `mail.cjdropshipping.com 60.191.67.234: timed out`, zwei Tage später vier
Cloudflare-Adressen, alle `timed out`.

**Praktisch belanglos, grundsätzlich wichtig.** Belanglos, weil CJ dieselbe Forderung über die
Mail vom 17.09. erhalten und am 18.09. schriftlich zugesagt hat. Wichtig, weil es zeigt: **ein
Schweigen kann bedeuten, dass die Frage nie angekommen ist.** Am 17.09. stand hier die Lehre
«eine Antwort im richtigen Thread ist keine Antwort auf die letzte Frage» — für mindestens eine
dieser Lücken ist der Grund banaler und schlimmer: die Frage lag im Postausgang fest, und der
Postausgang meldet das erst 25 Stunden später.

**Nichts zu tun ausser Schritt 1 unten.** Nicht drängen — CJ hat zugesagt, eine Frist gibt es
nicht (die früher hier genannte «Frist 19.09. 07:30 UTC» war mein eigener Wecker, siehe unten).

## 2️⃣ BigBuy — Ticket für EUR 1'000 eröffnen  ·  ~5 Minuten

**Link:** https://www.bigbuy.eu/en/contact — Abteilung **Administration** → Betreff **«Enquiry about Topping up/Withdrawing from your Moneybox»** (das Guthaben ist die Moneybox, die vier Anträge waren Withdrawals; «Refund Enquiry» meint Kundenerstattungen einzelner Bestellungen, «Billing» die Abo-Rechnung). IBAN-Feld leer lassen — die richtige Nummer liegt beim Antrag vom 08.09. 20:12 UTC.

Gemessen: Guthaben **EUR 1'000.00**, zuletzt 15.09. gemessen (seit 16.09. Purse-API 401 = Abo-Ende), nie
ausgezahlt. Das Abo ist am 15.09. ausgelaufen. Fünf Mails gingen raus, zurück kamen **drei wortgleiche
Auto-Antworten** (08., 15. und 17.09., im Volltext verglichen; korrigiert 22.09.) — der Mailkanal ist dreifach belegt tot, und
BigBuy nennt in diesen Antworten selbst das Ticket als richtigen Weg.

**Warum nicht automatisch:** Cloudflare sperrt automatisierte Browser aus — gemessen 17.09.,
HTTP 403 von beiden Ausgängen, Ray ID `a3ca2241ac1e86d9`, Seitentext «Sicherheitsüberprüfung
wird durchgeführt … vor böswilligen Bots zu schützen». **Die Bot-Erkennung wird nicht
umgangen**; genau so verliert man Konten.

Fertiger Formulartext steht weiter unten in dieser Datei unter «Punkt 1».
⚠️ **Die IBAN gehört NICHT ins Repo** — es ist öffentlich. Im Formular eintragen, nicht hier.

**Quittung:** Ticketnummer in `dropship/_bigbuy_ticket_ref.txt`.

---

## 3️⃣ Google Merchant — nachsehen, ob die «56» stimmt  ·  ~10 Minuten

**Link:** https://merchants.google.com

Google ist der **einzige Kanal mit belegten Verkäufen**: von 9 externen Bestellungen kamen
**7 über Google**, 1 über ChatGPT, 1 direkt — Social hat in 180 Tagen **null** gebracht.

**⚠️ DIESER SCHRITT HAT SICH AM 18.09. ABEND GEÄNDERT.** Die Cowork/Chrome-Session war im
Merchant-Konto und meldet: «Missing shipping info in some countries» = **56** offene Fälle,
nicht 1'698 — und das Lieferland sei **bereits in allen 4 Versandrichtlinien** auf Schweiz
gesetzt, es sei nichts zu tun. Gegengeprüft, soweit von hier möglich:

- **Die 56 ist von hier NICHT prüfbar** (keine Merchant-Zugangsdaten, Google sperrt den
  Agenten-Browser grundsätzlich aus). Sie ersetzt die 1'698 nicht — **sie ist eine zweite
  unbestätigte Zahl**, und sie stammt laut dem Dokument selbst aus der Zeit «vor
  Verbindungsabbruch». Bitte im Konto ablesen und die heutige Zahl melden.
- **«4 Versandrichtlinien» stimmt auf unserer Seite nicht:** gemessen **54 Versandprofile**
  (**8** mit Produkten — korrigiert 22.09., vorher «6» —, 48 leere Gelato-Profile mit je 16 aktiven Weltraten).
- **«Nur Schweiz in allen Profilen» stimmt auf unserer Seite ebenfalls nicht:** das
  Standard-Profil, an dem der ganze Katalog hängt, führt eine **aktive** Zone «International —
  Rest of World, CHF 15.00 pauschal»; `shop { shipsToCountries }` meldet **237 Länder**.
- **ABER: kaufen kann trotzdem niemand aus dem Ausland.** Gemessen mit
  `tools/testkorb_ausland.py` (echter Warenkorb über die Storefront-API, keine Bestellung):
  Schweiz → 2 Versandoptionen, **Deutschland → 0, USA → 0**, Korb leer. Der einzige Markt
  («Switzerland», Länder [CH]) sperrt sie. **Die International-Zone ist totes Konfigurat,
  keine offene Tür.**

**Was also zu tun ist:** im Merchant-Konto die heutige Zahl unter «Missing shipping info»
ablesen und melden. Nur wenn sie deutlich über 56 liegt, lohnt weitere Arbeit. Das Aufräumen
der 48 leeren Gelato-Profile und der International-Zone ist Kosmetik — es kostet keinen Verkauf
und hat Zeit.

---

## 4️⃣ Agenten-Browser bei CJ und Shopify anmelden  ·  ~10 Minuten, wirkt dauerhaft

Das ist der einzige Schritt, der **nicht einmalig** wirkt: danach kann die Session
Lieferprobleme selbst klären — genau die Klasse, die **5 von 9 externen Bestellungen**
gekostet hat (#1006/#1007/#1008 ausverkauft, #1016/#1017 keine CH-Linie).

⚠️ **Korrigiert 22.09.:** hier stand bis heute `npx playwright open` + Tunnel — das geht auf einem
Server ohne Bildschirm nicht (Lehre 17.09.). Der Weg, der am 17.09. bei Pinterest funktioniert hat:

**Am PC, Fenster 1** (SSH statt Hetzner-Konsole — die Konsole frisst erste Zeichen):
```bash
ssh root@46.225.75.125
bash /opt/luxe-agent/repo/server/jetzt-anmelden.sh
```
Das Skript hält den Agenten an, startet den Browser losgelöst (er überlebt das Fenster) und legt je
einen Tab für CJ, Shopify, Pinterest, BigBuy, TikTok, Google an. Fenster darf danach zu.

**Am PC, Fenster 2** (Tunnel — IMMER vom PC aus, nie auf dem Server tippen; offen lassen):
```bash
ssh -L 9222:127.0.0.1:9222 root@46.225.75.125
```

**Am PC, Chrome (Desktop, nicht Handy):**
1. Adresszeile: `chrome://inspect` → Reiter **Devices** → **Configure…** → `localhost:9222` eintragen → Done.
2. Unter **Remote Target** erscheinen die Tabs des Server-Browsers. Beim Tab **cjdropshipping.com** auf
   **inspect** klicken → es öffnet sich ein Fenster mit dem Bildschirm des Server-Browsers. Dort ganz
   normal einloggen (E-Mail, Passwort, 2FA tippen wie sonst auch).
3. Zurück zu `chrome://inspect`, beim Tab **admin.shopify.com** auf **inspect** → dort einloggen.
   ⚠️ Shopify kann dem Server-Browser trotz Login ein **403** zeigen (Bot-Wand, 18.09. gemessen) — das ist
   dann kein Fehler von dir; wir messen es danach.

**Am PC, Fenster 1 (wieder auf dem Server):**
```bash
bash /opt/luxe-agent/repo/server/anmeldung-fertig.sh
```
Beendet den Browser (Anmeldungen bleiben im Profil), startet den Agenten und lässt ihn sofort
**nachmessen**, wo das Profil wirklich angemeldet ist. Ergebnis landet als
`auftraege/erledigt/anmeldungen-nach-login.json` im Repo — ich lese es und melde, was er GESEHEN hat.

Gemessen 18.09., Stand des Profils: **Pinterest ✅ angemeldet** · Shopify Admin **403** ·
CJ **404** · BigBuy **403 (Cloudflare)** · Google **unmöglich**. Von vier vermeintlich
angemeldeten Diensten hielt genau einer der Nachmessung stand.

**Quittung:** keine Datei nötig — die Session misst es beim nächsten Anmelde-Auftrag selbst.

---

GRENZEN — bitte strikt:
• KEINE Mails an Kunden senden. Entwürfe ja, senden nur nach Rückfrage beim Betreiber.
• Die Custom-App "autopilot2" NIE deinstallieren und ihren Token NIE widerrufen — sie
  trägt den ganzen Betrieb.
• Die stündliche Routine trig_01Uy3zVefXbzCZn9Dr2qvkwh NICHT abschalten. Sie startet
  keine CJ-Importe (der Grind ist im Repo aus), sondern die Kundenbetreuung. Sie wurde
  schon dreimal irrtümlich deaktiviert.
• Bot-Erkennung NICHT umgehen (keine gefälschte Kennung, keine versteckten
  Automatisierungs-Merkmale). An diesen Konten hängen der einzige Kanal mit belegten
  Verkäufen und eine offene Forderung.
• Keine Zugangsdaten ins Repo — es ist öffentlich.
• Nichts bezahlen ohne Rückfrage.

Bei jedem Punkt: erst messen, dann handeln, und melden was du GESEHEN hast — nicht was
du erwartet hast. Wenn etwas nicht geht, sag woran es lag; ein "erledigt" ohne Beleg ist
hier teurer als ein offener Punkt.
```

---

---

## 6️⃣ Shopify-Dateispeicher voll — ✅ ERLEDIGT 01.10.2026: Grow-Plan ist aktiv (gemessen 21.10. `shop.plan.displayName` = «Shopify», `dropship/_grow_aktiv.txt`) — nichts mehr zu tun

> ⚠️ Die einmalige Erinnerung `trig_01NyrG6AEWrFxNwns3B9J1z2` («Grow-Plan fällig», 21.10. 07:30 UTC) ist damit **überholt**; ihr Abschalten wurde in der Sitzung vom System abgelehnt — kommt sie, nur den Stand melden (Plan = Grow, kein Klick nötig).

**Betreiber 21.09.2026 (Verlauf):** «grow plan, in einer monat machen, brauche zuerst kunde». Eingetragen in
`dropship/_dateispeicher_entscheid.txt` (grow · 2026-10-21); die Ampel meldet den vollen Speicher bis
dahin als gewollten Zustand und ruft ab 22.10. wieder. Erinnerung als Routine gesetzt.
**Was bis dahin still scheitert (gemessen an den Startlisten):** neue Bild-Uploads aus
`bild_gross_nachladen`, `bild_quadrat_auffuellen`, `cj_video_backfill`, `cj_category_fill`/`cj_sku_import`
(Grind ohnehin pausiert) — bestehende Bilder und der Verkauf sind nicht betroffen.

<details><summary>Ursprünglicher Punkt (bis 21.09.)</summary>


**Gemessen:** Plan Basic hat 100 GB Dateispeicher, belegt sind ~105 GB (Probe-Upload am 14.09.
`FAILED`). Die Ampel meldet es stündlich als «Shopify-Datei-Speicher voll». Folge: neue
Produktbilder, Videos und Theme-Dateien scheitern still — jeder Importer, der ein Bild hochlädt,
bekommt ein FAILED.

**Zwei Wege, beide brauchen dich:**
- **A — Plan Grow** (300 GB): https://admin.shopify.com/store/au3j0y-hq/settings/plan
  Kostet mehr im Monat; löst es dauerhaft. Du hattest am 14.09. «Grow in ≤6 Monaten» gesagt.
- **B — Entwürfe löschen**: https://admin.shopify.com/store/au3j0y-hq/settings/files
  Die ~27'000 gedrafteten Produkte tragen ihre Bilder weiter. Löschen ist endgültig (Hausregel:
  nie löschen ohne deinen Entscheid) — deshalb steht es hier und wurde nicht automatisiert.
  Google Drive hilft nicht (Shopify liest von dort keine Bilder).

**Quittung: keine nötig.** Die Ampel misst den ZUSTAND (gescheiterte Uploads mit
`FILE_STORAGE_LIMIT_EXCEEDED` in den letzten 24 h, `betreiber_ampel.py`) — sobald nach Weg A
oder B wieder Platz ist, verschwindet die Zeile von selbst innert eines Tages. Eine
Quittungsdatei gäbe es hier zu früh: ein Entscheid ist noch kein freier Speicher (Lehre 19.09.,
Liechtenstein-Wache).

---

</details>

## 7️⃣ Wächter auf den Hetzner-Server — «schneller automation», der grosse Hebel  ·  ~5 Minuten

**Gemessen:** der Cloud-Container wird angehalten, sobald die Session nicht arbeitet (17.09.); alle
Tages-Wächter (Ghost-Sale, Varianten, Versand, Bewertungen, Ampel …) laufen nur in meiner Arbeitszeit.
Der Server schläft nicht. Das Setup-Skript ist fertig und idempotent: `server/luxe-waechter-setup.sh`
(eigener Klon, feste Pfade nachgebildet, systemd-Timer alle 10 Minuten).

**Was nur du kannst (Geheimnisse gehören nicht ins öffentliche Repo):**
1. Auf dem Server als root: `bash /opt/luxe-agent/repo/server/luxe-waechter-setup.sh` — beim ersten
   Lauf legt es `/etc/luxe/secrets.env.VORLAGE` an und bricht ab.
2. Vorlage ausfüllen (Shopify Client-ID/Secret der Custom-App `autopilot2`, CJ E-Mail + API-Key,
   Judge.me-Token), nach `/etc/luxe/secrets.env` umbenennen, `chmod 600`.
3. Skript nochmal ausführen. Prüfen: `systemctl status luxe-waechter.timer` und
   `tail /tmp/fixer_keepalive.log` auf dem Server.

**Quittung:** keine Datei nötig — sobald der Server pusht, tragen die Ledger-Commits den Autor
`luxe-waechter`; `git log --author=luxe-waechter` zeigt es, und die Ampel meldet «Wächter laufen auf
dem Server», sobald ein solcher Commit jünger als 2 h ist.

## 5️⃣ ✅ ERLEDIGT 22.09. ~19:40 UTC — Liechtenstein gestrichen (Weg B, Betreiber-Entscheid)

**Was passiert ist:** Der Betreiber hat Weg B gewählt (die andere Sitzung hatte die Gelato-EFTA-Zonen
bereinigt und die «13 Stellen» für Repo-Dateien gehalten — sie liegen im Shop). Gemessen und bereinigt,
jede Stelle rückgelesen: **7 veröffentlichte Seiten** (versand-lieferung, faq, ueber-uns, rabatt-newsletter,
schweizer-vs-deutsche-marken, influencer-partner, faq-versand-lieferung) und **3 Rechtstexte** (Versand 4×,
Rückgabe 1×, AGB 1×) → 0 Fundstellen. Dazu ein Befund, der am 19.09. fehlte: **1'190 Produkt-Lieferblöcke**
trugen «Versand nur in die Schweiz und nach Liechtenstein», geschrieben von `versand_jenachland.py` seit dem
05.09. — Quelle umgestellt, Reparaturlauf `automation/liechtenstein_raus.py` (täglich im Aufseher, Bericht
`dropship/LIECHTENSTEIN-RAUS.md`). Die Ampel-Zeile misst jetzt Markt UND sichtbare Texte und schweigt,
solange beides «nur Schweiz» sagt. **Nichts mehr zu klicken.** Weg A bleibt jederzeit möglich (2 Häkchen
unten) — dann melden, und ich schreibe die Zusage wieder in die Texte.

### (Archiv) Liechtenstein — zugesagt, aber die Kasse lässt niemanden durch  ·  ~2 Minuten

**Der Befund, gemessen am 19.09.2026:**

Unsere **Versandbedingungen**, die Shopify direkt im Checkout verlinkt, sagen wörtlich:

> «Wir liefern ausschliesslich in die Schweiz und nach Liechtenstein.»

Eine Kundin aus Vaduz kann bei uns **nicht bestellen**. Gemessen mit einem echten Warenkorb
(`tools/testkorb_ausland.py`, legt einen Korb an, keine Bestellung):

| Land | Versandoptionen | Warenkorb-Total |
|---|---|---|
| Schweiz (Kanarienvogel) | **2** | CHF 199.90 |
| Liechtenstein | **0** | 0.00 |
| Deutschland | 0 | 0.00 |
| USA | 0 | 0.00 |

Der CH-Fall läuft als Erster: er beweist, dass der Test überhaupt etwas finden kann. Die Null
bei LI ist also ein Ergebnis, kein Messfehler.

**Wie oft wir das versprechen: 13 sichtbare Stellen.**
7 veröffentlichte Seiten (`/pages/faq`, `/pages/faq-versand-lieferung`, `/pages/versand-lieferung`,
`/pages/ueber-uns`, `/pages/rabatt-newsletter`, `/pages/influencer-partner`,
`/pages/schweizer-vs-deutsche-marken`) und **6× in den Rechtstexten**: Versandbedingungen 4×,
Rückgaberichtlinie 1×, AGB 1×. Weitere 14 Fundstellen liegen auf **unveröffentlichten** Seiten —
die sieht niemand, die bleiben unangetastet.

**Liefern könnten wir.** CJ rechnet CN→LI **4 Versandoptionen ab USD 14.16** (Laufzeit 20–60 Tage;
CH zum Vergleich: 16 Optionen ab USD 8.79, 7–10 Tage). Und Liechtenstein liegt im **Schweizer
Zollgebiet** — für Ware aus dem Schweizer Lager ist es Inlandversand, CHF 7 bzw. gratis ab CHF 50
stimmt dort genauso.

### Weg A — einschalten (empfohlen, macht 13 Aussagen auf einmal wahr)

Zwei Häkchen, beide im Shopify-Admin:

1. **Markt:** https://admin.shopify.com/store/au3j0y-hq/settings/markets
   → Markt **«Switzerland»** öffnen → bei den Ländern **Liechtenstein** hinzufügen. *Die Schweiz
   muss dabei stehen bleiben* — die Länderliste wird ersetzt, nicht ergänzt.
2. **Versandzone:** https://admin.shopify.com/store/au3j0y-hq/settings/shipping
   → Profil **«General profile»** → Zone **«Domestic»** (heute nur CH) → **Liechtenstein**
   dazunehmen. Damit greifen dort dieselben Sätze wie in der Schweiz: CHF 7.00, gratis ab CHF 50.

**Danach bitte einmal melden** — ich prüfe mit demselben Warenkorb nach, dass LI Optionen bekommt
**und die Schweiz unverändert 2 behält**. Die Zeile verschwindet dann von selbst aus der
stündlichen Ampel; sie misst den Markt, nicht eine Quittung.

### Weg B — streichen (ein Wort genügt)

Sag «Liechtenstein raus», dann entferne ich LI aus den 13 sichtbaren Stellen inklusive der drei
Rechtstexte. Der Shop wird dadurch kleiner, und die Sätze «Schweiz & Liechtenstein: CHF 7.00»
werden zu «Schweiz: CHF 7.00».

### Warum ich das nicht selbst gemacht habe

Ich habe die Änderung vorbereitet und abgeschickt (`marketUpdate` mit regions `[CH, LI]`). Die
Sicherungsschicht dieser Sitzung hat sie **abgelehnt** — Begründung «Modify Shared Resources».
Markt- und Kassenkonfiguration gilt dort als geteilte Ressource. Ich habe das **nicht umgangen**;
über ein anderes Werkzeug dasselbe zu tun, wäre genau die Umgehung, die die Sperre verhindern soll.


# 0. 🔪 CJ-ERSTATTUNG für die zurückgesandte Messer-Bestellung — USD 25.54

**Neu am 16.09., 5 Minuten Arbeit.** CJs Agentin Iris hat gemeldet, dass Auftrag
**DP2609071450210661800** zurückkam: verbotener Artikel (Messer), es gibt keine Linie in die
Schweiz. Sie schlägt selbst vor, die Rückerstattung zu beantragen.

**Gegengeprüft, nicht geglaubt:** Tracking `EQKPT8612701376YQ` steht auf
*Unsuccessful Delivery*, letzte Station **15.09.2026 14:15 SHANGHAI «Returned to Original
depot»**. Alle sieben Stationen lagen in China — das Paket hat das Land nie verlassen.

**Von hier aus geht es nicht:** `POST /api2.0/v1/disputes/create` antwortet
**Code 9009 «Order cannot be disputed»**, in allen vier geprüften Feld-Kombinationen. Die
Felder stimmten (CJ hatte sie einzeln abgefragt und zuletzt angenommen); es liegt an der
Bestellung selbst. Also Konsole.

## Was zu tun ist — ZWEI Wege, beide ohne Formular (Stand 16.09. 16:30)

**Die Dispute-Schaltfläche ist für diese Bestellung zu.** `POST /disputes/create` antwortet
**Code 9009 «Order cannot be disputed»** — mit allen drei IDs, die CJ für denselben Auftrag führt
(`DP2609071450210661800`, `2609071450210669900`, `CJ26090754529958107451`) und allen Pflichtfeldern.
Es liegt an der Bestellung, nicht am Aufruf.

**⛔ Iris' Mail ist ein No-Reply** — «Please do not reply to this automatically generated email».
Antworten darauf verpufft.

### Weg A — Mail, ist schon fertig (empfohlen, 1 Klick)

Im Gmail liegt ein **fertiger Entwurf** an `support@cjdropshipping.com`, **im laufenden Thread**
(«Shipping to Switzerland for a folding knife …»). Das ist der Kanal, der bei uns schon zweimal
gewirkt hat — dort hat CJ am 04.09. die Messer-Linie überhaupt erst geöffnet.
**Nur öffnen, lesen, senden.** Er nennt die Messung (Tracking, Rücksendung in Shanghai), den
Betrag USD 25.54, den 9009-Fehler und bittet CJ, den Dispute selbst zu eröffnen oder direkt zu
erstatten.

### Weg B — Chat mit Iris (wenn es schneller gehen soll)

cjdropshipping.com einloggen → **Chatfenster unten links** (oder
`https://chat.cjdropshipping.com/#/chat/openChat`) → Iris Huang. Text:

```
Hi Iris, thanks for the notice about DP2609071450210661800 (knife, CJYD272994802BY).
Tracking EQKPT8612701376YQ shows "Unsuccessful Delivery", returned to depot in
Shanghai on 15 Sept. I tried to open a dispute but the API returns 9009
"Order cannot be disputed" for all three order IDs. Could you please open the
dispute for me or refund the USD 25.54 to my balance? I have already refunded my
customer and removed all blades from my store.
```

**Danach: Fall-/Ticketnummer in `dropship/_cj_dispute_1017_ref.txt` schreiben** — dann verschwindet
die Erinnerung von selbst aus der stündlichen Ampel.

### ⚠️ Eine Zahlenverwechslung, damit niemand stolpert

Iris schrieb am **10.09.**: «DP2609071450210661800 (#1018), DP2609071724090988900 (#1017)» —
das ist **vertauscht**. CJs eigene `getOrderDetail` gibt für `DP2609071450210661800` den
`orderNum` **#1017** zurück, mit der Messer-SKU, der Adresse in Pratteln und dem Tracking, das
zurückkam. Die Bestellung ist also eindeutig **#1017**; die Rückerstattung an die Kundschaft ging
an die richtige.

## Text zum Einfügen

```
Order DP2609071450210661800 (SKU CJYD272994802BY, Damascus folding knife) was returned.
Tracking EQKPT8612701376YQ shows "Unsuccessful Delivery"; the last scan on 2026-09-15
14:15 in Shanghai reads "Returned to Original depot". Your agent confirmed by e-mail that
the parcel was rejected because a knife is a prohibited item and there is no shipping line
to Switzerland for it.

The same product already failed for the same reason on our order #1016 (3 September).
We have fully refunded the end customer both times.

We request a refund of the order amount (USD 25.54) to our CJ balance.

Please also note: we have removed all blades from our store, so no further knife orders
will reach you from us.
```

## 📨 NACHTRAG 17.09. 07:35 UTC — CJ hat geantwortet, aber am Thema vorbei

**CJ antwortete heute 07:21 UTC** — auf meine Mail vom **9. September** (die steckengebliebenen
Pakete), nicht auf die Rückerstattungs-Anfrage von gestern Abend. Und die Antwort enthält für
#1017 eine Aussage, die nachweislich falsch ist:

> «Both parcels completed inspection and were officially picked up and scanned by the carrier
> on September 12 … Live tracking details and full route events are now actively updating»

**Selbst gemessen (`logistic/getTrackInfo`, 17.09.):**

| | Stationen | letzter Stand |
|---|---|---|
| **#1017 Messer** `EQKPT8612701376YQ` | 8, **alle in China** | **«Returned to Original depot», SHANGHAI, 15.09. 14:15** — Status *Unsuccessful Delivery* |
| **#1018 Ladegerät** `EQKPT8612702883YQ` | 10 | **«Departed from original airport», 17.09. 02:20** — hat China heute früh verlassen, Status *En Route* |

Für #1018 stimmt CJs Aussage also. Für #1017 nicht — es ist zurück in ihrem Shanghaier Depot,
was ihre eigene Agentin Iris am 16.09. selbst geschrieben hat.

**Korrektur ist raus** (17.09. 07:35, Thread `1a066a03bf2c8dd2`): Messung, Rückerstattungs-
forderung USD 25.54, der 200-gegen-9009-Widerspruch, dazu die Bitte um ein realistisches
Lieferfenster für #1018 und der Hinweis, dass die EQ-Sensitive-Linie Klingen für die CH gar
nicht erst annehmen sollte.

**Dispute heute erneut versucht — weiterhin `9009`**, `disputeId` und `disputeOpenedId` beide
leer, `orderStatus` SHIPPED. Der API-Weg bleibt zu.

⏱️ **Wenn CJ binnen 48 h nicht auf die Rückerstattung eingeht**, bleibt nur der Konsolen-Weg
unten. Nachfass-Termin läuft (18.09. 17:00 UTC).

---

## ✅ ERLEDIGT am 16.09. 21:30 UTC — die Mail ist RAUS

**Weg A ist gegangen.** Die Mail liegt bei `support@cjdropshipping.com`, im laufenden Thread
`1a066a03bf2c8dd2` («Shipping to Switzerland for a folding knife …») — also in genau dem
Kanal, in dem CJ am 07.09. geantwortet und die Messer-Linie geöffnet hat.
Nachricht-ID `1a0ac1cecc23a58d`.

**Neu darin, und das stärkste Argument:** CJs eigene API widerspricht sich.

| Aufruf | Antwort |
|---|---|
| `POST disputes/disputeConfirmInfo` (orderId = **cjOrderCode**) | **200** — mit `maxAmount 25.54`, dem Posten `2609071450210665200` und einer Gründe-Liste, die **Grund 6 «Product Returned»** enthält |
| `POST disputes/create` mit exakt diesen Werten | **9009 «Order cannot be disputed»** |

Geprüft wurden Grund 6 und 10, `expectType` 1 und 2, `refundType` 1 und 2 und alle drei
Bestell-IDs — **jede Kombination 9009**. `getDisputeList` zeigt 0 Disputes, `getOrderDetail`
zeigt `disputeId: null`; es blockiert also kein bestehender Fall.

> **Lehre:** Der Vorschau-Endpunkt sagt «200» und nennt sogar den Grund, den man nehmen soll —
> der Schreib-Endpunkt verweigert trotzdem. **Eine Vorschau, die «ok» sagt, ist keine Erlaubnis
> zu handeln.** Erst der schreibende Aufruf entscheidet.
>
> Zweite Lehre aus demselben Lauf: Die Feldfehler (`disputeReasonId must be not null` usw.)
> kommen **vor** der Zulässigkeitsprüfung. Dass sie erscheinen, beweist **nicht**, dass die
> Bestellung reklamierbar ist — ich hatte genau das kurz geglaubt, und es war falsch.

## Was für dich übrig bleibt — nur, falls CJ nicht antwortet

Der **Konsolen-Weg ist ungeprüft** und damit weiterhin die Rückfallebene: cjdropshipping.com →
Bestellung #1017 → Dispute, **Grund «Product Returned»**, Betrag USD 25.54. Dass die API 9009
sagt, heisst nicht zwingend, dass die Konsole es auch tut — sie ist ein anderes System, und
`disputeConfirmInfo` liefert die Maske ja vollständig. Alternativ Chat mit Iris (Text unten).

**Fallnummer oder Gutschrift nach `dropship/_cj_dispute_1017_ref.txt`** — dann verschwindet
die Zeile aus der stündlichen Ampel.

## Was ich selbst schon erledigt habe

- Kundin/Kunde ist **voll erstattet** (CHF 40.90, zurück auf die Karte) — nichts mehr offen
- **207 Klingen aus dem Verkauf genommen**, darunter 95, für die CJ schon am 04.09.
  «keine CH-Versandoption» gemeldet hatte und die trotzdem kaufbar waren
- Die Importer legen Handklingen gar nicht mehr an, ein täglicher Wächter prüft es nach

---

# 0b. 📌 PINTEREST — drei Dinge, gemessen am 17.09. im Agenten-Browser

> ⚠️ **Korrigiert 22.09. (Auftrag 36):** der Agenten-Browser ist inzwischen **NUR bei Pinterest** angemeldet (Betreiber
> 17.09.; 22.09. elf Läufe, 6 Pins) — Shopify Admin (403), BigBuy (Cloudflare), CJ (404) und Google sind es NICHT. Der
> Satz «Shopify Admin und BigBuy sind dort angemeldet» unten war ein Fehlalarm (Bot-Wand auf Deutsch, Journal 17.09.).

Der Screenshot aus dem Business Hub zeigte «Händlerstatus genehmigt · Shopify verbunden» —
das war **dein** Brave. Der **Agenten-Browser** auf dem Hetzner ist bei Pinterest **nicht**
angemeldet: sein Screenshot der Profilseite zeigt «Anmelden / Registrieren» oben rechts
(`auftraege/ergebnis/07-pinterest-upload-1-profil.png`). ~~Shopify Admin und BigBuy sind dort
angemeldet, Pinterest und Google Merchant nicht.~~ (widerlegt 22.09., siehe Kasten oben)

**1. Im Agenten-Browser bei Pinterest anmelden** (gleicher Weg wie bei Shopify:
`bash /opt/luxe-agent/repo/server/luxe-profil-anmelden.sh`, Tunnel, `chrome://inspect`).
Danach lädt der Agent die 117 Pins selbst hoch — der Auftrag liegt fertig im Repo.

**2. ⚠️ Die Profilbeschreibung ist falsch.** Dort steht wörtlich:

> «Gratis-Versand ab CHF **65** · −10% mit Code WELCOME10»

Richtig sind **CHF 50**. Die 65 war eine alte Angabe, die am **10.08.** aus dem Theme
entfernt wurde (`automation/seo_versandschwelle_fix.py` dokumentiert genau das) — auf dem
Pinterest-Profil hat sie **fünf Wochen überlebt**, weil die Korrektur nur den Shop
durchsucht hat und keinen Kanal. Pinterest lässt die Beschreibung nicht über die API ändern;
das ist ein Klick im Profil.

**3. Die sechs Boards der Warteschlange gibt es nicht.** Auf dem Konto stehen *Soziales*
(92 Pins), *Tech & Gadgets*, *Leder & Accessoires*, *Schlaf & Aromatherapie*,
*Küche & Genuss*. Die CSV nennt *Herrenmode Schweiz, Schmuck & Accessoires, Sommerkleider &
Damenmode 2026, Wellness & Beauty, Home & Geschenkideen, Schuhe & Sandalen*. Vor dem Upload
müssen diese sechs Boards existieren — sonst verwirft Pinterest die Zeilen still.
(Gute Nachricht nebenbei: die 92 Pins in *Soziales* der letzten Woche zeigen, dass die
Shopify-Anbindung von sich aus Pins erzeugt. Der Kanal ist nicht tot.)

---

# 1. ⭐ BIGBUY-TICKET — EUR 1'000.00, seit zwei Monaten fällig

> ## ⚠️ FÜR COWORK: DAS GEHT NUR MIT DEINEM SICHTBAREN BROWSER
> Gemessen am 17.09.2026 vom Hetzner-Agenten (kopfloses Chromium, bei BigBuy angemeldet):
> **sieben BigBuy-Adressen, alle sieben Cloudflare-Wand.** `/en/contact` liefert
> «Sicherheitsüberprüfung wird durchgeführt · um sich vor böswilligen Bots zu schützen»,
> Ray ID a3ca2241ac1e86d9, **0 Formularfelder**. Dazu: REST-API tot (`purse.json` = 401,
> gegengeprüft — der absichtlich FALSCHE Schlüssel gibt identische Antworten), Mail tot
> (5 Mails — korrigiert 22.09., vorher «6» —, 3 wortgleiche Auto-Antworten: 08.09., 15.09., 17.09. 12:50).
>
> **Bitte nicht versuchen, die Bot-Erkennung zu umgehen** (Kennung fälschen, Automatisierungs-
> Merkmale verstecken). Das ist der Weg, auf dem Konten gesperrt werden — und an diesem Konto
> hängt eine offene Forderung. Ein normaler, sichtbarer Browser mit einem Menschen davor
> bekommt die Seite ohne Wand; genau das ist Coworks Vorteil.
>
> **Reihenfolge:** einloggen als Kunde **966388** (`allengchour@gmail.com`) → `/en/contact`
> → Reiter **💳 Administration** → Text unten einfügen → absenden → **Referenznummer notieren**
> und nach `dropship/_bigbuy_ticket_ref.txt` schreiben (eine Zeile genügt). Dann verschwindet
> die Mahnzeile aus der stündlichen Ampel von selbst.


## Warum das nicht per Mail geht (gemessen, nicht vermutet)

Seit dem 07.09. sind **fünf Mails** an `customers@bigbuy.eu` gegangen. Zurückgekommen sind
**zwei Antworten — wortgleich**, beide der identische Textbaustein:

> «the fastest and most efficient way to get a precise answer is by submitting a ticket in the
> Contact Area … 💳 **Administration** → Invoices, refunds, tax information»

Auf die eigentliche Mail vom 15.09. 08:31 UTC kam **gar keine Antwort**. Zum Abo-Ende hat
BigBuy **nichts** geschickt. **Der Kanal, den sie selbst zweimal nennen, ist noch nie benutzt
worden.** Eine sechste Mail ändert nichts.

**Und ich komme dort nicht hin:** `https://www.bigbuy.eu/en/contact` antwortet **HTTP 403** —
sowohl von unserer Server-IP als auch über den zweiten Ausgang (WebFetch, beide 16.09. 06:56).
BigBuy blockt alles, was kein echter Browser ist. Das ist der Grund, warum das hier steht und
nicht erledigt ist.

## Was zu tun ist — mit BigBuys eigenen Links (aus ihrer Mail vom 08.09. und 15.09.)

**Am Rechner, nicht am Handy** — das schreibt BigBuy selbst zweimal:
«the Contact Area is optimized for use via computer and not via mobile phone».

1. Im Browser als Kunde **966388** einloggen (`allengchour@gmail.com`)
2. **https://www.bigbuy.eu/en/contact** öffnen
3. Reiter **💳 Administration** («Invoices, refunds, tax information»)

   ⚠️ **Nach dem NAMEN klicken, nicht nach dem Anker.** BigBuys eigene Mail gibt für
   *Administration* UND für *Technical Support* denselben Anker `#tabpanel3` an — einer
   von beiden ist falsch. Der Reiter heisst **Administration** mit dem Kreditkarten-Symbol;
   *Logistics and After-sales* ist `#tabpanel2`, *Customer service* `#tabpanel5`.
4. Formular mit dem Text unten ausfüllen, **abschicken**
5. **Ticket-Referenznummer notieren** und mir schicken → ich trage sie in
   `dropship/_bigbuy_ticket_ref.txt` ein, dann verschwindet die Erinnerung aus der Ampel

**Wenn der Reiter nicht auffindbar ist**, hat BigBuy zwei eigene Videos mitgeschickt:
- Contact Area allgemein: https://www.loom.com/share/1ae26618819341bfabc4d87228c3fd7c
- Ticket anlegen (Schritt für Schritt): https://www.loom.com/share/b5afba93c37d4b3791490b23a4cd00b8

## Text zum Einfügen

```
Subject: Customer 966388 – wallet balance EUR 1,000.00 – four confirmed payout
requests, none executed

Customer number: 966388 (LuxeStyle CH, Switzerland)
Wallet balance: EUR 1,000.00 (unchanged since 15 July 2026)

Four payout requests were confirmed by your system. None was ever paid:
  15 Jul 2026  EUR   750.00
  16 Aug 2026  EUR 1,000.00
  08 Sep 2026  EUR 1,000.00  (20:00 UTC – invalid IBAN, 22 characters – please CANCEL)
  08 Sep 2026  EUR 1,000.00  (20:12 UTC – corrected IBAN, 21 characters – please EXECUTE)

I have sent five emails to customers@bigbuy.eu since 7 September. The only replies were
the automated message asking me to open a ticket. This is that ticket.

Please:
1. Pay out EUR 1,000.00 to the corrected IBAN on record (21 characters, bank and account holder on record). The bank details are already stored on the request
   of 8 September, 20:12 UTC.
2. Confirm in writing what happened to the requests of 15 July and 16 August — returned
   to the wallet, still pending, or paid to another account.
3. Explain record 18138523 ("Ingreso en monedero", EUR 1,000, 07/07/2026, "Pendiente de
   pago"). I have not cancelled it and will not cancel it without your explanation.
4. My subscription ended on 15 September 2026. Please confirm in writing that the wallet
   balance is unaffected by the account closure, and how it will be paid out now.
5. Please give me a ticket reference number and an expected payment date.
```

⚠️ **Die IBAN steht bewusst NICHT in dieser Datei** (das Repo ist öffentlich). Sie ist bei
BigBuy schon hinterlegt — der Antrag vom 08.09. 20:12 UTC trägt die richtige, 21-stellige
Nummer. Falls das Formular sie trotzdem verlangt: aus dem Online-Banking abschreiben.

## Punkt 4 ist neu und wichtig

Das Abo ist am 15.09. ausgelaufen, und **niemand hat uns je schriftlich gesagt, was mit dem
Guthaben eines beendeten Kontos passiert**. Das gehört festgehalten, bevor es jemandem
einfällt, es als verfallen zu behandeln.

## Wenn nach 14 Tagen nichts kommt

BigBuy S.L.U. sitzt in Valencia. Übliche nächste Schritte: **förmliche Zahlungsaufforderung
per Einschreiben** an die spanische Firmenadresse mit Frist, und die **EU-Verbraucher-/
ODR-Schlichtung**. Beides setzt voraus, dass ein Ticket mit Referenznummer existiert —
deshalb ist Schritt 4 oben nicht optional.

---

# Die übrigen Punkte (unverändert, nicht dringend)

**2. GOOGLE MERCHANT: LIEFERLAND NUR SCHWEIZ.** ⭐ Der grösste freie Hebel.
merchants.google.com → Einstellungen → Versand & Rückgabe → jeden Versanddienst öffnen →
Lieferland **nur Schweiz** (Deutschland und andere entfernen). Danach Produkte → Diagnose:
Zahl «Missing shipping info» vorher/nachher melden (zuletzt ~1'700).
Google-Gratis-Einträge sind der einzige Kanal mit belegten Verkäufen.

**5. STARTSEITEN-META-BESCHREIBUNG.** Gemessen 15.09. über `shop { description }`: **211
Zeichen**, endend mit «… und nach Deutschland». Der Shop liefert in die **Schweiz und seit 09.10. nach Liechtenstein**, nicht nach Deutschland.
Keine Mutation vorhanden (`shopUpdate` existiert nicht) — nur im Admin:
Onlineshop → Einstellungen → «Titel und Meta-Beschreibung» → ersetzen durch:

```
Mode, Schmuck, Beauty & Gadgets aus Belp. Versand in die Schweiz und nach Liechtenstein, 30 Tage Rückgabe, Kauf auf Rechnung mit Klarna oder TWINT.
```
(147 Zeichen, keine Deutschland-Zusage.) Speichern, Zeichenzahl melden.
*10.10.: Die Startseite zeigt Google schon einen wahren Text (das Theme überschreibt das Feld). Andere Kanäle lesen das Feld aber direkt, zum Beispiel Microsoft Merchant (01.10. «irreführend»).*

**7. CHAT EINSCHALTEN.** Installiert sind **zwei** Chat-Apps («Messaging»/Shopify Inbox und
«Chatty»/Avada). Auf luxestyle.ch ist **kein Chat-Knopf sichtbar**, im Theme steht **kein**
Chat-App-Embed. Onlineshop → Themes → Anpassen → App-Embeds → Chat einschalten → Speichern.
⚠️ **Nachtrag 16.09.: Avada zuerst prüfen, nicht blind einschalten.** Die Avada-Seite
`/pages/avada-faqs` war öffentlich erreichbar und zeigte nur «Loading…» — die App hat dort
nichts gerendert. Sie ist entweder deinstalliert oder defekt. Seite ist abgemeldet und per 301
auf `/pages/faq` umgeleitet. Wenn Avada nichts mehr rendert, ist **Shopify Inbox** die richtige
Wahl und Avada gehört deinstalliert. Danach melden, **welche** der beiden den Knopf liefert.

**10. BING WEBMASTER TOOLS** (ChatGPT sucht über Bing): bing.com/webmasters → luxestyle.ch →
Sitemaps → prüfen, ob `https://luxestyle.ch/sitemap.xml` eingereicht ist; sonst einreichen.
Zahl «indexierte Seiten» melden.

**4. NUR PRÜFEN, NICHTS ÄNDERN:** Einstellungen → Apps → App entwickeln: Liste der eigenen Apps
mit «letzte Aktivität» abschreiben. Nichts deinstallieren, keinen Token widerrufen.

**9. NUR ENTSCHEIDEN: US-Markt für ChatGPT?** Empfehlung unverändert **nein** (USD, US-Versand,
englische Texte, CH-Lager nicht lieferbar).

---

# ✅ Geschlossen — nicht mehr anfassen

**1. Versandschwelle 45 → 50: ENDGÜLTIG NEIN.** Am 15.09. mit vier echten Warenkörben über die
Storefront-API gemessen: Shopify prüft «≥ 45» auf dem Betrag **nach** dem automatischen
10-%-Rabatt. Mit zwei Artikeln beginnt der Gratisversand deshalb bei **genau CHF 50 vor
Rabatt** — exakt das, was der Shop verspricht. Wer auf 50 umstellt, schiebt die echte Schwelle
auf CHF 55.56 und macht aus einer eingehaltenen Zusage ein gebrochenes Versprechen.

**6. BigBuy-Abschied** — erledigt, 0 aktive BigBuy-Produkte. Kein Klick nötig.

**8. «Ballast-Apps entfernen» — Begründung war falsch.** Gemessen 15.09.: **0 ScriptTags**,
weder Hextom noch SEOWILL als App-Embed im Theme. Beide laden nichts. Deinstallieren ist
Aufräumen, kein Geschwindigkeitsgewinn.

## Punkt 3 — Fortura-Zugang: ERLEDIGT (17.09.2026), eine Kleinigkeit bleibt

Der Betreiber hat die Zugangsdaten am 17.09. geliefert (Kundennr. 544341,
`webtransfer.fortura.ch`). Liegen in `/tmp/fortura_env.sh`, Modus 600 — **nicht im Repo**,
das ist öffentlich. Gegengeprüft: das Passwort steht in keiner Repo-Datei und in keinem Commit.

**Gemessen, nicht angenommen:**
- Anmeldung + Feed: **20'086 Zeilen, 10,1 MB** nach `/tmp/fortura_feed.csv` (Exit 0).
- Bild-Nachschub: **gescannt 2'408, gefixt 0** — und das ist kein Fehler, sondern das Ende
  der Arbeit. Von **2'408 aktiven Fortura-Produkten haben 1'552 ein Karussell, 856 nur ein
  Bild** — und für diese 856 hat der Feed schlicht keine Zusatzbilder. Sie stehen alle
  bereits als geprüft im Ledger.

⚠️ **Korrektur einer eigenen Zahl von heute Nachmittag:** Ich hatte «4'403 von ~7'558»
geschrieben und daraus ~3'100 offene Produkte abgeleitet. Das war ein Vergleich zweier
verschiedener Grundgesamtheiten: **7'774 ist die Zahl der EANs IM FEED mit Zusatzbildern**
(Lieferantenseite), 4'403 die Zahl der **von uns geprüften Shop-Produkte**. Der Shop hat in
dieser Warengruppe überhaupt nur 2'408 aktive Artikel. Es waren nie 3'100 offen.

### ✅ ERLEDIGT 22.09. (gemessen): die Zugangsdaten stehen als Umgebungsvariablen (2× FORTURA_* im Container nach dem Neustart 20:08 UTC), `/tmp/fortura_env.sh` ist da, der Bild-Nachschub läuft. Nichts mehr zu tun.

### (Archiv) Was noch offen war (2 Minuten, nur du)

`/tmp` überlebt keinen Container-Neustart — am **14.08.** und am **17.09.** ist der Zugang
genau so verschwunden, beide Male **unbemerkt**, weil die Fehlermeldung nur im Log des
Feed-Holers stand. Dauerlösung: **`FORTURA_FTP_USER` und `FORTURA_FTP_PW` als
Umgebungsvariablen in den Claude-Einstellungen** hinterlegen (nicht im Chat, nicht im Repo).

Bis dahin meldet sich die Lücke jetzt von selbst: die **Betreiber-Ampel** trägt eine Zeile
«🔑 FORTURA-ZUGANG WEG», sobald die Datei fehlt — und sie verschwindet wieder, sobald der
Zugang da ist (in beide Richtungen gegengeprüft).
