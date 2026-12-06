#!/usr/bin/env node
// ki_da.mjs — gibt es IRGENDEINE Text-KI? Exit 0 = ja, 1 = nein, 2 = Fehler (06.12.2026, Gegenlesung KI-ZAEHLUNGEN-UNEINIG).
// EINE Zählung für Aufseher (lib/ki_da.sh), Queue-Runner (cj_queue_runner.sh) und Importer (cj_category_fill.mjs: dort direkt textKiDa()): sie fragt die Textkette selbst (groq_text.mjs).
//   node automation/ki_da.mjs; echo $?
try { const { textKiDa } = await import('./groq_text.mjs'); process.exit(textKiDa() ? 0 : 1); }
catch (e) { console.error('ki_da.mjs: ' + String(e?.message || e).slice(0, 120)); process.exit(2); }
