// Test-Bot: spielt den echten Lauf über die öffentliche Eingabe-Schnittstelle.
// Er folgt der sicheren Spur des Generators und springt/rutscht rechtzeitig.
// Geteilt von den Punkte- und Determinismus-Suiten.

export function botEingaben(lauf) {
  const blick = lauf.distanz + lauf.tempo * 0.38;
  const reihe = lauf.generator.reihe(Math.floor(blick / 10));
  const ziel = reihe.sicher;
  if (lauf.zielSpur < ziel) lauf.eingabe('rechts');
  else if (lauf.zielSpur > ziel) lauf.eingabe('links');
  const spur = Math.round(lauf.spurPos);
  const bedroht = reihe.spuren.includes(spur) || reihe.spuren.includes(ziel);
  if (!bedroht || lauf.gleitflug) return;
  if (reihe.typ === 'barriere' && lauf.y <= 0) lauf.eingabe('sprung');
  else if (reihe.typ === 'balken' && lauf.y <= 0 && !lauf.gleiten) lauf.eingabe('gleiten');
  else if (reihe.typ === 'luecke' && reihe.spuren.length === 3 && lauf.y <= 0) lauf.eingabe('sprung');
}

// Fährt einen Lauf mit Bot bis zur Zieldistanz oder zum Sturz.
// Liefert alle Ereignisse.
export function fahre(lauf, zielDistanz, maxSchritte = 120 * 240) {
  const alle = [];
  let schritte = 0;
  while (lauf.status === 'laeuft' && lauf.distanz < zielDistanz && schritte < maxSchritte) {
    botEingaben(lauf);
    alle.push(...lauf.schritt(1 / 120));
    schritte++;
  }
  return alle;
}
