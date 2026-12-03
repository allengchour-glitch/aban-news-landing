# Design-Skills: Herkunft und Hausregeln

Übernommen am 03.12.2026 auf Wunsch des Besitzers. Anlass war das TikTok von @aiagentgeorg: «3 kostenlose Design-Skills». Die Anleitung dazu: aiagentgeorg.de/anleitungen/webdesign-skills.

| Ordner | Quelle | Commit | Lizenz |
|---|---|---|---|
| `emil-design-eng/` | github.com/emilkowalski/skill (`skills/emil-design-eng`) | f2a50de | MIT |
| `impeccable/` | github.com/pbakaus/impeccable (`.claude/skills/impeccable`) | 6b1eed9 | Apache 2.0 |
| `design-taste-frontend/` | github.com/Leonxlnx/taste-skill (`skills/taste-skill`) | 952435f | MIT |

## Was bewusst NICHT übernommen ist
- **Skripte:** Impeccable `scripts/` (Launcher, Live-Browser) und Taste `scripts/` (gate.mjs u. a.) sind nicht dabei. Impeccable sagt selbst, dass es ohne Launcher weiterarbeitet («Launcher unavailable»): Es liest dann `PRODUCT.md` und `DESIGN.md` direkt.
- **Taste:** Der `Stop`-Hook aus dem Kopf der SKILL.md ist gestrichen. Er hätte nach jeder Antwort ein Node-Skript gestartet. Auch die 38 MB `assets/` und `library/` fehlen. Taste dient hier als Regelwerk; Verweise auf `assets/…` und `scripts/…` laufen ins Leere.
- **Installer:** `npx skills add …` wurde nicht benutzt. Die Texte sind gelesen und von Hand kopiert.

## Hausregeln gehen vor (bei Widerspruch gilt diese Liste)
1. **Recht:** Impressum, AGB und Datenschutz mit echter Adresse, UID und Kontakt bleiben. Taste-Regel 9 («keine Adresse, keine Registernummer») gilt hier nicht.
2. **Brand Voice:** Schweizer Hochdeutsch, «ss» statt «ß», du-Form auf abannews und im KI-Helfer, keine erfundenen Zahlen. Gilt auch für Texte, die Taste unter «copy» umschreiben will.
3. **Keine Fremdbilder ohne Lizenz.** Taste verlangt «licensed stand-in photographs»: nur aus eigenen Quellen (Shop-Fotos, Higgsfield-Erzeugnisse), nie fremde Marken.
4. **LuxeStyle:** Kasse, Preise und Produkttexte bleiben unberührt. Theme-Arbeit nur im MAIN-Theme mit Sicherung und Rücklesen (CLAUDE.md).
5. **Leistung:** Keine schweren Shader oder Szenen, die das Laden am Handy bremsen. Gemessen wird mit Playwright.
6. **Prüfen:** Vorher- und Nachher-Bilder bei 390 und 1440 px, `prefers-reduced-motion` beachten.
