// Kanarien fuer medizin_zweck.json, Regel «orthese-gips» (27.12.2026). Aufruf: node automation/medizin_zweck_test.mjs
import { medizinZweck } from './medizin_zweck.mjs';
const JA = ['Knie-Überstreckungsorthese', 'Schutzschuhe für Fussverletzungen', 'Verstellbare Kniegelenk-Gehhilfe', 'Plaster Shoe for Adults', 'Fussorthese bei Fallfuss', 'Polyester Daumenreha-Schutz',
  'Knie- und Unterschenkel-Stützorthese, verstellbar', 'Gipsschuh mit Klettriemen', 'Fussheberorthese mit Airbag', 'Thumb Immobilizer mit Drehverschluss'];
const NEIN = ['Sport-Kniebandage mit Silikonpolster', 'Gehhilfe für Hunde', 'Zahnprothese-Etui', 'Knie-Bandage mit Metallstützen und Klettgurten', 'Gipsblumen-Bouquet getrocknet', 'Hohlwanddübel-Set für Gips- und Profilplatten',
  'Tennisarmband mit Zirkonia', 'Anatomie-Modell mit Orthese', 'Arbeitsschuhe mit Stahlkappe'];
const f = [...JA.filter(t => medizinZweck(t, '')?.grund !== 'orthese-gips').map(t => `nicht erkannt: ${t}`), ...NEIN.filter(t => medizinZweck(t, '')?.grund === 'orthese-gips').map(t => `faelschlich: ${t}`)];
for (const x of f) console.log('✗', x);
console.log(f.length ? `MEDIZIN-ZWECK-TEST: ${f.length} Fehler` : `MEDIZIN-ZWECK-TEST OK (${JA.length + NEIN.length} Titel)`);
process.exit(f.length ? 1 : 0);
