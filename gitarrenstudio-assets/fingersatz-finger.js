/* Je Anschlag aus studien-finger.js ein Eintrag, bei Zweiklängen zwei Paare.
   0 = leere Saite, 1 bis 4 = Zeigefinger bis kleiner Finger der Greifhand.
   p, i, m, a = Daumen, Zeige-, Mittel- und Ringfinger der Zupfhand. */
(function(g){
  'use strict';
  g.SatzFinger = {
    // Der kleine Finger übernimmt das hohe G. Der Ringfinger wechselt zum D.
    'finger-blaue-stunde': [
      ['0p','3a','0i','0m', '2p','4a','3m','0i', '1p','3a','0m', '2p','0a','0i','0m'],
      ['3p','4a','0i','0m', '2p','0a','0m','0i', '3p','4m','0i', '2p','0m','0i']
    ],
    // Bei F/C liegt der Zeigefinger als kleiner Barré über H und e.
    'finger-suedbahnhof': [
      ['3p','4i','1m0a', '2p','4i','1m', '3p','4i0a', '2p','1m','4m'],
      ['3p','2i1a','1m', '4p','1m1a', '3p','2i','1m', '4p','2i1a']
    ],
    // Der Daumen führt die untere Stimme auch auf der G-Saite.
    'finger-zwei-ufer': [
      ['0p','1a','2i','3m', '2p','0a','1i', '3p','4m','1i', '0p','1m'],
      ['2p','3m', '0p','4m', '3p','1a','2i','4m', '2p','4a','3m']
    ],
    // Am mit kleinem Finger auf G erlaubt die Vorbereitung des tiefen G.
    'finger-nordlicht': [
      ['0p','0a','4i','1m', '2p','4i','1m', '3p','2i','0i', '4p','1m','0i'],
      ['4p','0a','2i','1m', '3p','2i','1m', '0p','0i','0m', '2p','3m','0i']
    ],
    // D auf G bleibt unter dem Zeigefinger, die hohe e-Saite bleibt frei.
    'finger-glasperlen': [
      ['0p','0m','1i','0a', '2m','3m','0a', '0p','1i','0m','1i', '0a','2m','3i'],
      ['0p','2m','0a','1i', '0p','0a','2m','1i', '0p','0a','2m','1i', '0p','0a','2i']
    ],
    // Die Akzente spielen m und a, die leisen Zwischentöne i.
    'finger-schattentanz': [
      ['0p','1m','3i','0a', '2p','3i','4a', '0p','0a','3i','1m', '2p','3i','0m','3i'],
      ['0p','0m','1i','3m', '0p','1i','0a', '0p','3m','1i','0m', '0p','1i','0a']
    ]
  };
})(globalThis);
