const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { test } = require("node:test");
const { Liquid } = require("./.qa/node_modules/liquidjs");

const sectionText = readFileSync(__dirname + "/sections/lx-taschen-ch.liquid", "utf8");
const schema = JSON.parse(sectionText.match(/{% schema %}([\s\S]*?){% endschema %}/)[1]);
const template = JSON.parse(readFileSync(__dirname + "/templates/collection.lx-taschen-ch.json", "utf8"));
const section = sectionText
  .replace(/{% schema %}[\s\S]*?{% endschema %}/, "")
  .replace(/{% stylesheet %}[\s\S]*?{% endstylesheet %}/, "");

const liquid = new Liquid({ strictFilters: true });
liquid.registerFilter("image_url", (image) => image?.src || "");
liquid.registerFilter("image_tag", (url) => '<img src="' + url + '" alt="Testbild">');
liquid.registerFilter("money_with_currency", (cents) => "CHF " + (cents / 100).toFixed(2));
const parsed = liquid.parse(section);
const handles = {
  bag: "umhangetasche-17-5x5x34-cm-fgack14511",
  necklace: "goldene-halskette-fga92967",
};

function product(handle, id, price, prefix = "") {
  return {
    featured_image: { src: "https://cdn.shopify.com/fixture/" + handle + ".jpg" },
    tags: ["ch-lager", "fortura"],
    variants: [{
      id, price, available: true, inventory_management: "shopify", inventory_policy: "deny", inventory_quantity: 9,
      url: prefix + "/products/" + handle + "?variant=" + id,
    }],
  };
}

function context(mode = "intro", locale = "de") {
  const prefix = locale.startsWith("fr") ? "/fr" : "";
  return {
    collection: { handle: "taschen-accessoires-schweizer-lager", title: "Pilot" },
    request: { design_mode: false, locale: { iso_code: locale } },
    routes: { root_url: prefix || "/" },
    shop: { shipping_policy: { url: "/policies/shipping-policy" } },
    cart: { currency: { iso_code: "CHF" } },
    section: { id: mode, settings: {
      mode, bag_variant_id: "55970880094593", necklace_variant_id: "55970817147265",
      bag_product: product(handles.bag, 55970880094593, 2590, prefix),
      necklace_product: product(handles.necklace, 55970817147265, 2690),
    } },
  };
}

const render = (ctx) => liquid.renderSync(parsed, ctx);
const count = (str, regex) => [...str.matchAll(regex)].length;

test("Template- und Schema-IDs sind eindeutig und die native Grid-Konfiguration bleibt erhalten", () => {
  const ids = schema.settings.map((s) => s.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.deepEqual(Object.keys(template.sections), template.order);
  assert.equal(new Set(template.order).size, template.order.length);
  assert.equal(template.sections.main.type, "main-collection");
  assert.equal(template.sections.main.settings.products_per_page, 24);
  assert.equal(template.sections.main.settings.enable_infinite_scroll, false);
  assert.equal(template.sections.main.blocks.filters.type, "filters");
  assert.equal(template.sections.main.blocks["product-card"].type, "_product-card");
  for (const name of ["lx_taschen_intro", "lx_taschen_guide"]) {
    assert.equal(template.sections[name].type, "lx-taschen-ch");
    assert.ok(Object.keys(template.sections[name].settings).every((id) => ids.includes(id)));
  }
});

test("Einstieg und Auswahlhilfe ergeben eine H1 und einen erreichbaren Grid-Sprung", () => {
  const intro = render(context("intro"));
  const guide = render(context("guide"));
  assert.equal(count(intro + guide, /<h1\b/g), 1);
  assert.match(intro, /Taschen &amp; Accessoires ab Schweizer Lager/);
  assert.match(intro, /href="#lx-taschen-ch-products"/);
  assert.match(intro, /id="lx-taschen-ch-products"/);
  assert.match(intro, /href="#lx-taschen-ch-pair"/);
  assert.match(guide, /id="lx-taschen-ch-pair"/);
  assert.equal(count(guide, /<details>/g), 3);
  assert.doesNotMatch(intro + guide, /<script|\/cart\/add/);
});

test("Die Summe und beide Preise stammen aus den ausgewählten Varianten", () => {
  assert.match(render(context("guide")), /Beide Artikel zusammen <strong>CHF 52\.80<\/strong>/);
  const ctx = context("guide");
  ctx.section.settings.bag_product.variants[0].price = 3190;
  const html = render(ctx);
  assert.match(html, /Beide Artikel zusammen <strong>CHF 58\.80<\/strong>/);
  assert.match(html, /CHF 31\.90/);
  assert.match(html, /variant=55970880094593/);
  assert.match(html, /variant=55970817147265/);
});

test("FR-CH zeigt französische Texte und setzt den Sprachpfad genau einmal", () => {
  const ctx = context("guide", "fr-CH");
  const html = render(ctx);
  assert.match(html, /Associer un sac et un accessoire/);
  assert.match(html, /Total des deux articles <strong>CHF 52\.80<\/strong>/);
  assert.ok(html.includes('href="/fr/products/' + handles.bag + '?variant=55970880094593"'));
  assert.ok(html.includes('href="/fr/products/' + handles.necklace + '?variant=55970817147265"'));
  assert.match(html, /href="\/fr\/policies\/shipping-policy"/);
  assert.doesNotMatch(html, /\/fr\/fr\/|Eine Tasche/);
});

test("Ein Bestand von null oder fehlendes Tracking blendet die Kombination samt Sprunglink aus", () => {
  for (const mode of ["intro", "guide"]) {
    const ctx = context(mode);
    ctx.section.settings.necklace_product.variants[0].inventory_quantity = 0;
    assert.doesNotMatch(render(ctx), /lx-taschen-ch-pair|CHF 52\.80/);
    ctx.section.settings.necklace_product.variants[0].inventory_quantity = 10;
    ctx.section.settings.necklace_product.variants[0].inventory_management = null;
    assert.doesNotMatch(render(ctx), /lx-taschen-ch-pair|CHF 52\.80/);
  }
});

test("Andere Märkte und fehlende Varianten zeigen keinen erfundenen Kombipreis", () => {
  const euro = context("guide");
  euro.cart.currency.iso_code = "EUR";
  assert.doesNotMatch(render(euro), /lx-taschen-ch-pair|CHF 52\.80/);
  const missing = context("guide");
  missing.section.settings.necklace_variant_id = "77";
  assert.doesNotMatch(render(missing), /lx-taschen-ch-pair|CHF 52\.80/);
});

test("Nur Pilot-Handle oder Theme-Editor zeigen den redaktionellen Einstieg", () => {
  const ctx = context("intro");
  ctx.collection.handle = "blitzversand-highlights";
  ctx.collection.title = "Ab Schweizer Lager";
  assert.match(render(ctx), /<h1>Ab Schweizer Lager<\/h1>/);
  assert.doesNotMatch(render(ctx), /Taschen ansehen/);
  assert.equal(render({ ...ctx, section: { ...ctx.section, settings: { ...ctx.section.settings, mode: "guide" } } }).trim(), "");
  ctx.request.design_mode = true;
  assert.match(render(ctx), /Taschen ansehen/);
});
