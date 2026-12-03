---
tags: [falle, teuer-gelernt]
quelle: Routine Verbesserungsrunde 03.12.2026 20:25 UTC, GEDAECHTNIS-JOURNAL.md 🪫, dropship/GROQ-VORSORGE-2026-12-03.md
gelernt: 2026-12-03
---
# Groq-Vorsorge: Ausfall ist nicht Kontingent, Attrappen-Prüfläufe verschmutzen echte Dateien

(1) Ein Merker, der nur auf Tageslimit-429 hört, lässt bei widerrufenem Schlüssel (401/403), abgeschaltetem Modell (404/model_decommissioned) oder gestörtem Dienst (5xx) dieselbe CJ-Punkte-Verbrennung zu (Simulation: 332'260 Punkte/Tag) — jede Kette mit bezahlter Vorarbeit braucht einen Merker für BEIDE Klassen (groq_text.mjs: Ausfall-Merker 10 min, verdoppelt bis 2 h). (2) Ein Prüflauf mit ersetztem fetch, der groq_text.mjs ohne umgelenkte Dateien lädt, schreibt in die ECHTEN /tmp-Dateien (03.12. 20:08: Merker mit erstmals +161 min, Eimer-Einträge org_AAA/lim 100) — das Modul schützt sich jetzt selbst (schreibenErlaubt), und jedes Prüfskript lenkt GROQ_TPD_DATEI/GROQ_KONTINGENT_DATEI/GEMINI_FREI_DATEI um. (3) Eine Mutationsjagd findet, was der eigene Test nicht sieht (alter Test tötete 64,9 %): Überlebende einzeln lesen, echte mit Zusatztests töten. (4) Skripte, die der Aufseher stündlich ausführt, nie rot zwischen zwei Commits lassen: Test und Modul zusammen einsetzen, Dateien atomar ersetzen (temp + mv; node --check braucht .mjs).

Verwandt: [[Hypothese-mit-Datum]]
