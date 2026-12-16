// Kanarien-Test für lib/gender_titel.mjs (16.12.2026). Aufruf: node automation/lib/gender_titel_test.mjs → Exit 0 = alle grün.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { genderAusTitel } from './gender_titel.mjs';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const { faelle } = JSON.parse(fs.readFileSync(path.join(HIER, 'gender_titel_faelle.json'), 'utf8'));
let rot = 0;
for (const [t, soll] of faelle) {
  const ist = genderAusTitel(t);
  if (ist !== soll) { rot++; console.log(`ROT  ${JSON.stringify(t)}: ${ist} statt ${soll}`); }
}
console.log(`gender_titel: ${faelle.length - rot}/${faelle.length} grün`);
process.exit(rot ? 1 : 0);
