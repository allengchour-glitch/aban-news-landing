---
name: betreiber-seite
description: Immer wenn der Betreiber Index-Links will, einen Haken oder eine Antwort auf der Seite gegeben hat oder etwas nur er tun kann - die EINE Betreiber-Seite «Klickliste LuxeStyle» (Artifact mit Datenbank) pflegen: Haken lesen und nachprüfen, neue Betreiber-Punkte eintragen, die Seite einfach halten (Jetzt/Danach/Später); Index-Runde nur auf Zuruf. Nicht für Aufgaben, die die Sitzung selbst erledigen kann.
---

# Betreiber-Seite pflegen — eine Seite, täglich frisch, keine Details im Chat

**Betreiber 06.12.2026:** «mache alles autonom, workflow besser automatisieren, will keine details lesen». Darum: alles, was nur er tun kann, steht auf EINER Seite
(Schritte, Links, Einfüge-Texte, Haken); der Chat bekommt höchstens 3 kurze Zeilen und den Link. Was die Sitzung selbst kann, kommt NIE auf die Seite.

- **Seite:** https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe (privat, `db`-Fähigkeit). Daten `dropship/betreiber-seite/items.json`, Bau `automation/betreiber_seite/klickliste_bauen.py`, Erklärung `dropship/betreiber-seite/LIESMICH.md`, Volltext aller offenen Punkte `dropship/BETREIBER-ANLEITUNG-0612.md`.
- **Datenbank der Seite:** Sammlung `klick` (ein Dokument je Punkt-ID: `{done, antwort, at}`), Sammlung `index` (Dokument `heute`: die Index-Liste des Tages). Lesen/Schreiben mit `ArtifactData` (per ToolSearch laden).

## A. Index-Runde (NUR auf Zuruf des Betreibers, ~15 Min., 0 Credits)

> **Seit 07.12.2026 ~19:15 UTC nicht mehr täglich** (Betreiber «klickliste aktualisieren, machs einfacher für mich»); **auf Zuruf «google index»** (07.12. ~22:10 UTC) steht die Karte `index_heute` (`"dynamisch": "index"`) wieder in «Jetzt». Die Runde unten läuft nur, wenn er Index-Links verlangt: erst messen, ob die LETZTE Liste abgearbeitet wurde (`inspect_urls` auf ihre Adressen: 0 von 10 gecrawlt = nicht beantragt), dann dieselben Adressen mit FRISCHEN `inspectionResultLink` (jede Antwort liefert neue `id=`-Token, alte Links können ablaufen) neu anbieten und das Dokument `index/heute` mit `if_version` schreiben.

Der Betreiber klickt ~10 Adressen in der Search Console an («Indexierung beantragen» geht nur eingeloggt, ohne Schnittstelle). Du wählst sie.

1. **Schon erledigt heute?** `tail -3 dropship/_gsc_index_angefragt.tsv` — steht für das heutige Datum schon «angeboten», nichts tun.
2. **Kandidaten sammeln (höchstens 16):**
   - nie beantragt und nicht indexiert: `python3 tools/index_probe.py --antraege` (liest `dropship/_index_stand.tsv`; ist der Stand älter als 3 Tage, Messung erneuern: `--pakete`, je Paket `inspect_urls`, dann `index_probe.py <paket_*.json>`);
   - NEU oder geändert in den letzten 14 Tagen und veröffentlicht: Shopify `graphql_query` — `collections(first: 60, sortKey: UPDATED_AT, reverse: true)` (`handle`, `title`, `productsCount`, `descriptionHtml`-Länge; nur ≥ 15 Produkte und ≥ 400 Zeichen Text), `articles(first: 30, sortKey: UPDATED_AT, reverse: true)`, `pages(first: 30, sortKey: UPDATED_AT, reverse: true)`;
   - Saison: bis 24.12. Geschenk/Winter/Weihnachten, danach Silvester, ab ~10.01. Valentinstag/Muttertag-Vorlauf.
