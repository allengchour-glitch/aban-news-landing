import assert from 'node:assert/strict';
import { aendern, einmal, TEXTE, MARKE } from './apply.mjs';
const A = "{% if lx_heute <= 20261229 %}{% assign lx_edit_liste = 'silvester|silvester-neujahr|silvester,' | append: lx_edit_liste %}{% endif %}";
const s = `vor\n    ${A}\n    nach`;
const s2 = aendern('sections/lx-home-hell.liquid', s);
assert.ok(s2.includes(A) && s2.includes("'fasnacht|kostueme-fasnacht|fasnacht,'") && s2.includes('<= 20270205'));
assert.equal(aendern('sections/lx-home-hell.liquid', s2), s2, 'zweiter Lauf ändert nichts');
assert.throws(() => aendern('sections/lx-home-hell.liquid', 'ohne Anker'), /0-mal/);
assert.throws(() => einmal('aa', 'a', 'b', 'x'), /2-mal/);
const L = '<a href="{{ lxh_geschenke | escape }}">{{ \'luxe_home.hero.cta_gifts\' | t }}</a>';
const h2 = aendern('snippets/lxh-hero-hell.liquid', `<div>\n      ${L}\n</div>`);
assert.ok(h2.indexOf('kostueme-fasnacht') < h2.indexOf('lxh_geschenke') && h2.includes(MARKE));
for (const f of Object.keys(TEXTE)) {
  const j = `/* Kopf */\n{\n  "x": {"extra": 1},\n  "luxe_home": {\n    "a": "b",\n    "extra": {\n      "eyebrow": "e"\n    }\n  }\n}`;
  const n = aendern(f, j);
  const d = JSON.parse(n.replace(/^\s*\/\*[\s\S]*?\*\//, ''));
  assert.equal(d.luxe_home.extra.fasnacht_heading, TEXTE[f].fasnacht_heading);
  assert.equal(d.luxe_home.extra.eyebrow, 'e');
  assert.equal(aendern(f, n), n);
  for (const v of Object.values(TEXTE[f])) assert.ok(!v.includes('ß'));
}
console.log('ok');
