---
tags: [erledigt, github]
quelle: CLAUDE.md
gelernt: 2026-08-30
---
# Das GitHub-Konto ist als Spam markiert

**ERLEDIGT — Gegenmessung 06.12.: Search-API ohne «spammy»-Fehler, Actions laufen.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC mit `gh api` (REST, authentifiziert): `search/repositories?q=user:allengchour-glitch` → total_count 3, incomplete_results false; `search/issues?q=repo:allengchour-glitch/aban-news-landing+is:pr+is:merged` → total_count 3'262; beide ohne «Validation Failed: User flagged as spammy». Die drei Folgen von unten:

1. «Actions has been disabled for this user» — weg: Actions laufen (1'102 Schedule-Läufe, neuester 06.12. 22:46 UTC, siehe [[Actions-Sperre]]).
2. Harte API-Rate-Limits — keine Drosselung sichtbar: `gh api rate_limit` zeigt core 15'000/h (14'984 frei) und search 30/min (30 frei).
3. Repo und Profil 404 für alle ausser dem Besitzer — aus der Cloud nicht messbar (der Agent-Proxy liefert selbst 403/404, siehe unten). Indiz, kein Beweis: der Live-Deploy läuft wieder ([[Live-Deploy]]); für den Besitzer steht das Repo auf `visibility: public`, nicht archiviert, nicht deaktiviert (letzter Push 07.12. 00:00 UTC).

Kein Blocker mehr, weil die messbaren Folgen verschwunden sind. Ob der Einspruch bei support.github.com gestellt wurde oder die Markierung von selbst fiel, ist nicht belegt.

## Stand 30.08.2026 (Historie — überholt)

GitHubs eigene Meldung aus der Search-API: `Validation Failed: User flagged as spammy`.

Damit ist belegt, dass drei Dinge, die monatelang als getrennte Rätsel im Gedächtnis standen,
**ein** Problem sind:

1. „Actions has been disabled for this user" — siehe [[Actions-Sperre]]
2. die harten API-Rate-Limits
3. dass Repo **und** Benutzerprofil für alle ausser dem Besitzer **404** liefern

Markierte Konten werden öffentlich unsichtbar geschaltet. Das Repo ist weiterhin als *public*
angelegt und existiert.

## Konsequenzen für jede Session

- **Ein 404 auf dieses Repo ist kein Beweis, dass es fehlt.** Erst anmelden, dann urteilen.
  Authentifizierter REST-Zugriff funktioniert vollständig (`list_branches`, `pull_request_read`,
  `push`, `merge_pull_request`). Benutzer existiert, ID 284760098.
- **Nur GraphQL ist gedrosselt.** Draft-PR auf „ready for review" setzen klemmt deshalb. Dann
  weiterarbeiten, Commits sammeln sich im selben PR, später ein Merge. Nicht hämmern.
- Ein zweiter PR für dasselbe head nach base geht nicht.
- **Ein anonymer Gegentest aus der Cloud-Session ist wertlos** — der Agent-Proxy liefert selbst
  403/404.
- PC- und Terminal-Claude brauchen `gh auth login`, danach klonen und pushen sie normal.

## Nur der User kann das lösen

Einspruch bei **support.github.com/contact**, Konto-Wiederherstellung beantragen
(„account flagged as spam, request reinstatement"). Es löst sich nicht von selbst.

Verwandt: [[Live-Deploy]] · [[Actions-Sperre]] · [[Stale-Ref-Falle]]