3. **Ausschliessen:** alles, was in `dropship/_gsc_index_angefragt.tsv` in den letzten 14 Tagen «angeboten» stand, in `dropship/_index_beantragt.tsv` steht, laut `_index_stand.tsv` schon indexiert ist, sowie Sperr-Klassen (Klingen, Erotik, Kostüme/Lizenz …). Alte Kollektionen mit «Crawled – currently not indexed» NUR, wenn Text oder Produkte nach dem letzten Abruf geändert wurden (sonst wirkungslos, Befund 22.10.). **Ausnahme (08.12.2026):** eine Seite, die «angeboten» stand, deren Nachmessung aber «URL is unknown to Google» oder weiter «Discovered» zeigt (Antrag nie angekommen; Beispiel `streaming-hdmi-adapter`: dreimal angeboten, Nachmessung «unknown»), darf nach dieser Nachmessung sofort wieder angeboten werden. Die Nachmessung steht als eigene Zeile im Ledger; Gegenprobe: 9 von 10 beantragten Seiten der Runde 7 waren nach 1,5 h indexiert, 0 von 2 Kontrollen.
4. **Bei Google nachsehen:** OpenSEO `inspect_urls` (projectId `443c940c-93c9-4feb-9d0c-1e4d1d88c6cf`, Pakete von HÖCHSTENS 4 Adressen, ~10 s je Paket; zehn Adressen laufen in den 60-s-Timeout). Gelesen wird `indexStatusResult.coverageState`, `lastCrawlTime` und der Direktlink (`link`). «Submitted and indexed» = verwerfen.
5. **Zehn wählen:** Umsatzbezug zuerst (Saison, Geschenk, Nachfrage aus `dropship/_gsc_seiten.json`, ChatGPT-Landeseiten), dann Neuheit; höchstens drei gleiche Themen; ein paar Reserve-Adressen notieren.
6. **Aufschreiben:** Auswahl als JSON (Format im Kopf von `tools/index_runde.py`; `link` mit `&`, nicht `&amp;`) in eine Datei, dann
   `python3 tools/index_runde.py <auswahl.json> <JJJJ-MM-TT> "Index-Runde N" --schreiben` → schreibt Klickliste, Ledger und `dropship/betreiber-seite/index_heute.json`;
   danach `ArtifactData set` — `url` der Seite, `collection` `index`, `doc_id` `heute`, `file_path` `dropship/betreiber-seite/index_heute.json`. Die Seite zeigt die zehn Links sofort (kein Neuveröffentlichen nötig), die Haken beginnen jeden Tag neu. Committen + pushen.
7. **Nachmessung:** nach 3 Tagen dieselben Adressen mit `inspect_urls` (nur nach dem Abruf zählt eine Messung: `index_probe.py --abgerufen-seit`).

## B. Haken und Antworten lesen und nachprüfen (jeden Lauf, 2 Min.)

`ArtifactData list` auf Sammlung `klick`. Je Dokument mit `done: true` die Karte in `items.json` öffnen: das Feld **«danach»** sagt, wie du es selbst nachprüfst (messen, nicht glauben). Entscheide (`antwort`):

