/* LuxeStyle Kaufmessung v2 – Entwurf für das bestehende Shopify-Kaufpixel.
 * Dieselben Ziele und Sperrmarken wie v1. Nur eine Fassung verbinden.
 * Vor Einsatz die freigegebenen Zwecke in Shopify und im Pixel Helper prüfen.
 */
(() => {
  "use strict";

  const gaId = "G-YJXJVC5KRX";
  const adsId = "AW-18193126949";
  const adsLabel = "FqGnCJOgvJodEKWslOND";
  const site = "https://luxestyle.ch";
  const gaEnabled = true;
  const adsEnabled = true;
  const direct = typeof customerPrivacy !== "undefined" ? customerPrivacy : null;
  const privacy = typeof direct?.subscribe === "function" ? direct
    : (typeof api !== "undefined" ? api?.customerPrivacy : null);
  if (typeof analytics === "undefined" || typeof privacy?.subscribe !== "function") return;

  // Ein neues Einwilligungsfenster darf keine ausstehenden alten Käufe freigeben.
  let gaGrant = null;
  let adsGrant = null;
  let tag = null;
  const orders = new Set();

  function gtag() {
    window.dataLayer.push(arguments);
  }

  function consent(ga, ads) {
    return {
      analytics_storage: ga ? "granted" : "denied",
      ad_storage: ads ? "granted" : "denied",
      ad_user_data: ads ? "granted" : "denied",
      ad_personalization: "denied",
    };
  }

  function updatePrivacy(state) {
    const ga = gaEnabled && state?.analyticsProcessingAllowed === true;
    const ads = adsEnabled && state?.marketingAllowed === true && state?.saleOfDataAllowed === true;
    gaGrant = ga ? (gaGrant ?? {}) : null;
    adsGrant = ads ? (adsGrant ?? {}) : null;
    window["ga-disable-" + gaId] = !ga;
    window["ga-disable-" + adsId] = !ads;
    if (tag) gtag("consent", "update", consent(gaGrant, adsGrant));
  }

  updatePrivacy(typeof init !== "undefined" ? init?.customerPrivacy : null);
  privacy.subscribe("visitorConsentCollected", (event) => updatePrivacy(event?.customerPrivacy));

  async function loadTag() {
    if (tag) return tag;
    window.dataLayer = window.dataLayer || [];
    gtag("consent", "default", consent(false, false));
    gtag("consent", "update", consent(gaGrant, adsGrant));
    gtag("js", new Date());
    tag = new Promise((resolve) => {
      const script = document.createElement("script");
      script.async = true;
      script.referrerPolicy = "no-referrer";
      script.src = "https://www.googletagmanager.com/gtag/js?id=" + (gaGrant ? gaId : adsId);
      script.onload = () => resolve(true);
      script.onerror = () => resolve(false);
      document.head.appendChild(script);
    });
    const loaded = await tag;
    if (!loaded) tag = null;
    return loaded;
  }

  function numericId(id, type) {
    if (typeof id === "number" && !Number.isSafeInteger(id)) return null;
    const value = String(id ?? "");
    const prefix = "gid://shopify/" + type + "/";
    const digits = value.startsWith(prefix) ? value.slice(prefix.length) : value;
    return /^[1-9]\d*$/.test(digits) ? digits : null;
  }

  function amount(money, currency) {
    if (money?.currencyCode && money.currencyCode !== currency) return null;
    const value = money?.amount ?? money;
    if (typeof value !== "number" && (typeof value !== "string" || !value.trim())) return null;
    const n = Number(value);
    return Number.isFinite(n) && n >= 0 ? n : null;
  }

  function rounded(value) {
    return Math.round((value + Number.EPSILON) * 100) / 100;
  }

  function item(line, index, currency) {
    const variant = line?.variant;
    const productId = numericId(variant?.product?.id, "Product");
    const variantId = numericId(variant?.id, "ProductVariant");
    const quantity = line?.quantity;
    if (!productId || !variantId || !Number.isSafeInteger(quantity) || quantity < 1) return null;
    const total = amount(line.finalLinePrice, currency);
    const unit = line.finalLinePrice == null ? amount(variant.price, currency)
      : (total === null ? null : total / quantity);
    if (unit === null) return null;
    return { item_id: "shopify_ZZ_" + productId + "_" + variantId, price: rounded(unit), quantity, index };
  }

  async function cookie(name) {
    try {
      return String(await browser.cookie.get(name) || "");
    } catch {
      return "";
    }
  }

  function clickId(value) {
    const match = value.match(/^GCL\.(\d+)\.([A-Za-z0-9_-]+)$/);
    if (!match) return "";
    const age = Date.now() / 1000 - Number(match[1]);
    return age >= 0 && age <= 30 * 86400 ? match[2] : "";
  }

  function configure(id, path, clientId) {
    const config = {
      send_page_view: false,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      ignore_referrer: true,
      page_title: "LuxeStyle",
      page_location: site + path,
      page_referrer: site + "/",
    };
    if (clientId) config.client_id = clientId;
    gtag("config", id, config);
  }

  analytics.subscribe("checkout_completed", async (event) => {
    const ga = gaGrant;
    const ads = adsGrant;
    if (!ga && !ads) return;
    const checkout = event?.data?.checkout;
    const id = numericId(checkout?.order?.id, "Order");
    if (!id || orders.has(id)) return;
    const currency = checkout.currencyCode ?? checkout.totalPrice?.currencyCode;
    if (!/^[A-Z]{3}$/.test(currency ?? "")) return;
    const tax = amount(checkout.totalTax ?? 0, currency);
    const shipping = amount(checkout.shippingLine?.price ?? 0, currency);
    const total = amount(checkout.totalPrice, currency);
    let value = amount(checkout.subtotalPrice, currency);
    if (checkout.subtotalPrice == null && total !== null && shipping !== null && tax !== null) {
      value = total - shipping - tax;
    }
    if (value === null || rounded(value) <= 0) return;

    const key = "lx_kauf_" + id;
    const gaAllowed = () => ga && ga === gaGrant;
    const adsAllowed = () => ads && ads === adsGrant;
    orders.add(id);
    let sent = false;
    try {
      try {
        if (await browser.localStorage.getItem(key)) return;
      } catch {
        // Ohne Speicher bleiben Sitzungssperre und die Bestell-ID bei Google.
      }
      if (!gaAllowed() && !adsAllowed()) return;
      const [gaCookie, adCookie] = await Promise.all([
        gaAllowed() ? cookie("_ga") : "",
        adsAllowed() ? cookie("_gcl_aw") : "",
      ]);
      if (!gaAllowed() && !adsAllowed()) return;
      if (!(await loadTag())) return;
      const purchase = { transaction_id: id, value: rounded(value), currency };
      const first = checkout.order.customer?.isFirstOrder;
      if (gaAllowed()) {
        const clientId = gaCookie.match(/^GA\d+\.\d+\.(\d+\.\d+)$/)?.[1];
        const data = { ...purchase, send_to: gaId };
        if (shipping !== null) data.shipping = rounded(shipping);
        if (tax !== null) data.tax = rounded(tax);
        if (typeof first === "boolean") data.customer_type = first ? "new" : "returning";
        if (Array.isArray(checkout.lineItems)) {
          const items = checkout.lineItems.map((line, index) => item(line, index, currency));
          if (items.length && items.every(Boolean)) data.items = items;
        }
        configure(gaId, "/bestellung-abgeschlossen", clientId);
        gtag("event", "purchase", data);
        sent = true;
      }
      if (adsAllowed()) {
        const click = clickId(adCookie);
        const data = { ...purchase, send_to: adsId + "/" + adsLabel };
        if (typeof first === "boolean") data.new_customer = first;
        configure(adsId, "/bestellung-abgeschlossen" + (click ? "?gclid=" + click : ""));
        gtag("event", "conversion", data);
        sent = true;
      }
      if (sent) {
        try {
          await browser.localStorage.setItem(key, String(Date.now()));
        } catch {
          // Die Sitzungssperre bleibt bestehen.
        }
      }
    } finally {
      if (!sent) orders.delete(id);
    }
  });

  analytics.subscribe("page_viewed", async (event) => {
    const ga = gaGrant;
    const query = event?.context?.document?.location?.search ?? "";
    if (!ga || !/[?&]lxtest=1(&|$)/.test(query)) return;
    if (!(await loadTag()) || ga !== gaGrant) return;
    configure(gaId, "/lxtest");
    gtag("event", "lx_pixel_test", { send_to: gaId, debug_mode: true, pixel_version: "kaufmessung-v2" });
  });
})();
