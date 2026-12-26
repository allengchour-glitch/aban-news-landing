/* aban Motion: Verbindungslinie im ersten Schritte-Block, sobald er in Sicht kommt.
   Bei Reduced Motion oder ohne IntersectionObserver passiert nichts. */
(function () {
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var flow = document.querySelector('.steps');
  if (!flow || !('IntersectionObserver' in window)) return;
  flow.classList.add('mv-flow');
  new IntersectionObserver(function (es, io) {
    if (es.some(function (e) { return e.isIntersecting; })) { flow.classList.add('mv-in'); io.disconnect(); }
  }, { threshold: .08 }).observe(flow);
})();