- `groq_developer` = `ja` → SOFORT messen: `/opt/node22/bin/node automation/groq_schluessel_status.mjs --tarif-messen` (eine Anfrage je Konto, liest `x-ratelimit-limit-requests`, speichert in die Tarif-Datei: «Developer ✓» — laut Groq-Doku 500'000/Tag, bei uns noch nie beobachtet, die Schwelle ist 100'000 — statt «Gratis» mit 1'000/Tag, ab 14.12. laut Groq-Mail 100/Tag); die Ampelzeile «GROQ-SCHLÜSSEL» zeigt die Sofortmessung beim nächsten Aufseher-Lauf, sonst misst der Aufseher Konten ohne frischen Tarif selbst einmal je 24 h. Zeigt das Konto noch «Gratis», bleibt die Karte offen (auf der Karte «geprüft … noch nicht» ergänzen), Journal; `nein`/`spaeter` → nichts ändern, Kimi-Deckel beobachten.
- **Kassen-Einstellungen (Opt-in, Trinkgeld, Zahlarten) nie am Zeitstempel des Checkout-Profils prüfen** (er blieb 02.11., obwohl gespeichert; Fehlurteil 07.12.), sondern an der Live-Kasse: `/opt/node22/bin/node tools/kaufweg_handy.mjs --aus /tmp/kaufweg_kasse`, Schritt 7 und `schritt-7-voll.png` ansehen. PR-Haken: `gh api repos/<owner>/<repo>/pulls/<nr>` (`state`, `merged`).
- Eine Karte, deren Haken die Nachprüfung NICHT besteht, bleibt offen: auf der Karte eine kurze Zeile ergänzen («geprüft … noch nicht»), nie still abhaken.

## C. Neue Betreiber-Punkte und Aufräumen

**Aufbau der Seite (Version 20, 07.12.2026 ~22:25 UTC, Betreiber «später klickliste auch machen was ich machen kann»):** Gruppen «Jetzt» (genau EIN Punkt: der dringendste oder der, den er gerade verlangt hat), «Danach» (höchstens 4 kurze Klicks, ≤ 3 Schritte je Karte), «Bis <Datum>» (nur Punkte mit echter Frist), **«Später: Klicks, wenn du Zeit hast»** (Karten mit vollen Schritten, nach Aufwand), **«Später: Entscheide (Schweigen = bleibt wie jetzt)»** (Karten, je Antwort ein Satz im Chat), **«Ruhen»** (Karten, nur wenn er es wieder will) und **«Hinweise»** (EINE Info-Karte `"art": "info"` mit Zeilen, nichts zu tun). **Alles, was NUR er tun kann, steht als Karte in einer Später-Gruppe, nie nur als Zeile.** Der oberste offene Punkt klappt von selbst auf, alle anderen bleiben eingeklappt (Titel + Dauer), ein erledigter schliesst sich. Ein neuer Betreiber-Punkt kommt als Karte in «Später: Klicks» (oder «Entscheide»); er rückt nach «Danach»/«Jetzt», wenn er dran ist. Adressen und Texte als `einfuege`-Block (Kopieren-Knopf). Beim Entfernen erledigter Karten nichts still streichen, was der Betreiber nicht abgehakt hat. Die Karten der 24er-Fassung stehen unverändert in git (`105b3621ed:dropship/betreiber-seite/items.json`).

- Entsteht ein Punkt, den nur der Betreiber tun kann (Login, Klick, Zahlung, Entscheid): Karte in `items.json` mit **Titel (kurz), «warum» (1–2 Sätze), Dauer, Schritte (Link/Menüpfad), Einfüge-Text, «danach»**. Gruppen: wie oben (Jetzt, Danach, Später: Klicks, Später: Entscheide, Ruhen, Hinweise).
- Erledigte und nachgeprüfte Karten aus `items.json` nehmen. Dann: `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json /tmp/klickliste.html` und mit dem Artifact-Werkzeug **dieselbe Datei erneut veröffentlichen** (`url` der Seite, wenn die Datei aus einer anderen Sitzung stammt; `capabilities` nicht ändern — `{"db":{}}` bleibt).
- **Menünamen immer DEUTSCH und aus der Quelle** (Betreiber 07.12. «ist auf deutsch bei mir»: Shopify, Judge.me und ntfy laufen bei ihm deutsch). Namen und Pfade aus `help.shopify.com/de` holen (dort stehen die Schritte «Mobil» mit den deutschen Abschnittsnamen), nie englische Namen raten. Ist ein deutscher Name nicht belegt (Judge.me), schreibe ihn mit «(englisch: …)» daneben und bitte auf der Karte um einen Screenshot der Seite. **Geheimes (ntfy-Thema, Schlüssel) steht nie auf der Karte**, die Karte sagt «aus dem Chat»; ein erratbares Thema (z. B. «luxestyle») ablehnen und das Zufalls-Thema aus `/tmp/ntfy_topic` im Chat nennen, danach `python3 automation/betreiber_push.py --test`.
- Das Repo-Dokument `dropship/BETREIBER-ANLEITUNG-0612.md` ist der Volltext; ein Punkt, der dort fehlt, gehört hinein.

## Meldung an den Betreiber

**Höchstens 3 kurze Zeilen:** was ER tun muss (Link zur Seite genügt), was heute neu ist (z. B. «Index-Liste von heute steht oben»), nichts über Herleitung. Eingänge, bei denen er nichts tun muss, werden gelesen, abgearbeitet und im Journal vermerkt — nicht gemeldet. **Was er zum Handeln braucht (Thema, Link, Einfüge-Text, nächster Schritt) steht in der LETZTEN Nachricht der Runde, nie nur im Zwischentext** (07.12.: das ntfy-Thema stand nur im Zwischentext, er fragte zweimal «welche thema»).

## Fallen (teuer gelernt)

- **Sitzungs-Quote:** «Kontingent überschritten» in der Search Console ist KEIN Fehler der Seite — die Anleitung sagt: stoppen, der Rest kommt morgen.
- Die Direktlinks stammen aus `inspect_urls` und enthalten die Adresse der Seite; ein Link, der nicht öffnet, wird durch die Adresse im Suchfeld der Search Console ersetzt.
- **Ein Haken ist eine Absicht, kein Beweis** (07.12.: PR 3371 abgehakt 18:10 UTC, bei GitHub weiter `open`; Kasse abgehakt 20:21 UTC, live gespeichert). Wird ein Haken nicht bestätigt, bekommt die Karte eine NEUE ID mit dem Vermerk «dein Haken zählt noch nicht»; sein alter Haken bleibt als Quittung stehen. Stellt sich später heraus, dass MEINE Messung falsch war (Kasse), die Karte wieder entfernen und es dem Betreiber in einem Satz sagen.
- **Nie** Antworten des Betreibers aus dem Chat als Haken auf die Seite übertragen, ohne es zu sagen; die Seite ist SEINE Quittung.
- Die db-Fähigkeit liefert keinen automatischen Vorschaubild-Screenshot — kein Fehler.
