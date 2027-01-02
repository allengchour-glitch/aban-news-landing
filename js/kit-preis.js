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
  // Kampagnenparameter ändern die Zuordnung eines Stripe-Links nicht.
  // Die Gross-/Kleinschreibung seiner Kennung bleibt erhalten.
  function stripeZiel(wert) {
    var treffer = typeof wert === 'string' && /^https:\/\/buy\.stripe\.com(?::443)?\/([a-z0-9]+)\/?(?:[?#].*)?$/i.exec(wert.trim());
    return treffer ? 'https://buy.stripe.com/' + treffer[1] : '';
  }
  function anderweitigBelegt(liste, slug, ziel) {
    return ziel && liste.some(function (x) {
      return x && x.slug !== slug && stripeZiel(x.buy) === ziel;
    });
  }
  // Ältere Exporte haben kein Freigabefeld. Eine ausdrückliche Sperre
  // gilt auch dann, wenn die Zeile noch den alten Link enthält.
  function gesperrt(p) {
    return 'available' in p && p.available !== true;
  }
  // Bei Rechnern ist der feste Kartenlink auch die Produktkennung. Ist der
  // Katalog unklar, bleibt der Weg zur passenden Karte im selben Tab erhalten.
  function rechnerKauf(a, titel, liste) {
    var karte = /^\/shop\.html#kit-([a-z0-9-]+)$/.exec(a.getAttribute('href'));
    if (!karte) return;
    var treffer = liste.filter(function (x) { return x && x.slug === karte[1]; });
    if (treffer.length !== 1) return;
    var p = treffer[0];
    var bisher = window.ABAN_SHOP;
    if (!Array.isArray(bisher) || bisher.filter(function (x) { return x && x.slug === p.slug; }).length !== 1) return;
    if (gesperrt(p) || !p.buy || stripeZiel(p.buy) !== p.buy
        || typeof p.price !== 'string' || !/^(?:[A-Z]{3} |€|\$)\d+(?:\.\d{2})?$/.test(p.price)
        || anderweitigBelegt(liste, p.slug, p.buy)
        || anderweitigBelegt(bisher, p.slug, p.buy)) return;
    a.href = p.buy;
    a.rel = 'noopener';
    a.textContent = titel + ' kaufen — ' + p.price;
  }
  var kaesten = document.querySelectorAll('[data-aban-kit][data-kit-slug], a[data-rechner-kauf]');
  if (!kaesten.length) return;
  // Auch direkte Kaufknöpfe beobachten. Bei Touch kommt der Fokus teils
  // erst nach der Katalogantwort.
  var gedrueckt = new WeakSet();
  var links = Array.prototype.map.call(kaesten, function (kasten) {
    return kasten.getAttribute('data-rechner-kauf') ? kasten : kasten.querySelector('[data-kit-kaufen]');
  }).filter(Boolean);
  function merken(event) { gedrueckt.add(event.currentTarget); }
  function beobachten(start) {
    links.forEach(function (link) {
      ['pointerdown', 'mousedown', 'touchstart'].forEach(function (art) {
        if (start) link.addEventListener(art, merken, { passive: true });
        else link.removeEventListener(art, merken);
      });
    });
  }
  function gewaehlt(link) {
    return gedrueckt.has(link) || document.activeElement === link || link.matches(':active');
  }
  beobachten(true);
  fetch('/data/shop-products.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : []; })
    .then(function (liste) {
      if (!Array.isArray(liste)) return;
      Array.prototype.forEach.call(kaesten, function (kasten) {
        var kurzname = kasten.getAttribute('data-rechner-kauf');
        if (kurzname) {
          if (!gewaehlt(kasten)) rechnerKauf(kasten, kurzname, liste);
          return;
        }
        var slug = kasten.getAttribute('data-kit-slug');
        var treffer = liste.filter(function (x) { return x && x.slug === slug; });
        var knopf = kasten.querySelector('[data-kit-kaufen]');
        if (!knopf) return;
        var gebaut = stripeZiel(knopf.getAttribute('href'));
        var konflikt = anderweitigBelegt(liste, slug, gebaut) || (gebaut && treffer.length > 1);
        if (treffer.length !== 1 && !konflikt) return;
        var p = treffer.length === 1 ? treffer[0] : {};
        var titel = typeof p.title === 'string' && p.title.trim() ? p.title : 'Dieses Kit';
        // Der Kasten kennt nur seinen eigenen Link. Einen anderen Checkout
        // erst auf der Shopkarte mit dem vollständigen Ersatzkatalog abgleichen.
        var frisch = stripeZiel(p.buy);
        var ziel = kaufziel(p.buy);
        var text = typeof p.price === 'string' && p.price.trim() ? titel + ' — ' + p.price : '';
        // Auch bei gleicher Stripe-Adresse einen inzwischen geänderten
        // Preis oder Titel auf der eigenen Shopkarte neu wählen lassen.
        var aktiv = gewaehlt(knopf);
        var neueWahl = aktiv && text && text !== knopf.textContent;
        if (gesperrt(p) || p.buy === '' || konflikt || anderweitigBelegt(liste, slug, frisch)
            || (gebaut && ziel && (frisch !== gebaut || neueWahl))) {
          knopf.href = '/shop.html#kit-' + encodeURIComponent(slug);
          knopf.removeAttribute('target');
          knopf.removeAttribute('rel');
          knopf.textContent = titel + ' im Shop ansehen';
          kasten.setAttribute('aria-label', titel + ' im Shop ansehen');
          kasten.querySelectorAll('[data-kit-zusage]').forEach(function (el) { el.hidden = true; });
        } else if (ziel && text && !aktiv) {
          knopf.href = ziel;
          knopf.rel = 'noopener';
          knopf.target = '_blank';
          knopf.textContent = text;
          kasten.setAttribute('aria-label', titel + ' kaufen');
        }
      });
    })
    .catch(function () { /* Kasten bleibt mit den gebauten Werten stehen. */ })
    .then(function () { beobachten(false); });
})();
