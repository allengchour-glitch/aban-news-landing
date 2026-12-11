/* LuxeStyle Trichter DIAGNOSE v2 (11.12.2026) — nur zum Testen, danach «Trennen» und löschen.
 * Sendet pro Shopify-Ereignis (product_viewed, product_added_to_cart, checkout_started) EIN GA4-Ereignis
 * «lx_ev» mit Ja/Nein-Werten zur Datenform (keine Personendaten, keine Preise), und nur, wenn Shopify die
 * Analytics-Verarbeitung erlaubt. Zeigt, ob das Ereignis kommt und warum der Trichter-Pixel es verwirft.
 */
(() => {
  const gaId = "G-YJXJVC5KRX";
  const allowed = typeof init !== "undefined" && init.customerPrivacy && init.customerPrivacy.analyticsProcessingAllowed === true;
  if (!allowed || typeof analytics === "undefined") return;
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
  gtag("consent", "update", { analytics_storage: "granted" });
  gtag("js", new Date());
  const s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + gaId;
  document.head.appendChild(s);
  gtag("config", gaId, { send_page_view: false, page_location: "https://luxestyle.ch/lxdiag" });

  const has = (v) => (v === undefined || v === null ? 0 : 1);
  function melde(name, f) {
    gtag("event", "lx_ev", { send_to: gaId, lx_name: name, lx_f: Object.keys(f).map((k) => k + "=" + f[k]).join(",") });
  }
  analytics.subscribe("product_added_to_cart", (e) => {
    const d = (e && e.data) || {};
    const cl = d.cartLine || {};
    const m = cl.merchandise || {};
    melde("add_to_cart", {
      id: has(e && e.id), cartLine: has(d.cartLine), merch: has(cl.merchandise), qty: typeof cl.quantity,
      cost: has(cl.cost), total: has(cl.cost && cl.cost.totalAmount), amount: typeof (cl.cost && cl.cost.totalAmount && cl.cost.totalAmount.amount),
      cur: has(cl.cost && cl.cost.totalAmount && cl.cost.totalAmount.currencyCode),
      vid: has(m.id), pid: has(m.product && m.product.id)
    });
  });
  analytics.subscribe("checkout_started", (e) => {
    const d = (e && e.data) || {};
    const co = d.checkout || {};
    const li = (co.lineItems && co.lineItems[0]) || {};
    melde("begin_checkout", {
      id: has(e && e.id), checkout: has(d.checkout), lines: (co.lineItems && co.lineItems.length) || 0, cur: has(co.currencyCode),
      final: has(li.finalLinePrice), qty: typeof li.quantity, vid: has(li.variant && li.variant.id), pid: has(li.variant && li.variant.product && li.variant.product.id)
    });
  });
  analytics.subscribe("product_viewed", (e) => {
    melde("view_item", { id: has(e && e.id) });
  });
})();
