// Bleibt das Spielfeld frei? Misst Koop-Spiele zu zweit hochkant und quer: wie viel vom Bild Anzeigen und Knöpfe
// verdecken, ob Knöpfe übereinander liegen, zu klein sind oder aus dem Bild ragen. Danach öffnet abwechselnd einer
// das Menü des Spiels und geht über «‹ Andere Spiele» hinaus: beide müssen in der Auswahl landen.
//   node spiele-dev/koop-team/layout.cjs                          die grossen Spiele
//   SPIELE=zusammen,memory BILDER=/tmp/bilder node …/layout.cjs   nur diese, dazu Bilder
//   FASSUNG=origin/main node …/layout.cjs                         dieselbe Messung mit einer alten Fassung
//   LAGEN=390x844,844x390                                         eigene Bildschirmgrössen
const fs = require("node:fs");
const path = require("node:path");
const { starten } = require("./server.cjs");
const { starteBrowser, paar } = require("./geraet.cjs");
const SPIELE = (process.env.SPIELE || "zusammen,survivor,dungeon,flug,lebenspfad").split(",");
const LAGEN = (process.env.LAGEN || "390x844,360x640,844x390,740x360").split(",").map((l) => l.split("x").map(Number));
const { BILDER, FASSUNG } = process.env;
// Bis das Spiel wirklich läuft: Einführungen wegtippen, Level wählen.
const VORHER = {
  lebenspfad: async (g) => {
    const weg = g.rahmen().getByText("Überspringen", { exact: true }).first();
    await weg.click({ timeout: 8000 }).catch(() => {});
  },
};

// Läuft im Dokument des Spiels. versatz/mass: Lage des Rahmens auf der Spieleseite.
function messen() {
  const W = innerWidth,
    H = innerHeight,
    Z = 6; // Kästchen von 6 Pixeln
  const nx = Math.ceil(W / Z),
    ny = Math.ceil(H / Z),
    feld = new Uint8Array(nx * ny);
  const sichtbar = (e) => {
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.right <= 0 || r.bottom <= 0 || r.left >= W || r.top >= H) return null;
    for (let x = e; x; x = x.parentElement) {
      const c = getComputedStyle(x);
      if (c.display === "none" || c.visibility === "hidden" || +c.opacity < 0.08) return null;
    }
    return r;
  };
  const farbe = (c) => {
    const m = /rgba?\(([^)]+)\)/.exec(c);
    return m ? (m[1].split(/[ ,/]+/)[3] ?? 1) > 0.06 : c !== "transparent" && c !== "none";
  };
  for (const e of document.body.querySelectorAll("*")) {
    if (/^(CANVAS|SCRIPT|STYLE|VIDEO|IFRAME)$/.test(e.tagName) || e.closest("svg") !== null && e.tagName !== "svg") continue;
    const r = sichtbar(e);
    if (!r || (r.width > W * 0.94 && r.height > H * 0.6)) continue; // ganzflächige Ebenen sind Bild, keine Anzeige
    const c = getComputedStyle(e);
    const text = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (!text && !farbe(c.backgroundColor) && c.backgroundImage === "none" && e.tagName !== "svg" && e.tagName !== "IMG" && !(parseFloat(c.borderTopWidth) > 0 && farbe(c.borderTopColor))) continue;
    for (let y = Math.max(0, Math.floor(r.top / Z)); y < Math.min(ny, Math.ceil(r.bottom / Z)); y++)
      for (let x = Math.max(0, Math.floor(r.left / Z)); x < Math.min(nx, Math.ceil(r.right / Z)); x++) feld[y * nx + x] = 1;
  }
  const anteil = (x0, x1, y0, y1) => {
    let n = 0,
      g = 0;
    for (let y = Math.floor(ny * y0); y < Math.floor(ny * y1); y++)
      for (let x = Math.floor(nx * x0); x < Math.floor(nx * x1); x++) g++, (n += feld[y * nx + x]);
    return Math.round((100 * n) / g);
  };
  const mangel = [];
  const name = (e) => (e.id ? "#" + e.id : e.tagName.toLowerCase()) + " «" + (e.getAttribute("aria-label") || e.textContent || "").trim().replace(/\s+/g, " ").slice(0, 24) + "»";
  const knoepfe = [...document.querySelectorAll("button,a[href],input,select,textarea,[role=button]")].filter((e) => !e.disabled && getComputedStyle(e).pointerEvents !== "none" && sichtbar(e));
  const punkte = [];
  for (const e of knoepfe) {
    const r = e.getBoundingClientRect(),
      x = r.left + r.width / 2,
      y = r.top + r.height / 2;
    if (e.closest("footer")) continue; // steht unter dem Spielfeld
    if (e.closest("#aban-recht")) {
      mangel.push("Fusszeile im Spiel");
      continue;
    }
    if (r.left < -2 || r.top < -2 || r.right > W + 2 || r.bottom > H + 2) {
      let rollt = false;
      for (let p = e.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflow + getComputedStyle(p).overflowY)) rollt = true;
      if (!rollt) mangel.push(name(e) + " ragt aus dem Bild");
      continue;
    }
    // Neun Punkte je Knopf: schon zwei verdeckte heissen, dass etwas darüber liegt.
    const drauf = [];
    for (const px of [0.15, 0.5, 0.85])
      for (const py of [0.15, 0.5, 0.85]) {
        const o = document.elementFromPoint(r.left + r.width * px, r.top + r.height * py);
        if (o && !e.contains(o) && !o.contains(e)) drauf.push(o);
      }
    if (drauf.length > 1) {
      const o = drauf[0].getBoundingClientRect();
      if (o.width * o.height < W * H * 0.25 && !drauf[0].closest("dialog,[role=dialog]")) mangel.push(name(e) + " liegt unter " + name(drauf[0]));
      continue;
    }
    if (Math.max(r.width, r.height) < 36 || Math.min(r.width, r.height) < 28) mangel.push(name(e) + " ist nur " + Math.round(r.width) + "×" + Math.round(r.height));
    punkte.push([name(e), r.left, r.top, r.right, r.bottom]);
  }
  const quer = W > H;
  return { alles: anteil(0, 1, 0, 1), mitte: quer ? anteil(0.22, 0.78, 0.2, 0.82) : anteil(0.05, 0.95, 0.22, 0.76), knoepfe: punkte.length, mangel: [...new Set(mangel)], punkte };
}

