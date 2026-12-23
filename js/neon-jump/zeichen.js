/* Neon Jump · Kampagne: Zeichen für Knöpfe und Anzeige, alle mit derselben dunklen Kontur. Füllfarbe über --z. */
(function (root) {
  "use strict";
  function rad() { var p = "", n = 8, i, w, S = Math.sin, C = Math.cos; for (i = 0; i < n; i++) { w = i / n * 6.2832; [[-0.27, 14.5], [-0.17, 20.5], [0.17, 20.5], [0.27, 14.5]].forEach(function (q) { p += (p ? "L" : "M") + (24 + C(w + q[0]) * q[1]).toFixed(1) + " " + (24 + S(w + q[0]) * q[1]).toFixed(1); }); } return p + "z"; }
  /* Strichzeichen: dunkle breite Linie unter einer hellen schmalen */
  function strich(p) { return '<path class="z1" d="' + p + '"/><path class="z2" d="' + p + '"/>'; }
  var P = {
    stern: '<path d="M24 3.5l6.3 12.9 14.2 2-10.3 10 2.5 14.1L24 35.8l-12.7 6.7 2.5-14.1-10.3-10 14.2-2z"/>',
    funke: '<path d="M24 2.5c2.7 11.9 9.6 18.8 21.5 21.5C33.6 26.7 26.7 33.6 24 45.5 21.3 33.6 14.4 26.7 2.5 24 14.4 21.3 21.3 14.4 24 2.5z"/><path class="zh" d="M24 13c1.4 5.6 5.4 9.6 11 11-5.6 1.4-9.6 5.4-11 11z"/>',
    glimmer: '<path d="M15 13C12 8 11 5 13 3.500M33 13c3-5 4-8 2-9.500" class="zl"/><path d="M24 9.500c11.500 0 18 7.400 18 17S35 43.500 24 43.500 6 36 6 26.500s6.500-17 18-17z"/><ellipse class="zd" cx="17.500" cy="25" rx="3" ry="4.600"/><ellipse class="zd" cx="30.500" cy="25" rx="3" ry="4.600"/><path class="zd2" d="M20 34c2.500 2.300 5.500 2.300 8 0"/>',
    schloss: '<path d="M14 21v-5a10 10 0 0 1 20 0v5" class="zl"/><path d="M9 21h30v22H9z"/><path class="zd" d="M24 27.500a3 3 0 0 1 1.700 5.500l.8 4h-5l.8-4a3 3 0 0 1 1.700-5.500z"/>',
    note: '<path d="M18 11.500L41 6v25.500a6.500 6.500 0 1 1-5-6.300V18l-13 3v16a6.500 6.500 0 1 1-5-6.300z"/>',
    truhe: '<path d="M6 21a11 11 0 0 1 11-11h14a11 11 0 0 1 11 11v20H6z"/><path class="zk" d="M6 24h13.500M28.500 24H42"/><path class="zd" d="M19.500 19.500h9v10h-9z"/>',
    boss: '<path d="M5 5c3 6 7 8.500 11 9a21 21 0 0 1 16 0c4-.5 8-3 11-9 2 8 1 14-2 19a17.500 17.500 0 0 1-34 0C4 19 3 13 5 5z"/><path class="zd" d="M13.500 21l8 4.500c-1.500 3.500-6.500 3.500-8-4.500zM34.500 21l-8 4.500c1.500 3.500 6.500 3.500 8-4.500z"/><path class="zk" d="M17 34l3-2 4 2.500 4-2.500 3 2"/>',
    uhr: '<circle cx="24" cy="25" r="18.500"/><path class="zk" d="M24 14v11l7 5"/>',
    pause: '<path d="M11 8h9v32h-9zM28 8h9v32h-9z"/>',
    spiel: '<path d="M13 6.500l28 17.500-28 17.500z"/>',
    rad: '<path fill-rule="evenodd" d="' + rad() + 'M24 17.500a6.500 6.500 0 1 0 .01 0z"/>',
    karte: '<path d="M4 12l13-6 14 6 13-6v30l-13 6-14-6-13 6z"/><path class="zk" d="M17 6v30M31 12v30"/>',
    wieder: strich("M39 24a15 15 0 1 1-4.500-10.600L39 18M39 7.500V18H28.500"),
    links: strich("M30 9L15 24l15 15"), rechts: strich("M18 9l15 15-15 15"), haken: strich("M9 25l10.500 11L39 13"), kreuz: strich("M12 12l24 24M36 12L12 36"), plus: strich("M24 9v30M9 24h30"), minus: strich("M9 24h30"),
    figur: '<path d="M6 44c1-11 8-16 18-16s17 5 18 16z"/><circle cx="24" cy="16" r="11.500"/>',
    zwei: '<path d="M20 44c.8-9 6-13 12.500-13S44 35 45 44z"/><circle cx="33" cy="22" r="8"/><path d="M3 44c1-11 7-15 14-15s12 4 13 15z"/><circle cx="17" cy="17" r="10"/>',
    netz: '<circle cx="24" cy="24" r="19"/><path class="zk" d="M5 24h38M24 5c-13 12-13 26 0 38 13-12 13-26 0-38z"/>',
    pokal: '<path d="M12 6h24v12c0 8-5 13-12 13S12 26 12 18z"/><path class="zl" d="M12 10H5c0 8 3 12 8 13M36 10h7c0 8-3 12-8 13"/><path d="M20 30h8v6h6v7H14v-7h6z"/>',
    hemd: '<path d="M16 6c3 5 13 5 16 0l13 7-5 11-6-2v21H14V22l-6 2-5-11z"/>',
    film: '<path d="M4 18h40v25H4z"/><path d="M3 10l39-6 1.500 9L4.500 19z"/><path class="zk" d="M14 9l4 7M25 7l4 7"/>',
    bau: '<path d="M5 25h18v18H5zM25 25h18v18H25zM15 5h18v18H15z"/>',
    tag: '<path d="M5 9h38v34H5z"/><path class="zk" d="M5 19h38M15 4v9M33 4v9"/><path class="zd" d="M24 22.500l2.500 5 5.500.8-4 3.900 1 5.500-5-2.600-5 2.600 1-5.500-4-3.900 5.500-.8z"/>',
    mond: '<path d="M31 4a21 21 0 1 0 13 30A18 18 0 0 1 31 4z"/>',
    ton: '<path d="M4 17h9L25 6v36L13 31H4z"/><path class="zl" d="M32 16c4 4 4 12 0 16M38 10c8 8 8 20 0 28"/>',
    stumm: '<path d="M4 17h9L25 6v36L13 31H4z"/>' + strich("M32 18l12 12M44 18L32 30"),
    teilen: '<path class="zl" d="M13 24L35 12M13 24l22 12"/><circle cx="12" cy="24" r="7.500"/><circle cx="36" cy="11" r="7.500"/><circle cx="36" cy="37" r="7.500"/>',
    stift: '<path d="M6 42l3-12L32 7c2-2 5-2 7 0l2 2c2 2 2 5 0 7L18 39z"/><path class="zk" d="M28 11l9 9"/>',
    korb: '<path d="M9 15h30l-3 28H12z"/><path d="M5 9h13l2-4h8l2 4h13v6H5z"/><path class="zk" d="M19 22v13M29 22v13"/>',
    laterne: '<path class="zl" d="M24 3v6"/><path d="M14 13h20l3 24H11z"/><path d="M10 9h28v6H10zM9 36h30v8H9z"/><path class="zh" d="M24 18c5 6 5 13 0 15-5-2-5-9 0-15z"/>',
    tasten: '<path d="M3 11h42v27H3z"/><path class="zk" d="M11 20h.1M19 20h.1M27 20h.1M35 20h.1M14 30h20"/>',
    pad: '<path d="M14 12h20c8 0 12 13 11 21-.6 5-6 6-9 2l-4-5H16l-4 5c-3 4-8.400 3-9-2C2 25 6 12 14 12z"/><path class="zk" d="M15 17v8M11 21h8M31 19h.1M35 24h.1"/>',
    hand: '<path d="M17 44c-4-6-9-11-12-15-2-4 3-6 6-3l5 5V9c0-5 7-5 7 0v12c1-3 6-3 7 0 2-2 6-1 6 2 3-2 6 0 6 3 0 8-1 13-4 18z"/>',
    schalter: '<path d="M15 12h18a12 12 0 0 1 0 24H15a12 12 0 0 1 0-24z"/>', wolke: '<path d="M14 38a10 10 0 0 1-1-20 13 13 0 0 1 25-1 10.500 10.500 0 0 1-2 21z"/>', herz: '<path d="M24 43C10 33 4 25 4 17a10.500 10.500 0 0 1 20-5 10.500 10.500 0 0 1 20 5c0 8-6 16-20 26z"/>', blitz: '<path d="M27 3L9 27h12l-3 18 21-26H26z"/>', punkt: '<circle cx="24" cy="24" r="9"/>',
    haus: '<path d="M4 25L24 6l20 19h-6v18H28V31h-8v12H10V25z"/>', frage: '<path d="M15 17c0-12 20-12 20 0 0 7-7 7-7 14h-7c0-9 7-10 7-14 0-4-6-4-6 0z"/><circle cx="24.500" cy="40" r="4.500"/>'
  };
  root.JumpZeichen = function (n, k) { return '<svg class="z z-' + n + (k ? " " + k : "") + '" viewBox="0 0 48 48" aria-hidden="true" focusable="false">' + (P[n] || "") + "</svg>"; };
  root.JumpZeichen.namen = Object.keys(P);
})(window);
