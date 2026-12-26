(function(g){
  'use strict';
  // Eine Angabe pro Ton. Die Anschlagsrichtung läuft über den Taktstrich weiter.
  // Bei gleicher Fingerzahl im selben Bund den Finger zur nächsten Saite kippen.
  g.SatzSolo = {
    'solo-funkensprung': [
      ['1d','3u','3d','2u','1d','1u','3d','2u','4d','1u','2d','1u','3d'],
      ['2u','3d','4u','3d','3u','2d','3u','1d','2u','1d','2u','3d']
    ],
    'solo-rauchblau': [
      ['3d','1u','3d','4u','1d','4u','1d','4u','1d','4u','3d','1u'],
      ['3d','1u','2d','1u','4d','1u','2d','1u','1d','3u']
    ],
    // Von der vierten in die fünfte Lage auf Zählzeit vier. Zurück beim D auf der G-Saite.
    'solo-viererwellen': [
      ['4d','1u','3d','4u', '1d','3u','4d','2u', '3d','4u','2d','4u', '3d','1u','3d','4u'],
      ['3d','1u','4d','3u', '2d','4u','3d','1u', '4d','3u','1d','4u', '3d','4u']
    ],
    'solo-wendepunkt': [
      ['1d','1u','4d','1u','2d','4u','1d','1u','1d','4u','2d'],
      ['1u','2d','4u','1d','2u','1d','1u','1d','2u']
    ],
    // Im zweiten Takt im neunten Bund übernimmt der Mittelfinger die D-Saite, der Ringfinger die G-Saite.
    'solo-nachbarn': [
      ['3d','2u','1d','4u','1d','4u','1d','2u','3d','1u','4d','2u'],
      ['3d','2u','3d','4u','1d','2u','1d','2u','3d','2u','1d']
    ],
    // Takt zwei beginnt mit G-, D- und H-Saite im siebten Bund unter drei Fingern.
    'solo-gegenwind': [
      ['3d','1u','1d','4u', '1d','1u','1d','4u', '1d','1u','3d','1u', '4d','1u','1d','2u'],
      ['3d','2u','4d','1u', '3d','1u','3d','3u', '4d','1u','3d','1u', '3d','1u','3d']
    ]
  };
})(globalThis);
