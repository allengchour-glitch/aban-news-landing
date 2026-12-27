// Bildschärfe nach Bildrate. Früher ging sie nur nach unten: ein Ruckler beim Laden oder der Stromsparmodus
// des Handys (30 Bilder je Sekunde, egal wie fein gerechnet wird) machten das Bild für die ganze Runde pixelig.
//   const takt = AbanSchaerfe((stufe) => renderer.setPixelRatio(stufe), { start: 1.25, hoechstens: 2 });
//   takt(sekunden); // einmal je Bild
(function (global) {
  "use strict";
  const FENSTER = 1.2, // Sekunden je Messung
    LANGSAM = 0.028,
    SCHNELL = 0.019,
    SCHRITT = 0.15,
    MIN = 0.55;
  global.AbanSchaerfe = function (setzen, { start, hoechstens }) {
    let stufe = start,
      decke = Math.max(start, hoechstens),
      zeit = 0,
      bilder = 0,
      ruhig = 0,
      seitHoch = 99,
      gesperrt = 0,
      probe = null; // { von, ms, schritte }: hilft Verkleinern überhaupt?
    const auf = (neu) => {
      stufe = Math.round(neu * 100) / 100;
      setzen(stufe);
    };
    auf(start);
    return function takt(sekunden) {
      if (!(sekunden > 0 && sekunden <= 0.2)) return stufe;
      zeit += sekunden;
      bilder++;
      if (zeit < FENSTER) return stufe;
      const ms = zeit / bilder;
      zeit = bilder = 0;
      seitHoch++;
      if (gesperrt > 0) {
        gesperrt--;
        return stufe;
      }
      if (ms > LANGSAM) {
        ruhig = 0;
        if (seitHoch <= 3) decke = Math.max(MIN, stufe - SCHRITT); // die höhere Stufe war zu viel
        if (!probe || ms < probe.ms * 0.85) probe = { von: stufe, ms, schritte: 0 };
        // Drei Stufen ohne Gewinn: die Bildrate hängt nicht an der Auflösung. Zurück zum scharfen Bild.
        if (probe.schritte >= 3 || (stufe <= MIN && probe.schritte)) {
          gesperrt = 40;
          auf(probe.von);
          probe = null;
        } else if (stufe > MIN) {
          probe.schritte++;
          auf(Math.max(MIN, stufe - SCHRITT));
        }
      } else {
        probe = null;
        if (ms < SCHNELL && stufe < decke - 0.01) {
          if (++ruhig >= 3) {
            ruhig = seitHoch = 0;
            auf(Math.min(decke, stufe + SCHRITT));
          }
        } else ruhig = 0;
      }
      return stufe;
    };
  };
})(typeof window !== "undefined" ? window : globalThis);
