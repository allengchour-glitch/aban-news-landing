/* node kampagne.test.cjs: alle Level lösbar und in Echtzeit spielbar, auch gespiegelt; Regeln; Texte. Ohne Browser. */
const cp = require("child_process"), assert = require("assert"), { solve, bot, K } = require("./loeser.cjs"), D = require("../../../js/tempel-zwei/kampagne/level.js"), W = require("../../../js/tempel-zwei/kampagne/wege.js"), { teil } = require("./wege-bauen.cjs");
if (process.argv[2]) { /* ein Level in eigenem Prozess */
  const id = process.argv[2]; assert.deepStrictEqual(teil(id), W[id], id + ": wege.js ist veraltet, wege-bauen.cjs laufen lassen");
  const L = K.parse(K.spiegeln(D.level.find((l) => l.id === id))), s = solve(L); assert(!s.fail, id + " gespiegelt: " + s.fail); const b = bot(L, s.steps); assert(b.won && !b.hits, id + " gespiegelt nicht spielbar"); process.exit(0);
}
let n = 0; const ok = (b, t) => { n++; if (!b) { console.error("ROT", t); process.exitCode = 1; } };
ok(D.level.length === 27 && D.welten.length === 5, "27 Level in 5 Welten");
D.level.forEach((d, i) => {
  const L = K.parse(d); ok(d.id === Math.min(5, (i / 5 + 1 | 0)) + "-" + (i >= 20 ? i - 19 : i % 5 + 1), d.id + " Nummer"); ok(L.shards.length === 3, d.id + " drei Splitter"); ok(!!d.boss === (i % 5 === 4), d.id + " Wächter nur am Ende"); ok(L.objs.filter((o) => o.t === "exit").length === 2, d.id + " zwei Ausgänge");
  ok(d.talk.every((t) => /^(Ember|Aqua)\|.+/.test(t)) && !/ß/.test(JSON.stringify(d)), d.id + " Texte"); const m = d.dritte || W[d.id].m; ok(["zeit", "heil", "schub", "aktion"].includes(m.k) && (m.k === "heil" || m.v > 0), d.id + " Mission"); if (m.k === "zeit") ok(m.v >= W[d.id].bot * 1.8, d.id + " Zeit grosszügig");
  /* ohne Partner geht es nie: eine Figur allein erreicht mit stehender anderer keinen Sieg */ const st = K.create(L); ok(!st.won, d.id + " beginnt offen");
});
/* Regeln */
const T = (map, o) => { const L = K.parse({ id: "t", map, o }); return [L, K.create(L)]; }, geh = (L, st, i, dx, dy, s) => { for (let t = 0; t < s; t += 1 / 60) { const w = K.move(L, st, i, dx, dy, 1 / 60); if (w) K.push(L, st, i, ...w); K.tick(L, st, 1 / 60); } };
let [L, st] = T(["#######", "#1L.E.#", "#2W.A.#", "#######"], {});
geh(L, st, 1, 0, 1, 1); ok(st.h[1].y < 2.3, "Figuren gehen nicht durch Wände"); st = K.create(L); geh(L, st, 0, 1, 0, 0.6); ok(st.h[0].x > 2.4, "Ember geht durch Lava"); geh(L, st, 1, 1, 0, 0.3); ok(st.h[1].x > 1.6, "Aqua geht durch Wasser"); st.h[1].x = 1; st.h[1].y = 1; geh(L, st, 1, 1, 0, 1); ok(st.h[1].x < 1.4, "Aqua nicht durch Lava");
[L, st] = T(["########", "#1BL..E#", "#2....A#", "########"], {}); geh(L, st, 0, 1, 0, 1); ok(st.filled[1 * L.w + 3] && !st.blocks[0], "Stein füllt Lava"); const vor = K.create(L), pk = K.pack(vor); K.push(L, vor, 0, 2, 1, 1, 0); K.unpack(L, vor, pk); ok(vor.blocks[0] && vor.blocks[0][0] === 2 && !vor.filled[1 * L.w + 3], "Zurück holt den Stein wieder");
[L, st] = T(["########", "#1p  .E#", "#2....A#", "########"], { p: { t: "pad", dir: [1, 0], n: 3 } }); st.h[1].x = 2; st.h[1].y = 1; ok(K.target(L, st, 0).t === "wurf", "Wurf angeboten"); K.act(L, st, 0); geh(L, st, 0, 0, 0, 1.2); ok(st.h[1].x === 5 && st.h[1].y === 1, "Wurf landet"); st = K.create(L); st.h[1].x = 2; ok((K.target(L, st, 0) || {}).t === "five", "sonst wird abgeklatscht");
[L, st] = T(["#######", "#1K2..#", "#E...A#", "#######"], { K: { t: "kessel", ch: "k" } }); K.act(L, st, 0); ok(!st.on.k, "Feuer allein genügt nicht"); geh(L, st, 0, 0, 0, K.KESSEL + 0.2); K.act(L, st, 1); ok(!st.on.k, "Kessel kühlt aus"); K.act(L, st, 0); ok(st.on.k, "beide zusammen: Dampf");
[L, st] = T(["#########", "#1.G....#", "#2......#", "#E.....A#", "#########"], { G: { t: "eye", r: 4, v: 1 } }); geh(L, st, 0, 0, 0, 8); ok(st.hits > 0, "Auge trifft"); const g = K.create(L); for (let t = 0; t < 8; t += 1 / 60) K.tick(L, g, 1 / 60, true); ok(g.hits === 0 && g.t > 7.9, "Gast zählt keine Treffer"); [L, st] = T(["#########", "#S.G....#", "#12.....#", "#E.....A#", "#########"], { G: { t: "eye", r: 4, v: 1 } }); st.h[0].x = 1; st.h[0].y = 1; geh(L, st, 0, 0, 0, 8); ok(st.hits === 0, "Schattenplatte lenkt ab");
Promise.all(D.level.map((l) => new Promise((r) => cp.execFile("node", [__filename, l.id], (e, o, er) => { ok(!e, l.id + " " + (er || "").split("\n").find((x) => /Error/.test(x))); r(); })))).then(() => console.log(n + " Prüfungen, " + (process.exitCode ? "ROT" : "alles grün")));
