// Isolierte Shopify- und Google-Doubles. Lokal mit node --test ausführen.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const vm = require("node:vm");
const source = readFileSync(__dirname + "/lx_kaufmessung_v2.js", "utf8");
const gaId = "G-YJXJVC5KRX";
const adsId = "AW-18193126949";
const analyticsOnly = { analyticsProcessingAllowed: true };
const adsOnly = { marketingAllowed: true, saleOfDataAllowed: true };
const both = { ...analyticsOnly, ...adsOnly };
const pause = () => new Promise(resolve => setImmediate(resolve));
const money = amount => ({ amount, currencyCode: "CHF" });

function order(id = "123", fields = {}) {
  return {
    id: "Ereignis",
    data: { checkout: {
      token: "vertraulich",
      email: "kontakt@example.org",
      order: { id: "gid://shopify/Order/" + id, customer: { isFirstOrder: false } },
      currencyCode: "CHF",
      totalPrice: money("47.90"),
      subtotalPrice: money("40.00"),
      shippingLine: { price: money("5.00") },
      totalTax: money("2.90"),
      lineItems: [{
        quantity: 2,
        finalLinePrice: money("40.00"),
        variant: {
          id: "gid://shopify/ProductVariant/101",
          product: { id: "gid://shopify/Product/10", title: "Kundentext" },
          price: money("30.00"),
        },
      }],
      ...fields,
    } },
  };
}

function pixel(initial, { privacy = "direct", storage = new Map(), loader, getCookie } = {}) {
  const events = {};
  const cookies = [];
  const scripts = [];
  const reads = [];
  let update;
  const sdk = { subscribe(name, handler) {
    assert.equal(name, "visitorConsentCollected");
    update = handler;
  } };
  const box = {
    init: { customerPrivacy: initial },
    analytics: { subscribe: (name, handler) => { events[name] = handler; } },
    browser: {
      cookie: { get(name) {
        cookies.push(name);
        if (getCookie) return getCookie(name);
        return name === "_ga" ? "GA1.2.567.890" : "GCL." + Math.floor(Date.now() / 1000) + ".Klick_123";
      } },
      localStorage: {
        getItem(key) { reads.push(key); return storage.get(key); },
        setItem(key, value) { storage.set(key, value); },
      },
    },
    window: {},
    document: {
      createElement: () => ({}),
      head: { appendChild(script) {
        scripts.push(script);
        if (loader) loader(script);
        else script.onload();
      } },
    },
  };
  if (privacy === "api") box.api = { customerPrivacy: sdk };
  if (privacy === "direct") box.customerPrivacy = sdk;
  vm.runInNewContext(source, box);
  function commands(name) {
    return Array.from(box.window.dataLayer || [], cmd => [...cmd]).filter(cmd => cmd[0] === name);
  }
  return {
    events, scripts, cookies, reads, storage, commands,
    buy: events.checkout_completed,
    change: state => update({ customerPrivacy: state }),
    debug: () => events.page_viewed({ context: { document: { location: { search: "?lxtest=1" } } } }),
    names: () => commands("event").map(cmd => cmd[1]),
  };
}

test("Ohne Freigabe bleiben Cookies, Speicher, Tag und Testereignis inaktiv", async () => {
  for (const state of [undefined, {}, { analyticsProcessingAllowed: "true" }, { marketingAllowed: true },
    { marketingAllowed: true, saleOfDataAllowed: false }, { saleOfDataAllowed: true }]) {
    const h = pixel(state);
    await h.buy(order());
    await h.debug();
    assert.deepEqual([h.cookies.length, h.reads.length, h.scripts.length, h.names().length], [0, 0, 0, 0]);
  }
  assert.deepEqual(Object.keys(pixel(both, { privacy: "missing" }).events), []);
});

test("Nur Analytics nach Freigabe, auch über api.customerPrivacy", async () => {
  const h = pixel({}, { privacy: "api" });
  h.change(analyticsOnly);
  await h.buy(order());
  assert.deepEqual(h.cookies, ["_ga"]);
  assert.deepEqual(h.names(), ["purchase"]);
  assert.deepEqual(h.commands("config").map(cmd => cmd[1]), [gaId]);
  assert.equal(h.commands("config")[0][2].client_id, "567.890");
  assert.equal(h.commands("consent")[1][2].ad_storage, "denied");
  assert.equal(h.commands("consent")[1][2].ad_user_data, "denied");
  assert.equal(h.scripts[0].referrerPolicy, "no-referrer");
  await h.debug();
  assert.deepEqual(h.names(), ["purchase", "lx_pixel_test"]);
});

