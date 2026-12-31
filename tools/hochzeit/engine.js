// Hochzeits-Budget — Rechen-Engine (ohne Oberfläche, in Node testbar). Beträge in CHF (oder jeder anderen Währung).
(function (root) {
  "use strict";
  // Eingaben sind Kalendertage. ISO-Daten werden in UTC eingelesen, auch westlich von Zürich.
  function minusMonate(datum, m) {
    var d = new Date(datum);
    d.setUTCMonth(d.getUTCMonth() - (+m || 0), 1);
    return d.toISOString().slice(0, 10);
  }
  function monate(von, bis) {
    var a = new Date(von), b = new Date(bis);
    return (b.getUTCFullYear() - a.getUTCFullYear()) * 12 + b.getUTCMonth() - a.getUTCMonth();
  }
  function beispielDatum(n) {
    var heute = new Date();
    return new Date(Date.UTC(heute.getFullYear(), heute.getMonth() + n, 15)).toISOString().slice(0, 10);
  }

  function rappen(betrag) { return Math.round((+betrag || 0) * 100); }
  function basispunkte(anteil) { return Math.round(Math.min(1, Math.max(0, +anteil || 0)) * 10000); }
  function anzahlungProzent(p) { return basispunkte(p.anzahlung) / 100; }
  function kostenRappen(p, gaeste) { return rappen(p.betrag) * (p.proGast ? (+gaeste || 0) : 1); }
  function kosten(p, gaeste) { return kostenRappen(p, gaeste) / 100; }

  function auswerten(e) {
    var g = +e.gaeste || 0, budget = +e.budget || 0;
    var fix = 0, jeGast = 0, bezahlt = 0;
    // Intern ganze Rappen. Die Anzahlung einmal runden, der Rest ergänzt auf den Postenpreis.
    var posten = (e.posten || []).map(function (p) {
      var k = kostenRappen(p, g);
      var anz = Math.round(k * basispunkte(p.anzahlung) / 10000);
      var bez = Math.min(k, Math.max(0, rappen(p.bezahlt)));
      if (p.proGast) jeGast += rappen(p.betrag);
      else fix += k;
      bezahlt += bez;
      return { name: p.name, kosten: k, anzahlung: anz, bezahlt: bez, offen: k - bez,
        anzahlungMonate: +p.anzahlungMonate || 0, proGast: !!p.proGast, betrag: +p.betrag || 0 };
    });
    var frei = rappen(budget) - fix;
    var maxGaeste = frei >= 0 && jeGast > 0 ? Math.floor(frei / jeGast) : null;
    var total = fix + jeGast * g;
    var r = {
      total: total / 100, proGast: g > 0 ? total / 100 / g : 0, rest: (frei - jeGast * g) / 100,
      fix: fix / 100, fixFehlbetrag: Math.max(0, -frei) / 100,
      proZusatzgast: jeGast / 100, maxGaeste: maxGaeste,
      gaesteWeniger: maxGaeste === null ? 0 : Math.max(0, g - maxGaeste),
      bezahlt: bezahlt / 100, offen: (total - bezahlt) / 100,
      posten: posten.map(function (p) {
        return { name: p.name, kosten: p.kosten / 100, anzahlung: p.anzahlung / 100,
          rest: (p.kosten - p.anzahlung) / 100, bezahlt: p.bezahlt / 100, offen: p.offen / 100,
          anzahlungMonate: p.anzahlungMonate, proGast: p.proGast, betrag: p.betrag };
      }).sort(function (a, b) { return b.kosten - a.kosten; })
    };
    // Zahlungsplan: Anzahlung am 1. des Monats X Monate vorher (frühestens heute), Rest am Hochzeitstag.
    // Bereits Bezahltes deckt zuerst die Anzahlung, dann den Rest.
    if (e.datum && e.heute) {
      var z = [];
      posten.forEach(function (p) {
        var anzOffen = Math.max(0, p.anzahlung - p.bezahlt), restOffen = p.offen - anzOffen;
        if (anzOffen > 0) {
          var d = minusMonate(e.datum, p.anzahlungMonate);
          z.push({ datum: d < e.heute ? e.heute : d, name: p.name, art: "Anzahlung", rappen: anzOffen });
        }
        if (restOffen > 0) z.push({ datum: e.datum, name: p.name, art: p.anzahlung > 0 ? "Rest" : "Zahlung", rappen: restOffen });
      });
      z.sort(function (a, b) { return a.datum < b.datum ? -1 : a.datum > b.datum ? 1 : 0; });
      r.zahlungen = [];
      // Nötige Sparrate: für jede Fälligkeit muss (bis dahin fällig − gespart) in den Monaten bis dahin angespart sein.
      var gespart = rappen(e.gespart), spar = rappen(e.sparenMonat), kum = 0, noetig = 0, luecke = null;
      r.monateBis = Math.max(0, monate(e.heute, e.datum));
      z.forEach(function (x, i) {
        kum += x.rappen;
        r.zahlungen.push({ datum: x.datum, name: x.name, art: x.art, betrag: x.rappen / 100, summe: kum / 100 });
        if (z[i + 1] && z[i + 1].datum === x.datum) return; // erst nach allen Zahlungen desselben Tages prüfen
        var m = Math.max(0, monate(e.heute, x.datum));
        var fehlt = kum - gespart;
        if (fehlt > 0) noetig = Math.max(noetig, m > 0 ? Math.ceil(fehlt / m) : Infinity);
        var vorhanden = gespart + spar * m;
        if (luecke === null && vorhanden < kum) luecke = { datum: x.datum, fehlt: (kum - vorhanden) / 100 };
      });
      r.sparrateNoetig = noetig / 100;   // Infinity = sofort fällig und nicht gedeckt
      r.luecke = luecke;           // erste Fälligkeit, die mit der geplanten Sparrate nicht gedeckt ist
    }
    return r;
  }
  var api = { auswerten: auswerten, kosten: kosten, anzahlungProzent: anzahlungProzent, beispielDatum: beispielDatum };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.HochzeitEngine = api;
})(this);
