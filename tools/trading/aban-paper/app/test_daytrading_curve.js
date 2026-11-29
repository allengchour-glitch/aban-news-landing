import {test} from 'node:test';
import assert from 'node:assert/strict';
import {curveModel} from './daytrading_curve.js';

test('Leerer und unbekannter Verlauf erzeugen keine erfundenen Punkte', () => {
  assert.deepEqual(curveModel([]).segments, []);
  assert.deepEqual(curveModel([{time:1,net:null}]).segments, []);
});
test('Unbekannte Punkte und Abstände über 90 Sekunden unterbrechen die Linie', () => {
  const points = [{time:1,net:0},{time:1000,net:1},{time:2000,net:null},{time:3000,net:2},{time:100000,net:-1}];
  const original = JSON.stringify(points), model = curveModel(points);
  assert.deepEqual(model.segments.map(s => s.length), [2,1,1]);
  assert.equal(model.low, -1); assert.equal(model.high, 2);
  assert.equal(JSON.stringify(points), original);
  assert.ok(model.segments[0][0].y > model.segments[0][1].y);
});
test('Konstante und entgegengesetzte Extremwerte haben endliche Diagrammkoordinaten', () => {
  for (const points of [[{time:1,net:0}], [{time:1,net:-Number.MAX_VALUE},{time:2,net:Number.MAX_VALUE}]]) {
    const model = curveModel(points); assert.ok(Number.isFinite(model.zeroY));
    for (const p of model.segments.flat()) {assert.ok(Number.isFinite(p.x)); assert.ok(Number.isFinite(p.y));}
  }
  const positive = curveModel([{time:1,net:1}]); assert.equal(positive.low, 0);
  const negative = curveModel([{time:1,net:-1}]); assert.equal(negative.high, 0);
});
test('Beschädigte oder unsortierte Messpunkte werden abgelehnt', () => {
  for (const points of [[{time:1,net:NaN}],[{time:1,net:0},{time:1,net:1}],[{time:2,net:0},{time:1,net:1}], [{time:Infinity,net:0}]])
    assert.throws(() => curveModel(points));
});
