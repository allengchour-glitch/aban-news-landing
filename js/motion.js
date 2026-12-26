/* aban Motion — «Quiet Intelligence»: Soft Reveal + Intelligent Flow.
   Setzt nur Klassen/Inline-Delays; alle Effekte stehen in motion.css.
   Bei Reduced Motion oder ohne IntersectionObserver bleibt alles
   sofort sichtbar — es wird nichts versteckt und nichts animiert. */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  var root = document.documentElement;
  root.classList.add('mvjs');

  /* (02) Soft Reveal: Karten/Schritte/Preise einmalig sanft einblenden,
     innerhalb einer Gruppe leicht gestaffelt (60 ms Schritte) */
  var targets = [].slice.call(document.querySelectorAll(
    '.card, .issue, .stepc, .step, .price:not(.feat), .stat'));
  var counts = new Map();
  targets.forEach(function (el) {
    el.classList.add('mv-rv');
    var p = el.parentNode, i = counts.get(p) || 0;
    counts.set(p, i + 1);
    el.style.transitionDelay = Math.min(i * 60, 240) + 'ms';
  });

  /* (05) Intelligent Flow: erster Schritte-/Ablauf-Block bekommt die Linie */
  var flow = document.querySelector('.steps');
  if (flow) flow.classList.add('mv-flow');

  function show(el) {
    el.classList.add('mv-in');
    setTimeout(function () { el.style.transitionDelay = ''; }, 400);
  }
  if (!('IntersectionObserver' in window)) {
    targets.forEach(show);
    if (flow) flow.classList.add('mv-in');
    return;
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) {
      if (en.isIntersecting) { show(en.target); io.unobserve(en.target); }
    });
  }, { threshold: .08, rootMargin: '0px 0px -4% 0px' });
  targets.forEach(function (el) { io.observe(el); });
  if (flow) io.observe(flow);

  /* Sicherheit: Inhalte duerfen nie versteckt bleiben */
  setTimeout(function () {
    targets.forEach(show);
    if (flow) flow.classList.add('mv-in');
  }, 3500);
})();