(async () => {
  if (BILDER) fs.mkdirSync(BILDER, { recursive: true });
  const server = await starten();
  const browser = await starteBrowser();
  let rot = 0,
    gang = 0;
  // Zwei Paare zugleich, jedes spielt der Reihe nach.
  const reihe = [...SPIELE];
  await Promise.all(
    Array.from({ length: Math.min(+process.env.PAARE || 2, reihe.length) }, async () => {
      const { a, b } = await paar(browser, server.url);
      for (let key; (key = reihe.shift()); ) {
        await Promise.all([a, b].map((g) => g.p.setViewportSize({ width: 390, height: 844 })));
        await a.starte(key);
        await Promise.all([a.bisSpiel(key, 120000), b.bisSpiel(key, 120000)]);
        await a.p.waitForTimeout(2500);
        for (const g of [a, b]) await VORHER[key]?.(g, g === a);
        await a.p.waitForTimeout(4500); // Begrüssungen sind vorbei
        for (const [w, h] of LAGEN) {
          await Promise.all([a, b].map((g) => g.p.setViewportSize({ width: w, height: h })));
          await a.p.waitForTimeout(1500);
          for (const g of [a, b]) {
            const m = await g.rahmen().evaluate(messen);
            // Der Knopf «Spiel» liegt auf der Spieleseite, über dem Rahmen.
            const reiter = await g.p.evaluate(() => {
              const r = document.getElementById("koopWechsel")?.shadowRoot?.getElementById("open")?.getBoundingClientRect();
              return r && r.width ? [r.left, r.top, r.right, r.bottom] : null;
            });
            const rahmen = await g.p.evaluate(() => {
              const f = [...document.querySelectorAll("iframe")].find((f) => /duo=1/.test(f.src)),
                r = f.getBoundingClientRect();
              return { x: r.left, y: r.top, s: r.width / f.offsetWidth };
            });
            if (reiter)
              for (const [n, l, t, r, u] of m.punkte) {
                const q = [rahmen.x + l * rahmen.s, rahmen.y + t * rahmen.s, rahmen.x + r * rahmen.s, rahmen.y + u * rahmen.s];
                if (q[0] < reiter[2] - 1 && q[2] > reiter[0] + 1 && q[1] < reiter[3] - 1 && q[3] > reiter[1] + 1) m.mangel.push(n + " liegt unter «⇄ Spiel»");
              }
            if (m.mangel.length) rot++;
            console.log(`${m.mangel.length ? "ROT " : "ok  "} ${key.padEnd(10)} ${(w + "x" + h).padEnd(8)} ${g.name}  verdeckt ${String(m.alles).padStart(2)} %, Mitte ${String(m.mitte).padStart(2)} %, Knöpfe ${m.knoepfe + (reiter ? 1 : 0)}${m.mangel.length ? "\n       " + m.mangel.slice(0, 6).join("\n       ") : ""}`);
            if (BILDER) await g.p.screenshot({ path: path.join(BILDER, `${key}-${w}x${h}-${g === a ? "a" : "b"}.png`), timeout: 60000 });
          }
        }
        // Minispiele haben kein eigenes Menü, dort führt «⇄ Spiel» im Streifen darüber hinaus.
        if (!(await a.rahmen().locator("[data-koop-menue]").count())) {
          await a.p.goBack();
          await Promise.all([a.bisSpiel("", 15000), b.bisSpiel("", 15000)]);
          continue;
        }
        const geher = gang++ % 2 ? a : b;
        await geher.rahmen().locator("#pauseBtn:visible,#menuBtn:visible").first().click();
        const raus = geher.rahmen().locator("[data-koop-menue]:visible").first();
        await raus.waitFor({ timeout: 8000 });
        await a.p.waitForTimeout(600);
        if (BILDER) for (const g of [a, b]) await g.p.screenshot({ path: path.join(BILDER, `${key}-menue-${g === a ? "a" : "b"}.png`), timeout: 60000 });
        const text = (await raus.textContent()).trim();
        await raus.click();
        await Promise.all([a.bisSpiel("", 15000), b.bisSpiel("", 15000)]);
        console.log(`ok   ${key.padEnd(10)} ${geher.name}: Menü, «${text}», beide in der Auswahl`);
      }
      const f = a.fehler.concat(b.fehler);
      if (f.length) (rot++, console.log("ROT  Seitenfehler: " + f.slice(0, 5).join(" | ")));
    }),
  );
  console.log((FASSUNG ? "Fassung " + FASSUNG + ": " : "") + (rot ? rot + " rot" : "alles frei"));
  await browser.close();
  await server.zu();
  process.exit(rot ? 1 : 0);
})().catch((e) => {
  console.error("ROT  " + e.stack);
  process.exit(1);
});
