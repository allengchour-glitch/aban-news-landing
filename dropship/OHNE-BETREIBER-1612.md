# Ohne Betreiber (16.12.2026)

Auftrag: «automatisierung so das du mich nicht brauchst». Grenzen unverändert: kein Geld, keine Mails an Kundinnen, Behörden oder Fortura (nur Entwurf), keine Personendaten im Repo.

## Ergebnis

| | vorher | nachher |
|---|---|---|
| Betreiber-Punkte im Inventar | 21 | 12 (3 einmalige Klicks, 4 seltene Konto-Klicks, 5 Geld/Entwurf) |
| davon wiederkehrend | 10 | 4 (CJ zahlen, Aufpreis bei Linienwechsel, Werbebudget, Entwürfe senden) |
| Karten auf der Klickliste | 12 (3 «Jetzt») | 11 (3 «Einmal einstellen, dann nie wieder», Rest «Später»/Ruhen/Hinweis) |
| ⚠️-Fehlalarme in «BRAUCHT DICH» | 5 (Hetzner ×3, KI-ANTWORTEN 4.9, CH-LAGER/DRUCK-Tarif) | 0 nach dem nächsten ask_wache-Lauf (Hetzner + Tarif-Befund sofort weg) |

## Was jetzt allein läuft

1. **CJ-Nachfrage per Mail** (`automation/cj_nachfrage_queue.py`)
   - Fälle: bezahlter Auftrag ≥ 120 h unversandt (`unshipped_5d`), Drohne/Akku mit equick-Nummer (`drohne_equick`, Text wie `LX1066-VERSAND-1612.md`).
   - Regeln aus `bestell_ampel` importiert, nicht kopiert. Ledger `dropship/_cj_mail_gesendet.tsv`: höchstens 1 Mail je Auftrag und Grund je 5 Tage, höchstens 5 am Tag. Queue mit fertigem Text: `dropship/_cj_mail_queue.jsonl`.
   - Senden kann nur die Sitzung (Zoho ALS info@). Die Zahlungswache (`cj_zahlung_offen.py`, auch im stündlichen Keepalive) druckt jetzt `⚠️ CJ-MAIL FÄLLIG: … → senden an support@cjdropshipping.com`. Nach dem Senden `--quittieren`. Danach zeigt die Bestell-Ampel «CJ gefragt DD.MM.» statt «CJ fragen».
   - Vorbelegt: LX1064/LX1066 (Portal-Ticket des Betreibers 16.12.). Heute fällig: **LX1062** (5 T unversandt).
   - Selbsttest 27/27 mit Kanarien LX1062 fällig, LX1065 nicht, LX1064/1066 Drohne fällig, LX1063 (YT) nicht, erstattet/Fortura nicht, Lipo-Laser nicht. Mutationen (Sperre 0 Tage, Quittung ignoriert) werden rot.
2. **KI-ANTWORTEN-Wache** kennt den Tarif 4.90 (aus `faq_preis_wache.VERSAND_PREIS`, eine Quelle). Test: CHF 7 ist jetzt fremd. Mutation (Faktor 1000) wird rot. Die Ampelzeile ändert sich beim nächsten Tageslauf.
3. **CH-Lager-/Druck-Profil**: Der Tarif-Befund «Bedingungen ≠ General» war ein Fehlalarm. Gemessen mit `ch_lager_profil.py --test` (draftOrderCalculate, schreibt nichts): Korb-Matrix 8/8 gleich oder günstiger. Regel: Ein 0.00-Tarif ohne Bedingung ist erlaubt, solange General keine Untergrenze über 0 hat. «Kostenloser Versand» ohne Bedingung bleibt rot. Beide Trockenläufe zeigen «Tarife ok», das Zuordnen läuft wieder. Am Shop wurde nichts geändert.
4. **Hetzner-Lärm**: Solange die Karte `bot_still` in «Ruhen» liegt, fallen BOT STILL, SERVER-PLATTE und Hetzner-Wächter aus «BRAUCHT DICH» weg. Höchstens einmal in 7 Tagen kommt eine ℹ️-Zeile (Stand `dropship/_ampel_hetzner_ruhe.json`). Nimmt der Betreiber die Karte aus «Ruhen», gilt wieder der volle Alarm. Test `automation/test_hetzner_ruhe_ampel.py` 7/7, `test_ampel_delta` 237/237.
5. **Klickliste**: Die Index-Karte ist gestrichen (nur noch auf Zuruf). UID und Meta-Identität sind eine Karte. Geld-Karten stehen kurz unter «Später». Die neue Info-Karte heisst «CJ zahlen bleibt bei dir».

## Einmal-Karten (B)
1. Google Ads Kaufmessung: Shopify-Admin → Apps → «Google & YouTube» → Einstellungen → Conversion-Tracking → Aktivieren.
2. UID + Meta-Identität: business.facebook.com → Unternehmensinfo → Steuer-ID CHE-177.461.187 → Sicherheitscenter → verifizieren; danach dieselbe UID bei TikTok und Pinterest.
3. TikTok-Bio-Link: App → Profil bearbeiten → Website luxestyle.ch/tt.

## Bleibt beim Betreiber (C)
CJ-Aufträge bezahlen (Auto-Pay nur ab USD 2000 Guthaben), Aufpreis bei Linienwechsel, Werbebudget, TikTok-Werbevertrag, Fortura-Probebestellung, Mails an Kundinnen, Behörden und Fortura (Entwurf fertig, er sendet).

## Offen (A, nicht in dieser Runde)
- Bestellmotor: Drohnen gar nicht erst auf equick legen. Bewusst offen, weil der Linienname den Spediteur nicht verrät (siehe LX1066-Bericht). Die Mail-Automatik fängt es nach dem Anlegen ab.
- `kategorie_ki.py` bricht bei leerem Groq ab. Ein Ersatz-Prüfer würde die Unabhängigkeit der zwei Prüfer brechen, das braucht einen eigenen Entwurf.
- Judge.me-Altbestand ausblenden: Trockenlauf steht aus.

## Prüfung (unabhängiger Prüfer, 16.12. ~22:15 UTC)
- Bestanden. Selbsttests grün: cj_nachfrage_queue, ask_wache 36/36, ch_lager_profil 17, bestell_ampel, test_hetzner_ruhe_ampel, test_ampel_delta 237/237. items.json gültig, Klickliste baut (11 Punkte).
- Kanarien gegen Live-Daten (bestell_ampel): LX1062 fällig, LX1065/LX1063 nicht, LX1064/LX1066 als Portal-Ticket gesperrt. Ledger-Probe mit Wegwerf-Datei: 1. Lauf 3 fällig → quittiert → 2. Lauf «nichts fällig», Queue leer.
- Korrigiert: Mailtext «paid 5 days ago» → «more than 5 days ago» (Shopify zeigt 6 T); Drohnen-Text «we will confirm it» → «we will reply before you charge anything» (keine Zahlungszusage). Kein Zahlungs-API-Aufruf, keine Personendaten, nichts gesendet.
