/* LuxeStyle Trichter DIAGNOSE (11.12.2026) — nur zum Testen, danach «Trennen» und löschen.
 * Sendet pro Seitenaufruf EIN GA4-Ereignis «lx_dbg» mit Ja/Nein-Werten (keine Personendaten),
 * und nur, wenn Shopify die Analytics-Verarbeitung erlaubt. Zeigt, woran der Trichter-Pixel scheitert.
 */
(() => {
  const gaId = "G-YJXJVC5KRX";
  const f = {};
  f.analytics = typeof analytics !== "undefined" ? 1 : 0;
  f.priv_global = typeof customerPrivacy !== "undefined" ? 1 : 0;
  f.priv_api = (typeof api !== "undefined" && api && api.customerPrivacy) ? 1 : 0;
  f.init = typeof init !== "undefined" ? 1 : 0;
  const allowed = f.init && init.customerPrivacy && init.customerPrivacy.analyticsProcessingAllowed === true;
  f.allowed = allowed ? 1 : 0;
  f.browser = typeof browser !== "undefined" ? 1 : 0;
  if (!allowed) return;
  (async () => {
    try { f.ga = (await browser.cookie.get("_ga")) ? 1 : 0; } catch (e) { f.ga = 9; }
    try { f.gs = (await browser.cookie.get("_ga_" + gaId.slice(2))) ? 1 : 0; } catch (e) { f.gs = 9; }
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
    gtag("consent", "update", { analytics_storage: "granted" });
    gtag("js", new Date());
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + gaId;
    s.onload = () => {
      gtag("config", gaId, { send_page_view: false, page_location: "https://luxestyle.ch/lxdiag" });
      gtag("event", "lx_dbg", { send_to: gaId, lx_f: Object.keys(f).map((k) => k + "=" + f[k]).join(",") });
    };
    document.head.appendChild(s);
  })();
})();
