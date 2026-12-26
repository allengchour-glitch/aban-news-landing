/* Je Anschlag aus studien-harmonie.js ein Eintrag, je Saite ein Zeichenpaar.
   0 = leere Saite, 1 bis 4 = Zeigefinger bis kleiner Finger der Greifhand.
   p, i, m, a = Daumen, Zeige-, Mittel- und Ringfinger der Zupfhand. */
(function(g){
  'use strict';
  g.SatzHarmonie = {
    // Der kleine Finger bleibt bis Fmaj7 auf dem hohen G.
    'harmonie-anker': [
      ['3p','2i1m4a','3p','0i', '2p','0i0m4a','2p','0i'],
      ['0p','2i1m4a','0p','0i', '3p','2i1m0a','0a']
    ],
    // Kleiner Barré auf G und H, dann auf H und e. A/E mit drei Kuppen.
    'harmonie-dreiklang': [
      ['1i1m0a','1i','1m','0a', '2i1m1a','2i','1m','1a'],
      ['1i3m2a','1i','3m','2a', '2i1m1a','1a','1m','2i']
    ],
    // Der kleine Finger hält das F. Zum Cmaj7 rutscht er einen Bund zurück.
    'harmonie-leittoene': [
      ['1p2i4m','2i4m','1p', '1p2i4m','2i4m','1p'],
      ['1p2i4m','2i4m','1p', '2p1i4m','1i4m','2p']
    ],
    // Mittel- und Ringfinger halten C und E. Nur die D-Saite wechselt.
    'harmonie-innenstimme': [
      ['0p4i','2m3a','4i', '0p4i','2m3a','4i'],
      ['0p1i','2m3a','1i', '0p1i','2m3a','1i']
    ],
    // G13 erweitert den Zeigefinger zum Barré von der tiefen E- bis zur D-Saite.
    // Bei A7♭9 greift der Mittelfinger das spätere E zwischen G- und e-Saite.
    'harmonie-nachtzug': [
      ['2p1i3m4a','1i3m4a', '1p1i2m4a','1i2m4a','4a'],
      ['2p1i4m3a','1i4m3a', '0p1i3m4a','2m','3i2m4a']
    ],
    // Bei E7♭9 liegt der Zeigefinger über G, H und e. Der Ringfinger greift H höher.
    'harmonie-bossa': [
      ['1p','3i2m4a','3i2m4a', '0p','1i3m1a','1i3m1a'],
      ['0p','2i1m0a','2i1m0a', '0p','4i1m0a','4i1m0a']
    ]
  };
})(globalThis);
