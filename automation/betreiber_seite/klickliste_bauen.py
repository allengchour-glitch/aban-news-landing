#!/usr/bin/env python3
"""Baut die Betreiber-Klickliste (HTML-Seite) aus items.json. Aufruf: python3 klickliste_bauen.py items.json ausgabe.html

items.json = {"stand": "06.12.2026 11:30 UTC", "gruppen": [{"titel": "...", "hinweis": "...", "items": [ITEM, ...]}]}
ITEM = {id, titel, warum, dauer, art: "klick"|"entscheid"|"info" (info = nur lesen, ohne Haken, zählt nicht), liste: [..] (unnummerierte Punkte), schritte: [..], einfuege: [{label, text}], links: [{label, url}],
        vorschlag: "Text des Standardvorschlags" (nur bei entscheid), antworten: [{wert, label}] (nur bei entscheid), danach: "..."}
Inline-Auszeichnung in Texten: **fett**, `code`, [Text](https://link)
DYNAMISCHE KARTE: ein ITEM mit "dynamisch": "index" bekommt Titel, Text und Links aus dem db-Dokument index/heute
({datum, runde, titel, warum, links:[{label,url}], haken}); die Haken-ID ist das Feld «haken» (index_<datum> für die erste Runde des Tages,
index_<datum>_<n> für die n-te; tools/index_runde.py schreibt es), ohne Feld «index_<datum>» — jeder Tag und jede weitere Runde beginnt also ungehakt.
Die Sitzung schreibt das Dokument bei einer neuen Runde mit ArtifactData (Sammlung «index», doc_id «heute») — die Seite muss dafür NICHT neu
veröffentlicht werden (nur eine Änderung DIESER Vorlage braucht ein neues Veröffentlichen).
    python3 klickliste_bauen.py --selbsttest      Bau über eine Kopie an einem anderen Pfad + Haken-ID in Node nachgerechnet
    python3 klickliste_bauen.py --mutation        jede Schutzbedingung einzeln ausgebaut: der Selbsttest muss fallen
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

VORLAGE = r"""<title>Klickliste LuxeStyle</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap">
<style>
/* Layout: eine Spalte wie ein Laufzettel; Gruppen nach Dringlichkeit, Schritte innerhalb einer Karte als echte Reihenfolge. */
:root{
  --bg:#f4f6f8; --surface:#ffffff; --ink:#12171d; --muted:#586272; --line:#dde2e8; --accent:#c4161c; --accent-ink:#ffffff;
  --ok:#17744a; --ok-bg:#e4f3ea; --code-bg:#eef1f5; --focus:#1a56db;
  --font-body:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif; --font-head:'Space Grotesk','Inter',system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#0f1318; --surface:#171d25; --ink:#e9edf2; --muted:#9aa5b4; --line:#2a323d; --accent:#ff5a60; --accent-ink:#1a0506;
  --ok:#5fd3a0; --ok-bg:#12281f; --code-bg:#1e2630; --focus:#7aa7ff; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#0f1318; --surface:#171d25; --ink:#e9edf2; --muted:#9aa5b4; --line:#2a323d; --accent:#ff5a60; --accent-ink:#1a0506;
  --ok:#5fd3a0; --ok-bg:#12281f; --code-bg:#1e2630; --focus:#7aa7ff; color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--font-body);font-size:16px;line-height:1.55;
  padding-block:20px 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.wrap{max-width:720px;margin:0 auto}
h1{font-family:var(--font-head);font-size:1.7rem;line-height:1.15;margin:0 0 6px;text-wrap:balance}
.stand{color:var(--muted);font-size:.9rem;margin:0 0 14px}
.fortschritt{display:flex;align-items:center;gap:12px;margin:0 0 6px}
.balken{flex:1;height:8px;background:var(--line);border-radius:4px;overflow:hidden}
.balken>i{display:block;height:100%;width:0;background:var(--ok);transition:width .3s}
.fortschritt b{font-variant-numeric:tabular-nums;font-size:.95rem;white-space:nowrap}
.intro{color:var(--muted);font-size:.95rem;margin:10px 0 0}
.gruppe{margin-top:30px}
.gruppe>h2{font-family:var(--font-head);font-size:1.15rem;margin:0 0 2px}
.gruppe>p{margin:0 0 12px;color:var(--muted);font-size:.92rem}
.karte{background:var(--surface);border:1px solid var(--line);border-radius:6px;margin:0 0 10px}
.karte[open]{border-color:var(--muted)}
.karte>summary{list-style:none;cursor:pointer;padding:14px 14px;display:flex;gap:12px;align-items:flex-start;min-width:0}
.karte>summary::-webkit-details-marker{display:none}
.punkt{flex:none;width:22px;height:22px;border-radius:50%;border:2px solid var(--line);margin-top:2px;display:grid;place-items:center;font-size:.8rem;line-height:1}
.karte.fertig .punkt{background:var(--ok);border-color:var(--ok);color:#fff}
.punkt.info{border-color:var(--muted);color:var(--muted);font-weight:600;font-size:.85rem}
.kopf{min-width:0;flex:1}
.kopf strong{display:block;font-weight:600;overflow-wrap:anywhere}
.kopf small{display:block;color:var(--muted);font-size:.85rem;margin-top:2px}
.karte.fertig .kopf strong{text-decoration:line-through;text-decoration-color:var(--muted);color:var(--muted)}
.inhalt{padding:2px 14px 16px 48px;min-width:0}
.inhalt p{margin:0 0 10px}
.inhalt h3{font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:16px 0 6px;font-weight:600}
ol.schritte{margin:0 0 6px;padding-left:20px}
ul.liste{margin:0 0 10px;padding-left:20px}
ul.liste li{margin:0 0 6px}
ol.schritte li{margin:0 0 8px;padding-left:2px}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.88em;background:var(--code-bg);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
a{color:var(--focus);overflow-wrap:anywhere}
.kopier{margin:8px 0 12px;border:1px solid var(--line);border-radius:6px;background:var(--code-bg);min-width:0}
.kopier>div{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 8px;border-bottom:1px solid var(--line);font-size:.82rem;color:var(--muted)}
.kopier pre{margin:0;padding:10px 10px;overflow-x:auto;max-height:260px;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.82rem;line-height:1.45;white-space:pre}
button{font:inherit;font-weight:500;border-radius:6px;border:1px solid var(--line);background:var(--surface);color:var(--ink);padding:8px 12px;cursor:pointer;min-height:40px}
button:hover{border-color:var(--muted)}
button:focus-visible,summary:focus-visible,a:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
button.haupt{background:var(--ink);color:var(--bg);border-color:var(--ink)}
button.gewaehlt{background:var(--ok-bg);border-color:var(--ok);color:var(--ok)}
.antworten{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.vorschlag{border-left:3px solid var(--accent);padding:2px 0 2px 12px;margin:8px 0 10px}
.fuss{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px}
.status{color:var(--muted);font-size:.85rem}
.notiz{width:100%;font:inherit;border:1px solid var(--line);border-radius:6px;padding:8px 10px;background:var(--surface);color:var(--ink);min-height:40px}
.fehler{background:var(--code-bg);border-radius:6px;padding:8px 10px;margin:12px 0;color:var(--muted);font-size:.9rem}
@media (max-width:480px){.inhalt{padding-left:14px}}
@media (prefers-reduced-motion:reduce){.balken>i{transition:none}}
</style>
<div class="wrap">
  <h1>Klickliste LuxeStyle</h1>
  <p class="stand" id="stand"></p>
  <div class="fortschritt"><div class="balken"><i id="balken"></i></div><b id="zaehler">0 von 0</b></div>
  <p class="intro">Nur was du selbst tun musst. Der oberste offene Punkt ist schon aufgeklappt: Schritte machen, «Erledigt» tippen, der nächste öffnet sich.</p>
  <div class="fehler" id="dbhinweis" hidden></div>
  <div id="liste"></div>
</div>
<script type="application/json" id="daten">__DATEN__</script>
<script>
(function(){
  var D = JSON.parse(document.getElementById('daten').textContent);
  var zustand = {};      // id -> {done, antwort, notiz, at}
  var dbRef = null, lokal = false, dbEin = false, indexDoc = null;
  var offen = {};        // geöffnete Karten merken
  document.getElementById('stand').textContent = 'Stand ' + D.stand;

  // ---- Inline-Auszeichnung ohne innerHTML ----
  function inline(text){
    var frag = document.createDocumentFragment();
    var re = /\*\*([^*]+)\*\*|`([^`]+)`|\[([^\]]+)\]\((https:\/\/[^)\s]+)\)/g, last = 0, m;
    while((m = re.exec(text))){
      if(m.index > last) frag.appendChild(document.createTextNode(text.slice(last, m.index)));
      if(m[1] !== undefined){ var b = document.createElement('strong'); b.textContent = m[1]; frag.appendChild(b); }
      else if(m[2] !== undefined){ var c = document.createElement('code'); c.textContent = m[2]; frag.appendChild(c); }
      else { var a = document.createElement('a'); a.href = m[4]; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = m[3]; frag.appendChild(a); }
      last = re.lastIndex;
    }
    if(last < text.length) frag.appendChild(document.createTextNode(text.slice(last)));
    return frag;
  }
  function el(tag, cls, text){ var e = document.createElement(tag); if(cls) e.className = cls; if(text !== undefined) e.textContent = text; return e; }

  // ---- Kopieren ----
  function kopieren(text, knopf){
    function fertig(ok){ var alt = knopf.textContent; knopf.textContent = ok ? 'Kopiert' : 'Markiert: jetzt lang drücken'; setTimeout(function(){ knopf.textContent = alt; }, 1800); }
    var pre = knopf.closest('.kopier').querySelector('pre');
    function markieren(){ try{ var r = document.createRange(); r.selectNodeContents(pre); var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); }catch(e){} fertig(false); }
    try{ navigator.clipboard.writeText(text).then(function(){ fertig(true); }, markieren); }catch(e){ markieren(); }
  }

  // ---- Speicher: db (gemeinsam, ich lese mit) oder lokal ----
  function speichern(id, teil){
    var alt = zustand[id] || {};
    if(teil && teil.done === true) offen[id] = false;
    var neu = {}; for(var k in alt) neu[k] = alt[k]; for(var k2 in teil) neu[k2] = teil[k2];
    neu.at = new Date().toISOString();
    zustand[id] = neu; zeichnen();
    if(dbRef){
      dbRef.doc('klick/' + id).set(neu).catch(function(e){ hinweis('Speichern nicht möglich (' + (e && e.code || 'Fehler') + '). Der Haken gilt nur auf diesem Gerät.'); lokalSpeichern(); });
    } else { lokalSpeichern(); }
  }
  function lokalSpeichern(){ try{ localStorage.setItem('klickliste', JSON.stringify(zustand)); }catch(e){} }
  function hinweis(t){ var h = document.getElementById('dbhinweis'); h.textContent = t; h.hidden = !t; }

  // ---- Zeichnen ----
  // Haken-ID der Index-Karte: das Feld «haken» des Dokuments (index_<datum> für die erste Runde des Tages, index_<datum>_<n> für die n-te —
  // tools/index_runde.py), sonst wie bis 21.12. «index_<datum>». Jede Runde hat so ihren eigenen Haken: ein Haken der ersten Runde lässt die
  // Karte der zweiten nicht schon «fertig» erscheinen. Ein Haken eines anderen Tages oder eine fremde Form zählt nicht.
  function hakenId(doc, datum){
    var h = doc && doc.haken;
    if(typeof h === 'string' && /^index_\d{4}-\d{2}-\d{2}(_\d{1,2})?$/.test(h) && (h === 'index_' + datum || h.indexOf('index_' + datum + '_') === 0)) return h;
    return 'index_' + datum;
  }
  // Die Index-Runde erscheint als Klickfolge, sobald Datum und Links verfügbar sind.
  function wirksam(it){
    if(it.dynamisch !== 'index') return it;
    var datum = indexDoc && indexDoc.datum;
    var links = indexDoc && Array.isArray(indexDoc.links) ? indexDoc.links.filter(function(l){
      return l && typeof l.label === 'string' && l.label.trim() &&
        typeof l.url === 'string' && /^https:\/\/[^)\s]+$/.test(l.url);
    }) : [];
    if(typeof datum !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(datum) || !links.length){
      return {
        id: it.id,
        art: 'info',
        titel: 'Google-Index: Linkliste fehlt',
        warum: 'Sobald die nächste Index-Runde bereitsteht, erscheinen hier die Links für diese Runde.'
      };
    }
    var c = {}; for(var k in it) c[k] = it[k];
    c.id = hakenId(indexDoc, datum);
    c.titel = indexDoc.titel || 'Google-Index: Seiten beantragen';
    c.warum = 'Linkliste vom ' + datum.split('-').reverse().join('.') + '. ' + (indexDoc.warum || '');
    c.links = links;
    c.schritte = [
      'Jeden aufgeführten Link öffnen, «Indexierung beantragen» antippen und den Test abwarten.',
      'Bei «Kontingent überschritten» aufhören. Die restlichen Seiten bleiben offen.'
    ];
    c.danach = 'Ich prüfe den Google-Status der verlinkten Seiten.';
    return c;
  }
  function alleItems(){ var l = []; D.gruppen.forEach(function(g){ g.items.forEach(function(i){ l.push(i); }); }); return l; }
  function zeichnen(){
    var liste = document.getElementById('liste');
    var scrollY = window.scrollY;
    liste.textContent = '';
    var fertig = 0, gesamt = 0, ersteOffen = null;
    D.gruppen.forEach(function(g){
      var sec = el('section', 'gruppe');
      sec.appendChild(el('h2', '', g.titel));
      if(g.hinweis) sec.appendChild(el('p', '', g.hinweis));
      g.items.forEach(function(it0){
        var it = wirksam(it0);
        var info = it.art === 'info';
        if(!info) gesamt++;
        var z = info ? {} : (zustand[it.id] || {});
        if(z.done && !info) fertig++;
        var istErste = !ersteOffen && !info && !z.done;
        if(istErste) ersteOffen = it.id;
        var d = el('details', 'karte' + (z.done ? ' fertig' : ''));
        d.dataset.id = it.id;
        if(offen[it.id] === undefined ? istErste : offen[it.id]) d.open = true;
        d.addEventListener('toggle', function(){ offen[it.id] = d.open; });
        var s = el('summary');
        var punkt = el('span', info ? 'punkt info' : 'punkt', info ? 'i' : (z.done ? '✓' : '')); s.appendChild(punkt);
        var kopf = el('span', 'kopf'); kopf.appendChild(el('strong', '', it.titel));
        var meta = [];
        if(it.dauer) meta.push('ca. ' + it.dauer);
        meta.push(info ? 'zur Info' : (it.art === 'entscheid' ? 'Entscheid' : 'Klickfolge'));
        if(z.done && z.antwort) meta.push('Antwort: ' + z.antwort);
        kopf.appendChild(el('small', '', meta.join(' · '))); s.appendChild(kopf); d.appendChild(s);
        var inh = el('div', 'inhalt');
        if(it.warum){ var p = el('p'); p.appendChild(inline(it.warum)); inh.appendChild(p); }
        if(it.liste && it.liste.length){ var ul0 = el('ul', 'liste'); it.liste.forEach(function(t){ var li0 = el('li'); li0.appendChild(inline(t)); ul0.appendChild(li0); }); inh.appendChild(ul0); }
        if(it.vorschlag){ var v = el('div', 'vorschlag'); var vp = el('p'); vp.appendChild(inline('**Mein Vorschlag:** ' + it.vorschlag)); v.appendChild(vp); inh.appendChild(v); }
        if(it.schritte && it.schritte.length){
          inh.appendChild(el('h3', '', 'Schritte'));
          var ol = el('ol', 'schritte');
          it.schritte.forEach(function(t){ var li = el('li'); li.appendChild(inline(t)); ol.appendChild(li); });
          inh.appendChild(ol);
        }
        (it.einfuege || []).forEach(function(blk){
          var k = el('div', 'kopier'); var kk = el('div'); kk.appendChild(el('span', '', blk.label || 'Zum Kopieren'));
          var kb = el('button', '', 'Kopieren'); kb.type = 'button'; kb.addEventListener('click', function(){ kopieren(blk.text, kb); }); kk.appendChild(kb);
          k.appendChild(kk); k.appendChild(el('pre', '', blk.text)); inh.appendChild(k);
        });
        if(it.links && it.links.length){
          inh.appendChild(el('h3', '', 'Links'));
          var ul = el('p'); it.links.forEach(function(l, ix){ if(ix) ul.appendChild(document.createTextNode(' · ')); ul.appendChild(inline('[' + l.label + '](' + l.url + ')')); }); inh.appendChild(ul);
        }
        if(it.art === 'entscheid' && it.antworten){
          inh.appendChild(el('h3', '', 'Deine Antwort'));
          var aw = el('div', 'antworten');
          it.antworten.forEach(function(a){
            var b = el('button', z.antwort === a.wert ? 'gewaehlt' : '', a.label); b.type = 'button';
            b.addEventListener('click', function(){ speichern(it.id, {antwort: a.wert, done: true}); });
            aw.appendChild(b);
          });
          inh.appendChild(aw);
        }
        if(it.danach){ inh.appendChild(el('h3', '', 'Danach prüfe ich')); var dp = el('p'); dp.appendChild(inline(it.danach)); inh.appendChild(dp); }
        var fuss = el('div', 'fuss');
        if(info){ /* Info-Karte: kein Haken */ }
        else if(it.art !== 'entscheid'){
          var hb = el('button', z.done ? '' : 'haupt', z.done ? 'Wieder öffnen' : 'Erledigt'); hb.type = 'button';
          hb.addEventListener('click', function(){ speichern(it.id, {done: !z.done}); });
          fuss.appendChild(hb);
        } else if(z.done){
          var rb = el('button', '', 'Antwort zurücknehmen'); rb.type = 'button';
          rb.addEventListener('click', function(){ speichern(it.id, {done: false, antwort: ''}); }); fuss.appendChild(rb);
        }
        if(z.at) fuss.appendChild(el('span', 'status', 'zuletzt ' + new Date(z.at).toLocaleString('de-CH', {day:'2-digit', month:'2-digit', hour:'2-digit', minute:'2-digit'})));
        inh.appendChild(fuss);
        d.appendChild(inh); sec.appendChild(d);
      });
      liste.appendChild(sec);
    });
    document.getElementById('zaehler').textContent = fertig + ' von ' + gesamt;
    document.getElementById('balken').style.width = (gesamt ? Math.round(100 * fertig / gesamt) : 0) + '%';
    window.scrollTo(0, scrollY);
  }

  // ---- Start: erst lokal zeichnen, dann db dazuschalten ----
  try{ var l = JSON.parse(localStorage.getItem('klickliste') || '{}'); if(l && typeof l === 'object') zustand = l; }catch(e){}
  zeichnen();
  if(window.claude && window.claude.use){
    var timer = setTimeout(function(){ if(!dbEin) hinweis('Gemeinsamer Speicher antwortet nicht. Haken gelten vorerst nur auf diesem Gerät.'); }, 10000);
    window.claude.use('db').then(function(db){
      if(!db){ clearTimeout(timer); hinweis('Gemeinsamer Speicher nicht verfügbar. Haken gelten nur auf diesem Gerät.'); return; }
      dbRef = db;
      db.collection('index').onSnapshot(function(snap){
        var neu = null; snap.docs.forEach(function(dd){ if(dd.id === 'heute') neu = dd.data(); });
        indexDoc = neu; zeichnen();
      }, function(){ indexDoc = null; zeichnen(); });
      db.collection('klick').onSnapshot(function(snap){
        dbEin = true; clearTimeout(timer); hinweis('');
        var neu = {};
        snap.docs.forEach(function(dd){ neu[dd.id] = dd.data(); });
        // lokale Haken, die noch nicht in der db stehen, nicht verlieren
        for(var k in zustand){ if(!neu[k] && zustand[k] && (zustand[k].done || zustand[k].antwort)){ neu[k] = zustand[k]; db.doc('klick/' + k).set(zustand[k]).catch(function(){}); } }
        zustand = neu; zeichnen();
      }, function(e){ clearTimeout(timer); hinweis('Gemeinsamer Speicher nicht erreichbar (' + (e && e.code || 'Fehler') + '). Haken gelten nur auf diesem Gerät.'); });
    }, function(){ clearTimeout(timer); hinweis('Gemeinsamer Speicher nicht verfügbar. Haken gelten nur auf diesem Gerät.'); });
  } else { hinweis('Gemeinsamer Speicher nicht verfügbar. Haken gelten nur auf diesem Gerät.'); }
})();
</script>
"""


def main():
    if sys.argv[1:] == ["--selbsttest"]:
        return selbsttest()
    if sys.argv[1:] == ["--mutation"]:
        return mutation()
    quelle, ziel = sys.argv[1], sys.argv[2]
    daten = json.load(open(quelle, encoding="utf-8"))
    # Wächter (19.12.2026): ohne dynamische Index-Karte sieht der Betreiber keine Index-Links («sehe kein index»).
    if not any(i.get("dynamisch") == "index" for g in daten["gruppen"] for i in g["items"]):
        sys.exit("FEHLER: items.json hat keine Karte mit \"dynamisch\": \"index\" — die Index-Links wären unsichtbar")
    roh = json.dumps(daten, ensure_ascii=False).replace("<", "\\u003c")
    open(ziel, "w", encoding="utf-8").write(VORLAGE.replace("__DATEN__", roh))
    n = sum(len(g["items"]) for g in daten["gruppen"])
    print("ok", ziel, n, "Punkte,", len(roh), "Zeichen Daten")


# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

NODE = shutil.which("node") or "/opt/node22/bin/node"
ITEMS_TEST = {"stand": "21.12.2026", "gruppen": [{"titel": "Jetzt", "items": [{"id": "index_heute", "titel": "Index", "dynamisch": "index", "schritte": ["x"]}]}]}
# Haken-ID der Index-Karte je Seiten-Dokument (Datum der Liste 2026-12-21): erste Runde «index_<datum>», weitere Runden ihr Feld «haken» (tools/index_runde.py)
HAKEN_FAELLE = [
    ("Dokument ohne Feld haken (bis 21.12.) → index_<datum>", {}, "index_2026-12-21"),
    ("erste Runde → index_<datum>", {"haken": "index_2026-12-21"}, "index_2026-12-21"),
    ("zweite Runde → eigener Haken index_<datum>_2", {"haken": "index_2026-12-21_2"}, "index_2026-12-21_2"),
    ("zwölfte Runde → index_<datum>_12", {"haken": "index_2026-12-21_12"}, "index_2026-12-21_12"),
    ("Haken eines anderen Tages zählt nicht", {"haken": "index_2026-12-20_2"}, "index_2026-12-21"),
    ("fremde Form zählt nicht (Karte eines anderen Punkts)", {"haken": "meta_test"}, "index_2026-12-21"),
    ("Form mit leerer Nummer zählt nicht", {"haken": "index_2026-12-21_"}, "index_2026-12-21"),
    ("Form mit Buchstaben statt Nummer zählt nicht", {"haken": "index_2026-12-21_x"}, "index_2026-12-21"),
    ("Anhang hinter der Nummer zählt nicht", {"haken": "index_2026-12-21_2_x"}, "index_2026-12-21"),
    ("haken keine Zeichenkette zählt nicht", {"haken": 2}, "index_2026-12-21"),
]


def selbsttest():
    """Baut die Seite über eine KOPIE dieses Werkzeugs an einem anderen Pfad (Kindprozess, Wegwerf-Ordner), zieht die Funktion hakenId aus dem
    fertigen HTML und rechnet die Fälle in Node nach. Kein Netz; im Repo wird nichts gelesen und nichts geschrieben."""
    fehler, n = [], [0]

    def pruefe(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append("FEHLER %s: %r ≠ %r" % (name, ist, soll))

    with tempfile.TemporaryDirectory(prefix="klickliste_test_") as t:
        kopie = os.path.join(t, "anderer_pfad", "klickliste_bauen.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        items, html = os.path.join(t, "items.json"), os.path.join(t, "seite.html")
        with open(items, "w", encoding="utf-8") as f:
            json.dump(ITEMS_TEST, f, ensure_ascii=False)
        p = subprocess.run([sys.executable, kopie, items, html], capture_output=True, text=True, timeout=60)
        pruefe("Bau: Exit 0, Seite liegt da", (p.returncode, os.path.exists(html)), (0, True))
        seite = open(html, encoding="utf-8").read() if os.path.exists(html) else ""
        m = re.search(r"\n  function hakenId\(doc, datum\)\{.*?\n  \}\n", seite, re.S)
        pruefe("die Seite enthält die Funktion hakenId(doc, datum)", bool(m), True)
        pruefe("die Index-Karte nimmt ihre Haken-ID aus hakenId", "c.id = hakenId(indexDoc, datum);" in seite, True)
        if m:
            js = m.group(0) + "\nconst faelle = %s;\nconsole.log(JSON.stringify(faelle.map(f => hakenId(f[1], '2026-12-21'))));\n" % json.dumps(HAKEN_FAELLE, ensure_ascii=False)
            r = subprocess.run([NODE, "-e", js], capture_output=True, text=True, timeout=60)
            try:
                ist = json.loads(r.stdout)
            except ValueError:
                ist = ["(Node: %s)" % (r.stderr.strip()[:200] or "keine Ausgabe")] * len(HAKEN_FAELLE)
            for (name, _doc, soll), wert in zip(HAKEN_FAELLE, ist):
                pruefe("hakenId: " + name, wert, soll)
        ohne = os.path.join(t, "ohne.json")
        with open(ohne, "w", encoding="utf-8") as f:
            json.dump({"stand": "x", "gruppen": [{"titel": "Jetzt", "items": [{"id": "a", "titel": "A"}]}]}, f)
        p = subprocess.run([sys.executable, kopie, ohne, os.path.join(t, "ohne.html")], capture_output=True, text=True, timeout=60)
        pruefe("Wächter: ohne dynamische Index-Karte → Abbruch, keine Seite", (p.returncode != 0, "dynamisch" in p.stderr, os.path.exists(os.path.join(t, "ohne.html"))), (True, True, False))
    if fehler:
        print("\n".join(fehler))
    print("%s (klickliste_bauen, %d Prüfungen)" % ("SELBSTTEST OK" if not fehler else "SELBSTTEST FEHLER", n[0]))
    return 0 if not fehler else 1


MARKE = "\n# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE"
MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode über der Marke stehen
    ("ein Haken je Tag (Feld haken wird übergangen)", "    c.id = hakenId(indexDoc, datum);\n", "    c.id = 'index_' + datum;\n"),
    ("Haken eines anderen Tages zählt", "&& (h === 'index_' + datum || h.indexOf('index_' + datum + '_') === 0)) return h;", ") return h;"),
    ("jede Form zählt (kein Muster)", "if(typeof h === 'string' && /^index_\\d{4}-\\d{2}-\\d{2}(_\\d{1,2})?$/.test(h) &&", "if(typeof h === 'string' &&"),
    ("Muster ohne Ende-Anker (Anhang hinter der Nummer zählt)", "(_\\d{1,2})?$/.test(h)", "(_\\d{1,2})?/.test(h)"),
    ("Wächter: Seite ohne dynamische Index-Karte wird gebaut", '    if not any(i.get("dynamisch") == "index" for g in daten["gruppen"] for i in g["items"]):', "    if False:"),
]


def mutation():
    """Je Eintrag eine Kopie an einem anderen Pfad mit EINER ausgebauten Schutzbedingung; ihr Selbsttest muss fallen. Schreibt nur in einen Wegwerf-Ordner."""
    if os.environ.get("KLICKLISTE_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if quelle.count(MARKE) != 1:
        print("MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei")
        return 1
    programm, rest = quelle.split(MARKE)
    env = dict(os.environ, KLICKLISTE_MUTATION="1")
    erkannt, ueber = 0, []
    with tempfile.TemporaryDirectory(prefix="klickliste_mut_") as td:
        def selbsttest_von(name, text):
            pfad = os.path.join(td, name, "klickliste_bauen.py")
            os.makedirs(os.path.dirname(pfad))
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(text)
            return subprocess.run([sys.executable, pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=300).returncode
        if selbsttest_von("kontrolle", quelle) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for i, (name, alt, neu) in enumerate(MUTATIONEN, 1):
            if programm.count(alt) != 1:
                ueber.append("%s: Muster steht %d× im Programmcode (muss genau 1× stehen)" % (name, programm.count(alt)))
                continue
            if selbsttest_von("mutant_%02d" % i, programm.replace(alt, neu) + MARKE + rest) != 0:
                erkannt += 1
                print("  ✓ erkannt: %s" % name)
            else:
                ueber.append("%s (Selbsttest blieb grün)" % name)
                print("  ✗ ÜBERLEBT: %s" % name)
    print("MUTATIONSPROBE: %d von %d erkannt · unveränderte Kopie an anderem Pfad grün" % (erkannt, len(MUTATIONEN)))
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    sys.exit(main())
