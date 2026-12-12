/* aban news — hält Preis und Kauf-Link der Branchen-Kit-Kästen aktuell.
 *
 * Der Kasten (tools/add_kit_crosslink.py) trägt Preis und Stripe-Link bereits
 * fest im HTML, damit er ohne JavaScript funktioniert. Dieses Skript gleicht
 * beides nach dem Laden mit data/shop-products.json ab, damit eine
 * Preisänderung (automation/stripe_sync.py) sofort auf allen Seiten greift,
 * ohne dass der Generator neu laufen muss.
 */
(function () {
  function kaufziel(wert) {
    if (typeof wert !== 'string') return '';
    wert = wert.trim();
    if (!/^https:\/\//i.test(wert) || /[\s\u0000-\u001f\u007f]/.test(wert)) return '';
    try {
      var ziel = new URL(wert);
      return ziel.protocol === 'https:' && !ziel.username && !ziel.password ? ziel.href : '';
    } catch (e) { return ''; }
  }
  // Bei Rechnern ist der feste Kartenlink auch die Produktkennung. Ist der
  // Katalog unklar, bleibt der Weg zur passenden Karte im selben Tab erhalten.
  function rechnerKauf(a, titel, liste) {
    var karte = /^\/shop\.html#kit-([a-z0-9-]+)$/.exec(a.getAttribute('href'));
    if (!karte) return;
    var treffer = liste.filter(function (x) { return x && x.slug === karte[1]; });
    if (treffer.length !== 1) return;
    var p = treffer[0];
    if (typeof p.buy !== 'string' || !/^https:\/\/buy\.stripe\.com\/[A-Za-z0-9]+$/.test(p.buy)
        || typeof p.price !== 'string' || !/^(?:[A-Z]{3} |€|\$)\d+(?:\.\d{2})?$/.test(p.price)
        || liste.some(function (x) { return x && x !== p && x.buy === p.buy; })) return;
    a.href = p.buy;
    a.rel = 'noopener';
    a.textContent = titel + ' kaufen — ' + p.price;
  }
  var kaesten = document.querySelectorAll('[data-aban-kit][data-kit-slug], a[data-rechner-kauf]');
  if (!kaesten.length) return;
  fetch('/data/shop-products.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : []; })
    .then(function (liste) {
      if (!Array.isArray(liste)) return;
      Array.prototype.forEach.call(kaesten, function (kasten) {
        var kurzname = kasten.getAttribute('data-rechner-kauf');
        if (kurzname) return rechnerKauf(kasten, kurzname, liste);
        var slug = kasten.getAttribute('data-kit-slug');
        var treffer = liste.filter(function (x) { return x && x.slug === slug; });
        if (treffer.length !== 1) return;
        var p = treffer[0];
        var knopf = kasten.querySelector('[data-kit-kaufen]');
        if (!knopf) return;
        var titel = typeof p.title === 'string' && p.title.trim() ? p.title : 'Dieses Kit';
        // Ein ausdrücklich leeres Kaufziel ist ein bestätigter Rückzug. Den
        // alten Checkout dann genauso wie der Generator durch den Shop ersetzen.
        if (p.buy === '') {
          knopf.href = '/shop.html#kit-' + encodeURIComponent(slug);
          knopf.removeAttribute('target');
          knopf.removeAttribute('rel');
          knopf.textContent = titel + ' im Shop ansehen';
          kasten.setAttribute('aria-label', titel + ' im Shop ansehen');
        } else if (typeof p.buy === 'string' && p.buy.trim()
                   && typeof p.price === 'string' && p.price.trim()) {
          // Unklare Katalogziele dürfen den gebauten Kaufweg nicht ersetzen.
          var ziel = kaufziel(p.buy);
          if (!ziel) return;
          knopf.href = ziel;
          knopf.rel = 'noopener';
          knopf.target = '_blank';
          knopf.textContent = titel + ' — ' + p.price;
          kasten.setAttribute('aria-label', titel + ' kaufen');
        }
      });
    })
    .catch(function () { /* Kasten bleibt mit den gebauten Werten stehen. */ });
})();
