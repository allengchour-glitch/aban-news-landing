/* Die Kontaktzeiten stammen aus derselben Uhr wie die Percussion-Aufnahmen. */
(function(g){
  'use strict';
  const kuppe = k => k === 'T' || k === 'N' || k === 'g';
  g.SatzSchlag = (vor, nach, seit, rest, speed = 1) => {
    seit = vor ? Math.max(0, seit) : 10;
    rest = nach ? Math.max(0, rest) : 10;
    const abstand = seit + rest;

    // Beim Snap sind Zug und Rückschwingung an die Fingerkuppe gekoppelt.
    // Auch an den Übergängen X ↔ K/N brauchen beide exakt dieselbe Phase.
    if (vor === 'X' || nach === 'X') {
      return {
        hand: g.Rechts.pose(vor, nach, seit, rest, speed),
        snap: g.Rechts.snap(vor, nach, seit, rest, speed)
      };
    }

    // Wie im Hauptkurs den Druck erst lösen, dann zurückfedern. Die
    // beiden Kontaktpunkte und die Länge des Zwischenraums bleiben fest.
    if ((vor === 'K' || kuppe(vor)) && (!nach || nach === 'K' || kuppe(nach))) {
      const feder = Math.min(vor === 'K' ? .062 : vor === 'g' ? .036 : .045, abstand * .28);
      if (seit < feder) {
        const druck = seit * (1 - seit / feder) ** 2;
        seit -= druck;
        rest += druck;
      }
    }
    if (kuppe(vor) && kuppe(nach) && abstand > 0) {
      // Zwischen zwei Tipps bleiben die Finger dicht am Schlagbrett.
      // Lange Pausen bekommen eine ruhige Mitte, kurze eine direkte Bahn.
      const u = Math.min(1, Math.min(seit, rest) / .16);
      const weg = .5 * u * (1 + u - u * u);
      const phase = abstand <= .32 ? seit / abstand : seit < rest ? weg : 1 - weg;
      const bogen = vor === 'g' && nach === 'g' ? .057 : .112;
      seit = bogen * phase;
      rest = bogen * (1 - phase);
      speed = 1;
    }
    return {hand:g.Rechts.pose(vor, nach, seit, rest, speed), snap:null};
  };
})(globalThis);
