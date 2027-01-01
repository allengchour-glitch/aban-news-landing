import { urteil, zaehlen, schwelleErreicht, VERIFIZIERT, SCHWELLE } from './lib.mjs';

let n = 0;
let fehler = 0;
function p(name, ist, soll) {
  n += 1;
  const a = JSON.stringify(ist);
  const b = JSON.stringify(soll);
  if (a !== b) {
    fehler += 1;
    console.log(`FEHLER ${name}: ${a} statt ${b}`);
  }
}

// --- urteil(): die sechs verifizierten Werte
p('confirmed-buyer ist echt', urteil({ verified: 'confirmed-buyer', source: 'web' }), 'echt');
p('buyer ist echt', urteil({ verified: 'buyer', source: 'web' }), 'echt');
p('verified-purchase ist echt', urteil({ verified: 'verified-purchase', source: 'web' }), 'echt');
p('semi-verified-purchase ist echt', urteil({ verified: 'semi-verified-purchase', source: 'web' }), 'echt');
p('customer-account ist echt', urteil({ verified: 'customer-account', source: 'web' }), 'echt');

// --- admin zaehlt getrennt: verifiziert bei Judge.me, aber kein Kaeufernachweis
p('admin ist von-hand, nicht echt', urteil({ verified: 'admin', source: 'web' }), 'von-hand');

// --- die drei nicht verifizierten Werte
p('nothing', urteil({ verified: 'nothing', source: 'web' }), 'unbestaetigt');
p('not-yet', urteil({ verified: 'not-yet', source: 'web' }), 'unbestaetigt');
p('unconfirmed-buyer', urteil({ verified: 'unconfirmed-buyer', source: 'web' }), 'unbestaetigt');

// --- Herkunft geht vor: eingespielt bleibt eingespielt, auch mit gutem verified-Wert
p('import mit buyer ist eingespielt', urteil({ verified: 'buyer', source: 'import' }), 'eingespielt');
p('api mit confirmed-buyer ist eingespielt', urteil({ verified: 'confirmed-buyer', source: 'api' }), 'eingespielt');
p('import mit nothing ist eingespielt', urteil({ verified: 'nothing', source: 'import' }), 'eingespielt');
p('import mit admin ist eingespielt', urteil({ verified: 'admin', source: 'import' }), 'eingespielt');

// --- Gross- und Kleinschreibung, Leerzeichen
p('Grossschreibung', urteil({ verified: 'BUYER', source: 'WEB' }), 'echt');
p('Leerzeichen', urteil({ verified: ' buyer ', source: ' web ' }), 'echt');
p('Import gross', urteil({ verified: 'buyer', source: 'IMPORT' }), 'eingespielt');

// --- fehlende Felder und Unsinn
p('leeres Objekt', urteil({}), 'unbestaetigt');
p('null', urteil(null), 'unbestaetigt');
p('undefined', urteil(undefined), 'unbestaetigt');
p('Zeichenkette statt Objekt', urteil('buyer'), 'unbestaetigt');
p('Zahl statt Objekt', urteil(7), 'unbestaetigt');
p('verified fehlt', urteil({ source: 'web' }), 'unbestaetigt');
p('source fehlt, verified gut', urteil({ verified: 'buyer' }), 'echt');
p('verified null', urteil({ verified: null, source: 'web' }), 'unbestaetigt');

// --- ein Wert, den die Hilfeseite nicht kennt, gilt nie als echt
p('unbekannter Wert', urteil({ verified: 'super-duper-buyer', source: 'web' }), 'unbestaetigt');
p('verified als true', urteil({ verified: true, source: 'web' }), 'unbestaetigt');

// --- die Liste selbst
p('sechs verifizierte Werte', VERIFIZIERT.size, 6);
p('Schwelle ist 10', SCHWELLE, 10);

// --- zaehlen()
const liste = [
  { verified: 'buyer', source: 'web' },
  { verified: 'confirmed-buyer', source: 'web' },
  { verified: 'buyer', source: 'import' },
  { verified: 'nothing', source: 'web' },
  { verified: 'admin', source: 'web' },
];
p('zaehlen', zaehlen(liste), { echt: 2, eingespielt: 1, 'von-hand': 1, unbestaetigt: 1, gesamt: 5 });
p('zaehlen leer', zaehlen([]), { echt: 0, eingespielt: 0, 'von-hand': 0, unbestaetigt: 0, gesamt: 0 });
p('zaehlen null', zaehlen(null), { echt: 0, eingespielt: 0, 'von-hand': 0, unbestaetigt: 0, gesamt: 0 });

// --- schwelleErreicht(): nur echt zaehlt
p('9 echte: nein', schwelleErreicht({ echt: 9 }), false);
p('10 echte: ja', schwelleErreicht({ echt: 10 }), true);
p('11 echte: ja', schwelleErreicht({ echt: 11 }), true);
p('0 echte: nein', schwelleErreicht({ echt: 0 }), false);
p('von-hand zaehlt nicht mit', schwelleErreicht({ echt: 5, 'von-hand': 20 }), false);
p('eingespielt zaehlt nicht mit', schwelleErreicht({ echt: 2, eingespielt: 11900 }), false);
p('leer', schwelleErreicht({}), false);
p('null', schwelleErreicht(null), false);

console.log(`\n${n} Pruefungen, ${fehler} Fehler`);
process.exit(fehler ? 1 : 0);
