import { SIZESET, SORDER, groesseName } from '../cj_groessen.mjs';
let gut = 0, alle = 0; const ok = (n, b) => { alle++; if (b) gut++; else console.log('  FALSCH', n); };
ok('XXXXL ist eine Grösse', SIZESET.has('XXXXL') && SIZESET.has('XXXXXL') && SIZESET.has('XXXL') && SIZESET.has('2XL'));
ok('XXXXL heisst 4XL', groesseName('XXXXL') === '4XL' && groesseName('xxxxxl') === '5XL');
ok('andere bleiben', groesseName('XXL') === 'XXL' && groesseName('M') === 'M' && groesseName('4XL') === '4XL' && groesseName('') === '');
ok('Reihenfolge hat 4XL', SORDER.includes('4XL') && SORDER.indexOf('4XL') > SORDER.indexOf('XXL'));
ok('Farbe ist keine Grösse', !SIZESET.has('CAMEL') && !SIZESET.has('X'));
console.log(gut, 'von', alle, gut === alle ? 'GROESSEN-OK' : 'FEHLER'); process.exit(gut === alle ? 0 : 1);
