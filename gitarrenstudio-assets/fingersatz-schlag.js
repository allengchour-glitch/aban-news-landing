/* Die Kontaktzeiten stammen aus derselben Uhr wie die Percussion-Aufnahmen. */
(function(g){
  'use strict';
  const kuppe = k => k === 'T' || k === 'N' || k === 'g';
  g.SatzSchlag = (vor, nach, seit, rest, speed = 1) => {
    seit = vor ? Math.max(0, seit) : 10;
    rest = nach ? Math.max(0, rest) : 10;
    const abstand = seit + rest;

    // Nach der Snare lösen sich beide Kuppen zusammen. Den schnellen
    // Rückweg über mehrere Bilder verteilen, ohne den nächsten Anschlag
    // zu verschieben. Die Zeitkurve schliesst mit normalem Tempo an.
    if (vor === 'N' && abstand > 0) {
      const tempo = Math.min(1.54, Math.max(.72, Math.sqrt(speed || 1)));
      const paar = kuppe(nach);
      // Vor dem Snap ist die zweite Hälfte für den Saitenzug reserviert.
      const frei = nach === 'X' ? .5 : .85;
      const ende = Math.min(paar ? .2 : .124 / tempo, frei * abstand);
      const start = Math.min(paar ? .25 * abstand : .028 / tempo, .32 * ende);
      if (seit < ende) {
        const u = Math.max(0, (seit - start) / (ende - start));
        const raum = nach === 'X' ? Math.min(1, Math.max(0, (abstand * tempo - .25) / .11)) : 1;
        const feder = .53 * raum * seit * (1 - u*u*(3 - 2*u));
        seit -= feder;
        rest += feder;
      }
    }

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
    if (vor !== 'N' && (vor === 'K' || kuppe(vor)) && (!nach || nach === 'K' || kuppe(nach))) {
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
