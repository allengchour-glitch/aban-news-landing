// cj_specs_mutation.mjs — Mutationsprobe für cj_specs_test.mjs (05.12.2026, Skill messgeraet-zuerst).
// Je Schutzbedingung des Uhren-Datenblatts baut dieses Skript eine KOPIE von cj_specs.mjs an einem anderen Pfad, in der genau diese Bedingung
// ausgebaut ist, und verlangt, dass cj_specs_test.mjs dann ROT wird. Bleibt ein Test grün, schützt kein Fall diese Bedingung.
//   node automation/cj_specs_mutation.mjs            → «MUTATIONSPROBE: n von n erkannt» (Exit 0) oder die überlebenden Mutationen (Exit 1)
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = fs.readFileSync(path.join(HIER, 'cj_specs.mjs'), 'utf8');
const MUTATIONEN = [
  ['Längenmasse ohne Einheit bleiben stehen (Prüfung 16.12.)', "for(const k of ['Masse','Verpackungsmasse','Durchmesser','Länge','Breite','Höhe','Dicke']) EINHEIT_PFLICHT[k]=LAENGE_PFLICHT;", ""],
  ['«23CM» bleibt gross (Prüfung 16.12.)', ".replace(/(\\d)\\s*(CM|MM|M)(?![A-Za-z])/g,(_,d,e)=>d+e.toLowerCase())", ""],
  ['Gewicht: Einheit in Klammern «(KG)» wird übersehen', "\\(?\\s*(kg|g|gramm|grams?)\\b/gi;", "(kg|g|gramm|grams?)\\b/gi;"],
  ['Gewicht: Bauteil-Gewichte (Akku) zählen mit', "|max|batter|akku|chime|remote|fernbedien/i;", "|max/i;"],
  ['Gewicht: Abgleich mit dem Fliesstext fehlt', "&& gewichtBelegt(d)) rows.push(['Gewicht', gw]);", ") rows.push(['Gewicht', gw]);"],
  ['Gewicht: Gewichtsklasse «0-…» wird nicht erkannt', "if(b!=null && liste[0]===0) return false;", ";"],
  ['Gewicht: Verpackungszeilen zählen mit', "if(GW_FREMD.test(z)) continue;", ";"],
  ['Gewicht: Toleranz ±25 % fehlt', "lo>=a*0.75 && hi<=b*1.25", "lo>=a && hi<=b"],
  ['Gewicht: Variantenliste «25/36g» nur letzter Wert', "werte.push(b!=null?[liste[0],b]:[Math.min(...liste),Math.max(...liste)]);", "werte.push(b!=null?[liste[0],b]:[liste[liste.length-1],liste[liste.length-1]]);"],
  ['Kopfkategorie «Jewelry & Watches» zählt als Uhr', "if(teile.length>1) return /watch/i.test(teile.slice(1).join(' '));", "if(teile.length>1) return /watch/i.test(teile.join(' '));"],
  ['Produktname entscheidet auch MIT Kategorie', "return !teile.length && /\\bwatch(?:es)?\\b/i.test(String(d?.productNameEn||''));", "return /\\bwatch(?:es)?\\b/i.test(String(d?.productNameEn||''));"],
  ['Spannen-Prüfung der Masse fehlt', "||mm.some(x=>x<lo||x>hi)", ""],
  ['Einheit-Pflicht der Masse fehlt', "||!mm.length", ""],
  ['Dicke: Spanne 3–30 mm aufgeweitet', "'dial thickness':['Dicke',3,30]", "'dial thickness':['Dicke',0,9999]"],
  ['Armbandbreite: Schlüssel «(near the dial)» fehlt', "'width of alloy strap (near the dial)':['Armbandbreite',8,35], ", ""],
  ['Dicke: Schlüssel «case thickness» ohne Einheit-Pflicht erlaubt Zahl allein', "'case thickness':['Dicke',3,30]", "'case thickness':['Dicke',3,30], 'thickness':['Dicke',0,9999]"],
  ['«Wasserdicht: ja» bleibt neben der Tiefe', "out=out.filter(([k,v])=>!(k==='Wasserdicht'&&v==='ja'));", ";"],
  ['allgemeine Material-Zeile fällt schon beim Armband allein', "k==='Gehäusematerial')) out=out", "k==='Gehäusematerial'||k==='Armbandmaterial')) out=out"],
  ['allgemeine Material-Zeile bleibt neben dem Gehäusematerial', "if(uhr.some(([k])=>k==='Gehäusematerial')) out=out.filter(([k])=>k!=='Material');", ";"],
  ['Titelabgleich der Uhren-Materialien fehlt', "if(!materialWiderspruch(titelGetrennt, allMats)) for(const [k,v] of matRows) add(k,v);", "for(const [k,v] of matRows) add(k,v);"],
  ['Komposita («Edelstahlarmband») werden nicht getrennt', ".replace(/(Edelstahl|Leder|Silikon|Holz|Nylon|Gummi|Keramik|Kunststoff|Titan|Metall|Stahl)(?=[a-zäöü]{3,})/gi,'$1 ')", ""],
  ['halbe Packliste statt keine', "if(!de||n<1) return null;", "if(!de||n<1) continue;"],
  ['Packliste ohne Zahl wird erraten', "else { m=t.match(/^(.+?)\\s*[*x×]\\s*(\\d{1,2})\\s*(?:pcs?|pieces?|stk\\.?)?$/i); if(!m) return null; nom=m[1]; n=Number(m[2]); }", "else { m=t.match(/^(.+?)\\s*[*x×]\\s*(\\d{1,2})\\s*(?:pcs?|pieces?|stk\\.?)?$/i); if(!m){ nom=t; n=1; } else { nom=m[1]; n=Number(m[2]); } }"],
  ['Uhrglas: unbekannter Wert wird durchgereicht', "add('Uhrglas',UHR_GLAS[norm(v)])", "add('Uhrglas',UHR_GLAS[norm(v)]||v)"],
  ['Uhrwerk: unbekannter Wert wird durchgereicht', "add('Uhrwerk',uhrwerk(v))", "add('Uhrwerk',uhrwerk(v)||v)"],
  ['Wasserdichtigkeit: 30 m ohne Hinweis', "return n<=30 ?", "return n<=0 ?"],
  ['Wasserdichtigkeit: Tiefe 0 und 999 erlaubt', "if(n==null||n<=0||n>300) return null;", "if(n==null) return null;"],
  ['Material-Wörterbuch lässt Unbekanntes durch', "if(de.some(x=>!x)) return null;", "de=de.map((x,i)=>x||teile[i]);"],
  ['Zielgruppe «Für» auch bei Nicht-Uhren', "if(istUhr(d)){\n    const uhr=uhrZeilen(", "if(true){\n    const uhr=uhrZeilen("],
  ['Leerzeichen vor der Einheit fehlt', "MASSLABEL.has(k)?normMass(v):v", "v"],
  ['Reihenfolge nicht sortiert', ".sort((a,b)=>rang(a[0])-rang(b[0]))", ""],
  ['Upgrade: «Material» darf auch ohne Gehäusematerial verschwinden', "if(k==='Material' && neuKeys.has('Gehäusematerial')) continue;", "if(k==='Material') continue;"],
  ['Upgrade: «Wasserdicht: ja» darf auch ohne Tiefe verschwinden', "if(k==='Wasserdicht' && nv(v)==='ja' && neuKeys.has('Wasserdichtigkeit')) continue;", "if(k==='Wasserdicht') continue;"],
  ['Upgrade: Werte werden nicht verglichen', "const gleich=neu.find(([nk,nvv])=>nk===k && nv(nvv)===nv(v));", "const gleich=neu.find(([nk])=>nk===k);"],
  ['Upgrade: «nichts Neues» wird nicht erkannt', "if(!neu.some(([k])=>!altKeys.has(k))) return { ok:false, grund:'nichts Neues' };", ""],
  ['Block lesen: Zeilenumbrüche im gespeicherten Block', "/<li>\\s*<strong>([^<]*?)\\s*<\\/strong>\\s*([^<]*?)\\s*<\\/li>/g", "/<li><strong>([^<]*?)<\\/strong> ([^<]*?)<\\/li>/g"],
  ['Widerspruch «Waterproof: No» + 30M bleibt in der Tabelle', "if(out.some(([k,v])=>k==='Wasserdicht'&&v==='nein')) out=out.filter(([k])=>k!=='Wasserdichtigkeit');", ""],
  ['Zusammenführen: alte Zeilen gehen verloren', "return [...neu, ...alt.filter(([k,v])=>!neuKeys.has(k)&&!ersetzt(k,v))];", "return [...neu];"],
  ['Zusammenführen: verdrängte Zeilen bleiben doppelt', "return [...neu, ...alt.filter(([k,v])=>!neuKeys.has(k)&&!ersetzt(k,v))];", "return [...neu, ...alt.filter(([k])=>!neuKeys.has(k))];"],
  ['Zusammenführen: «Wasserdicht: nein» wird mitverdrängt', "(k==='Wasserdicht'&&String(v).toLowerCase().replace(/\\s+/g,'')==='ja'&&neuKeys.has('Wasserdichtigkeit'))", "(k==='Wasserdicht'&&neuKeys.has('Wasserdichtigkeit'))"],
  ['blockHtml: «<» wird nicht maskiert', "String(v).replace(/</g,'&lt;')", "String(v)"],
  ['Packliste: Folgezeile wird nicht gelesen', "if(!v){ let j=i+1; while(j<z.length && j<=i+3 && !z[j]) j++; if(j<z.length && z[j] && !KEY.test(z[j])){ v=z[j]; i=j; } }", ""],
  // 16.12.2026 Elektronik-Datenblatt
  ['Elektronik: Leerzeilen vor der Packliste nicht übersprungen', "while(j<z.length && j<=i+3 && !z[j]) j++; if(j<z.length && z[j] && !KEY.test(z[j]))", "if(j<z.length && z[j] && !KEY.test(z[j]))"],
  ['Elektronik: Flugzeit auch ohne Drohne', "if(art==='zeit-drohne'&&!drohne) continue;\n      if(label==='Flugzeit'&&!drohne) continue;", ""],
  ['Elektronik: Flugzeit ohne «Herstellerangabe»', "label==='Flugzeit' ? `${t} (Herstellerangabe)` : t", "t"],
  ['Elektronik: Reichweite ohne «Herstellerangabe»', "add(label, `${s} (${/interfer|obstruct|obstacle|open|unobstructed|barrier/i.test(klammer)?'ohne Hindernisse, ':''}Herstellerangabe)`);", "add(label, s);"],
  ['Elektronik: Flughöhe über 120 m erlaubt', "h.some(x=>x<=0||x>120)", "h.some(x=>x<=0)"],
  ['Elektronik: Akku ohne Einheit', "if(!/\\b(?:mAh|Wh|V)\\b/.test(s)||", "if("],
  ['Elektronik: Zeitwert ohne Einheit', "if(!/\\b(?:h|Min\\.|Tage|s)(?=\\s|$|[,;)])/.test(s)||!elOk(s)) return null;", "if(!elOk(s)) return null;"],
  ['Elektronik: Wortprüfung fehlt', "return w.every(x=>EL_WORT_OK.test(x.replace(/\\.$/,'')));", "return true;"],
  ['Elektronik: Anschluss-Wörterbuch lässt Unbekanntes durch', "const de=teile.map(t=>dict[t]); if(de.some(x=>x==null)) return null;", "const de=teile.map(t=>dict[t]||t);"],
  ['Elektronik: Auflösung rät', "else return null;\n  }\n  return out.length", "else out.push(t);\n  }\n  return out.length"],
  ['Elektronik: Freitext-Akku bei zwei mAh-Werten', "if(alle.length===1&&satz.length>=1", "if(satz.length>=1"],
  ['Elektronik: Packliste ohne Drohne bei Drohnen', "if(drohne && !out.some(x=>/× Drohne$/.test(x))) return null;", ""],
  ['Elektronik: Akku-Zahl je Variante ignoriert', "if(drohne && ctx.akkuVariiert && out.some(x=>/× (?:Akku|Lithium-Akku)$/.test(x))) return null;", ""],
  ['Elektronik: «battery» auch ohne Drohne', "de=PACK_DE[key] || (drohne ? PACK_DROHNE[key] : null)", "de=PACK_DE[key] || PACK_DROHNE[key]"],
  ['Elektronik: Schutzklasse auch bei Uhren', "if(uhr) continue;\n      const m=v.trim().match(/^(?:waterproof", "const m=v.trim().match(/^(?:waterproof"],
  ['Elektronik: Kapazität ohne mAh (Becher 500 ml)', "if(art==='kap'&&!mah.length&&!/\\bWh\\b/.test(s)) continue;", ""],
  ['Elektronik: doppelte Akkuzeile (Akku + Akku-Kapazität)', "const gleich=(a,b)=>a===b || (GRUPPE[a]", "const gleich=(a,b)=>a===b || (false&&GRUPPE[a]"],
  ['Lieferumfang: Titelabgleich fehlt', "&& packPasst(pack[1], titel)) rows.push(pack);", ") rows.push(pack);"],
  ['extractSpecs: Einheit-Pflicht fehlt', "if(EINHEIT_PFLICHT[MAP[key]] && !EINHEIT_PFLICHT[MAP[key]].test(val)) continue;", ""],
  ['Elektronik: Schlüssel mit Klammer/Komma nicht gelesen', "(?:[（(]([^)）]{1,70})[)）])?", ""],
];

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cj_specs_mut_'));
let erkannt = 0; const ueberlebt = [];
for (const [name, alt, neu] of MUTATIONEN) {
  const n = QUELLE.split(alt).length - 1;
  if (n !== 1) { ueberlebt.push(`${name}: Muster steht ${n}× in cj_specs.mjs (muss genau 1× stehen — Quelle und Probe laufen auseinander)`); continue; }
  const kopie = path.join(tmp, 'cj_specs_mut.mjs');
  fs.writeFileSync(kopie, QUELLE.replace(alt, () => neu));
  const r = spawnSync(process.execPath, [path.join(HIER, 'cj_specs_test.mjs')], { env: { ...process.env, SPECS: kopie }, encoding: 'utf8' });
  if (r.status !== 0) { erkannt++; console.log('  ✓ erkannt:', name); }
  else { ueberlebt.push(name + ' (Test blieb grün)'); console.log('  ✗ ÜBERLEBT:', name); }
}
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`MUTATIONSPROBE: ${erkannt} von ${MUTATIONEN.length} erkannt` + (ueberlebt.length ? ' — überlebt/fehlerhaft: ' + ueberlebt.join(' | ') : ''));
process.exit(ueberlebt.length ? 1 : 0);
