---
name: fertiger-entwurf
description: Immer wenn eine Mail, ein Brief oder ein Antrag für den Betreiber vorbereitet wird (Ausgleichskasse, Bundesamt für Statistik, Steuerverwaltung, Kunden, Lieferanten, Plattformen) - liefert einen FERTIGEN Gmail-Entwurf (Name, Adresse, Nummern eingesetzt, menschlicher Ton, Anhänge dran, kein Platzhalter) und sendet erst auf das ausdrückliche Wort «senden». Nicht für Mails, die die Sitzung ohne Betreiber-Entscheid schicken darf (es gibt kaum welche).
---

# Fertiger Entwurf — der Betreiber bestätigt nur oder sendet nur

**Betreiber 07.12.2026, wörtlich:** «name und adresse einfügen fix fertige entwurf immer», «email wie ein mensch schreiben», «abannews vergessen» (gegenüber der Ausgleichskasse), «exel tabelle schon einreichen», «perfekte automation machen ich will nur bestätigen oder senden».
Heisst: Nach der Arbeit der Sitzung bleibt für ihn EIN Handgriff — im Chat «senden» schreiben oder in Gmail «Senden» antippen. Nichts zum Ausfüllen, nichts zum Löschen, nichts zum Anhängen.

## Die Regeln

1. **FERTIG** = Empfänger richtig, Betreff, Anrede mit dem Namen der Bearbeiterin, Name, Adresse und verlangte Nummern (z. B. AHV-Nummer, wenn die Behörde sie «in der Antwort wiederholen» will) schon eingesetzt, alle Anhänge dran, kein «[…]»-Platzhalter, kein «Hinweis vor dem Senden löschen», kein Markdown.
2. **Personendaten gehören NUR in den Gmail-Entwurf** — nie ins öffentliche Repo, ins Journal, in die Klickliste, in die #memory-Notizen oder in den Chat. Quellen, nie raten: der Brief (Foto im Chat, bei neuer Sitzung im Sitzungsprotokoll `/root/.claude/projects/…/<sitzung>.jsonl`, Bilder lassen sich per Python herausschneiden), der frühere Entwurf oder die gesendete Mail im Gmail-Thread. **An Subagenten und Workflows nur Platzhalter** (`[NAME]`, `[STRASSE_ORT]`, `[AHV]`) geben und die echten Werte erst beim Anlegen des Entwurfs selbst einsetzen.
3. **Menschlicher Ton:** Sie-Form, Schweizer Hochdeutsch (ss), kurze Sätze, wie der Betreiber selbst schreiben würde, keine Floskeln («ich hoffe, diese Nachricht erreicht Sie wohlauf», «des Weiteren», «bezugnehmend»), keine Gedankenstrich-Ketten, keine Behördensprache, nichts Erfundenes. Bewährt: Workflow mit drei Schreibern (knapp / persönlich / ruhig), Auswahl, zwei unabhängige Prüfer (Fakten und «klingt nach KI?») und ein Lektor; Muster `GEDAECHTNIS-JOURNAL.md` 08.12. ✉️.
4. **Themen, die NICHT in die Mail kommen:** abannews (Betreiber 07.12. «abannews vergessen»), die Berufsbezeichnung des Hauptberufs, Beträge und Gewinn/Verlust-Behauptungen, die nicht belegt sind.
5. **Anhänge:** `mcp__Gmail__create_draft` mit Datei-Verweis `sha256:<Prüfsumme>:<absoluter Pfad>` und `filename`; insgesamt höchstens 25 MB (mehr: zwei Entwürfe oder Drive-Link). **Ein Entwurf mit Anhängen wird nie mit `update_draft` geändert** (das entfernt die Anhänge): neuen Entwurf mit denselben Dateien anlegen, den alten löschen (`delete_draft`).
6. **Prüfen vor der Meldung:** Entwurf mit `get_draft` zurücklesen; mechanisch (Python) prüfen: kein `[`…`]`, kein «Hinweis», Anhangszahl und -namen stimmen, Empfänger, Betreff. Dann erst melden.
7. **Meldung an den Betreiber (höchstens 3 Zeilen):** «Entwurf an <Stelle> fertig (N Anhänge). Senden: Gmail → Entwürfe → Senden, oder schreib «senden».» Bei Routinen zusätzlich Handy-Push (`PUSH-KANAL`, ntfy).
8. **Senden NUR auf sein ausdrückliches Wort** («senden», «ja senden»): `mcp__Gmail__send_message` mit `draftId` (sendet den Entwurf unverändert). Nie vorher, nie aus einer Routine heraus, nie «zur Sicherheit». Danach: Gesendet-Ordner lesen (`get_thread`), Klickliste-Karte entfernen, Journal-Zeile ohne Personendaten, Wiedervorlage 7–10 Tage später (Zoho zuerst, dann Gmail auf die Antwort).
9. **Wer einen Entwurf nicht fertig bekommt** (Datum, Betrag oder Nummer fehlt): EINE Frage an den Betreiber, nicht einen Entwurf mit Lücke liefern.

## Ausgleichskasse Bern (Stand 08.12.2026)

Empfängerin `tr3@akbern.ch` (Team Region 3, Bearbeiterin Frau M. Schluchter), Bezug «Brief vom 09.07.2026, Anmeldung für Selbständigerwerbende», Frist **31.01.2027** (Sonntag → Versand bis Fr 29.01.). Zu liefern: Kundenquittungen, Belege über Auslagen, Lieferantenrechnungen, Werbematerial, Aufstellung 10.06.–31.12.2026, Aufstellung ab 01.01.2027. Erstentwurf mit allem, was heute da ist (Aufstellung als Excel «Stand heute»); Nachlieferung im Januar als zweiter fertiger Entwurf in derselben Konversation. Werkzeuge: `tools/ak_bern_aufstellung.py`, `tools/ak_bern_quittung.py`, `tools/ak_bern_cj_belege.py`, Ablauf `dropship/BUCHHALTUNG-STEUERN.md`. UID-Bitte: Die Kasse meldet an das UID-Register und schickt eine Anmeldebestätigung (BFS-Ticket 982485 vom 30.11.2026), die der Betreiber dem BFS weiterleitet.
