---
tags: [falle, teuer-gelernt]
quelle: Session 01.12.2026 «übernimm du groq»
gelernt: 2026-12-01
---
# Queue-Poster ohne juryVorrang verhungern still, wenn alle Bild-Jurys leer sind

metricool_tiktok_post.mjs (TikTok+YouTube) kannte juryVorrang() nicht, meta_reel_post.mjs hatte es seit 05.10. Folge: Ein Reel OHNE Urteil an der Spitze von reels_seed.csv blockierte den Kanal 15:00-21:50 UTC («Kandidat uebersprungen»), obwohl ein Reel mit Note 8.83 im Jury-Cache lag. Regel: jeder Queue-Poster, der die Jury ruft, braucht juryVorrang(reihe, urlFn); Generator-Poster (Karussell, Pin) bauen ihren Kandidaten frisch und brauchen ihn nicht. Zweite Lehre: Eine Claude-Sitzung kann die Bild-Jury ersetzen (automation/jury_sitzung.py, Urteil modell=sitzung im selben Cache, im Grenzband gueltig), ehrlich benotet, solange die Sitzung lebt; Dauerloesung bleibt Gemini/OpenAI aufladen. Gegenprobe: YouTube-Short 21:55 UTC mit Sitzungsurteil geplant (Metricool 450142962).


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
