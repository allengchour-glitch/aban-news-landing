/* 50 Bilder pro Sekunde. Aufruf mit der Base64-Kurve und Sekunden seit Beginn des Tons. */
(function () {
  'use strict';
  let last = null, bytes = '';
  const neutral = () => ({ jaw:0, wide:0, round:0, closed:0 });
  function pose(curve, seconds) {
    if (typeof curve !== 'string' || !curve || !Number.isFinite(seconds) || seconds < 0)
      return neutral();
    if (curve !== last) {
      last = curve;
      try { bytes = atob(curve); } catch (_) { bytes = ''; }
      if (bytes.length % 4) bytes = '';
    }
    const p = seconds * 50, frame = Math.floor(p), first = 4 * frame;
    if (first + 7 >= bytes.length) return neutral();
    const weight = p - frame;
    function channel(index) {
      const a = bytes.charCodeAt(first + index);
      return (a + weight * (bytes.charCodeAt(first + index + 4) - a)) / 255;
    }
    return { jaw:channel(0), wide:channel(1), round:channel(2), closed:channel(3) };
  }
  window.Lehrerlippen = Object.freeze({ pose });
})();