test("Werbefreigabe ohne Analytics verwendet nur den Ads-Tag und sein Cookie", async () => {
  const h = pixel(adsOnly);
  await h.debug();
  await h.buy(order());
  assert.deepEqual(h.cookies, ["_gcl_aw"]);
  assert.deepEqual(h.names(), ["conversion"]);
  assert.equal(h.commands("consent")[1][2].analytics_storage, "denied");
  assert.ok(h.scripts[0].src.endsWith(adsId));
  assert.deepEqual(h.commands("config").map(cmd => cmd[1]), [adsId]);
  assert.match(h.commands("config")[0][2].page_location, /gclid=Klick_123$/);
});

test("Beide Ziele erhalten den Nettowert und dieselbe Bestell-ID, keine freien Texte", async () => {
  const h = pixel(both);
  await h.buy(order());
  const [before, grant] = h.commands("consent");
  assert.ok(Object.values(before[2]).every(value => value === "denied"));
  assert.equal(grant[2].ad_personalization, "denied");
  const [ga, ads] = h.commands("event").map(cmd => cmd[2]);
  assert.equal(ga.send_to, gaId);
  assert.equal(ads.send_to, adsId + "/FqGnCJOgvJodEKWslOND");
  for (const data of [ga, ads]) {
    assert.deepEqual([data.transaction_id, data.value, data.currency], ["123", 40, "CHF"]);
  }
  assert.equal(ga.items[0].item_id, "shopify_ZZ_10_101");
  assert.equal(ga.items[0].price, 20);
  assert.equal(ads.new_customer, false);
  assert.ok(h.commands("config").every(cmd => cmd[2].send_page_view === false));
  assert.doesNotMatch(JSON.stringify(h.commands("event")), /Kundentext|vertraulich|example.org/);
  assert.doesNotMatch(h.commands("config")[0][2].page_location, /gclid/);
});

test("Widerruf beim Cookie-Lesen sperrt ausstehende Ereignisse auch nach erneuter Freigabe", async () => {
  let finish;
  const h = pixel(analyticsOnly, { getCookie: () => new Promise(resolve => { finish = resolve; }) });
  const pending = h.buy(order());
  await pause();
  h.change({});
  h.change(analyticsOnly);
  finish("GA1.2.567.890");
  await pending;
  assert.deepEqual(h.names(), []);
  assert.equal(h.scripts.length, 0);
});

test("Widerruf beim Laden sperrt nur die betroffenen Zwecke", async () => {
  for (const [state, expected] of [[{}, []], [analyticsOnly, ["purchase"]], [adsOnly, ["conversion"]]]) {
    const h = pixel(both, { loader() {} });
    const pending = h.buy(order());
    await pause();
    h.change(state);
    h.scripts[0].onload();
    await pending;
    assert.deepEqual(h.names(), expected);
    assert.equal(h.storage.size, expected.length);
  }
});

test("Spätere Freigabe wirkt nur bei neuen Käufen, Widerruf beendet alle Zugriffe", async () => {
  const h = pixel(analyticsOnly);
  const pending = h.buy(order());
  h.change(both);
  await pending;
  assert.deepEqual(h.names(), ["purchase"]);
  await h.buy(order("222"));
  h.change({});
  await h.buy(order("333"));
  await h.debug();
  assert.deepEqual(h.names(), ["purchase", "purchase", "conversion"]);
  assert.equal(h.reads.length, 2);
  assert.ok(Object.values(h.commands("consent").at(-1)[2]).every(value => value === "denied"));
});

test("Parallele Doppelmeldung, Neuladen und Sperrmarken aus v1", async () => {
  const h = pixel(both);
  await Promise.all([h.buy(order()), h.buy(order())]);
  await h.buy(order());
  assert.deepEqual(h.names(), ["purchase", "conversion"]);
  h.storage.set("lx_kauf_234", "alt");
  const reload = pixel(both, { storage: h.storage });
  await reload.buy(order());
  await reload.buy(order("234"));
  assert.deepEqual(reload.names(), []);
  assert.equal(reload.scripts.length, 0);
});

test("Unvollständige Werte oder fehlende Bestell-ID bleiben gesperrt, Nettobetrag als Ersatz", async () => {
  const h = pixel(both);
  await h.buy(order("abc"));
  await h.buy(order("123", { order: {} }));
  await h.buy(order("123", { subtotalPrice: { amount: "3", currencyCode: "EUR" } }));
  await h.buy(order("123", { subtotalPrice: money(0) }));
  assert.equal(h.scripts.length, 0);
  await h.buy(order("123", { subtotalPrice: null }));
  assert.equal(h.commands("event")[0][2].value, 40);
});

test("Ladefehler setzt keine Sperrmarke, erneutes Kaufereignis kann laden", async () => {
  let attempts = 0;
  const h = pixel(both, { loader: script => ++attempts === 1 ? script.onerror() : script.onload() });
  await h.buy(order());
  assert.equal(h.storage.size, 0);
  await h.buy(order());
  assert.deepEqual(h.names(), ["purchase", "conversion"]);
});
