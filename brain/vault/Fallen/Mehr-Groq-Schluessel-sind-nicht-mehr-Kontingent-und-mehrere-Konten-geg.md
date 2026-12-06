---
tags: [falle, teuer-gelernt]
quelle: Journal 06.12.2026 🔑 «habe doch mehrere groq api»
gelernt: 2026-12-06
---
# Mehr Groq-Schlüssel sind nicht mehr Kontingent — und mehrere Konten gegen Limits verbietet die AUP

Ein Groq-Limit gilt je ORGANISATION (Konto) und Modell, nicht je Schlüssel: fünf Schlüssel waren zwei Konten (1,2,4,5 | 3), gemessen am gemeinsamen Zähler und an der Organisations-ID im 413-Fehlertext einer zu grossen Probe-Anfrage an ein Modell ausserhalb der Kette (kostet kein Kontingent). Die Groq-AUP (console.groq.com/docs/legal/ai-policy) verbietet ausdrücklich, Limits per mehreren Konten oder Organisationen zu umgehen; Sperre ohne Vorwarnung (Services Agreement §7). Also nie weitere Konten anlegen oder dazu einladen: sauber ist der Tarif Developer (nach Verbrauch, gpt-oss-120b 0.33/0.71 USD je Mio. Tokens, 3-6x billiger als Kimi). Ab 14.12.2026 hat Gratis nur 10/Min. und 100/Tag je Modell (Groq-Mail 02.12.). Zwei Nebenlehren: (1) eine Gruppen-Vorgabe, die einen Schlüssel überspringt, kann sich nie selbst widerlegen — Gegenprobe von aussen (Konten-Karte beim Start); (2) die Mutationsprobe schrieb zum zweiten Mal in eine ECHTE /tmp-Datei und ein späterer Test war grün, weil der Eintrag schon da war: jede neue Datei braucht von Anfang an eine Umlenkung (GROQ_TMP_DIR).


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
