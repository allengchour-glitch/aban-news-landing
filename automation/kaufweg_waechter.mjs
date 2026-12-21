#!/usr/bin/env node
/**
 * Kaufweg-Wächter: Produkt → Warenkorb → Versand nach Zürich → Kasse im Live-Shop, ohne Browser (Logik: automation/lib/kaufweg.mjs).
 * Läuft täglich in Actions (.github/workflows/kaufweg-waechter.yml). Nur lesend am Shop; es entsteht höchstens ein anonymer Warenkorb, der geleert wird.
 *
 * Ausgang: Exit 0 = kein Fehler gefunden (auch wenn Schritte «nicht messbar» waren: eine Drosselung ist kein kaputter Shop)
 *          Exit 1 = mindestens ein klarer Fehler im Protokoll
 *
 * ENV (alles optional): BASEURL (https://luxestyle.ch) · KAUFWEG_PRODUKTE (Handles, Komma) · KAUFWEG_PFLICHT_ZAHLUNG (twint)
 *   KAUFWEG_VERSAND_MAX · KAUFWEG_PAUSE_MS · KAUFWEG_BASIS_MS · KAUFWEG_VERSUCHE (nur für Tests)
 */
import { lauf, nachricht } from './lib/kaufweg.mjs';

const liste = (s) => String(s || '').split(',').map((x) => x.trim()).filter(Boolean);
const zahl = (s) => (s === undefined || s === '' ? undefined : Number(s));

const erg = await lauf({
  basis: process.env.BASEURL || 'https://luxestyle.ch',
  handles: liste(process.env.KAUFWEG_PRODUKTE),
  pflichtZahlung: process.env.KAUFWEG_PFLICHT_ZAHLUNG ? liste(process.env.KAUFWEG_PFLICHT_ZAHLUNG) : undefined,
  versandMax: zahl(process.env.KAUFWEG_VERSAND_MAX),
  pauseMs: zahl(process.env.KAUFWEG_PAUSE_MS),
  basisMs: zahl(process.env.KAUFWEG_BASIS_MS),
  versuche: zahl(process.env.KAUFWEG_VERSUCHE),
});

const text = nachricht(erg);
console.log(text);
for (const s of erg.schritte) console.log(`  [${s.art}] ${s.name}${s.text ? ': ' + s.text : ''}`);

process.exit(erg.ok ? 0 : 1);
