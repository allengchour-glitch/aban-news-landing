/* LuxeStyle Trichter v2, geprüfter Entwurf für Shopify-Kundenereignisse.
 * Datenschutz für dieses Pixel: Analytics erforderlich, keine Werbezwecke.
 * GA4 G-YJXJVC5KRX. Bestehende Kaufmessung separat belassen.
 */
(() => {
  "use strict";

  const gaId = "G-YJXJVC5KRX";
  const site = "https://luxestyle.ch";
  const disableKey = "ga-disable-" + gaId;
  const denied = {
    analytics_storage: "denied", ad_storage: "denied",
    ad_user_data: "denied", ad_personalization: "denied",
  };
  const granted = { ...denied, analytics_storage: "granted" };
  const sentIds = new Set();

  const directPrivacy = typeof customerPrivacy !== "undefined" ? customerPrivacy : null;
  const apiPrivacy = typeof api !== "undefined" ? api?.customerPrivacy : null;
  const privacy = typeof directPrivacy?.subscribe === "function" ? directPrivacy : apiPrivacy;
  if (typeof analytics === "undefined" || typeof privacy?.subscribe !== "function") return;

  let allowed = typeof init !== "undefined"
    && init.customerPrivacy?.analyticsProcessingAllowed === true;
  let consentVersion = 0;
  let tag = null;
  let configured = false;
  window[disableKey] = !allowed;

  function gtag() {
    window.dataLayer.push(arguments);
  }

  privacy.subscribe("visitorConsentCollected", (event) => {
    const next = event?.customerPrivacy?.analyticsProcessingAllowed === true;
    if (next === allowed) return;
    allowed = next;
    consentVersion++;
    window[disableKey] = !allowed;
    if (tag) gtag("consent", "update", allowed ? granted : denied);
  });

  function loadTag() {
    if (tag) return tag;
    window.dataLayer = window.dataLayer || [];
    gtag("consent", "default", denied);
    gtag("consent", "update", granted);
    gtag("js", new Date());
    tag = new Promise((resolve) => {
      const script = document.createElement("script");
      script.async = true;
      script.referrerPolicy = "no-referrer";
      script.src = "https://www.googletagmanager.com/gtag/js?id=" + gaId;
      script.onload = () => resolve(true);
      script.onerror = () => resolve(false);
      document.head.appendChild(script);
    });
    return tag;
  }

  function numericId(id) {
    const value = String(id ?? "");
    return value.match(/^(?:gid:\/\/shopify\/[A-Za-z]+\/)?(\d+)$/)?.[1];
  }

  function money(value) {
    const raw = value?.amount;
    if (typeof raw !== "number" && (typeof raw !== "string" || !raw.trim())) return null;
    const n = Number(raw);
    return Number.isFinite(n) && n >= 0 ? n : null;
  }

  function rounded(n) {
    return Math.round((n + Number.EPSILON) * 100) / 100;
  }

  function line(variant, quantity, total, index) {
    const pid = numericId(variant?.product?.id);
    const vid = numericId(variant?.id);
    if (!pid || !vid || !Number.isSafeInteger(quantity) || quantity <= 0 || total === null) return null;
    return {
      item_id: "shopify_ZZ_" + pid + "_" + vid,
      price: rounded(total / quantity),
      quantity,
      index,
    };
  }

  function currencyCode(currency) {
    return typeof currency === "string" && /^[A-Z]{3}$/.test(currency) ? currency : null;
  }

  function parseClient(value) {
    return String(value ?? "").match(/^GA\d+\.\d+\.(\d+\.\d+)$/)?.[1];
  }

  function parseSession(value) {
    const raw = String(value ?? "");
    return raw.match(/^GS1\.\d+\.(\d+)\./)?.[1]
      ?? raw.match(/^GS2\.\d+\.(?:[^$]+\$)*s(\d+)(?:\$|$)/)?.[1];
  }

  function cleanLocation(event, name) {
    if (name === "begin_checkout") return site + "/checkout";
    try {
      const url = new URL(event?.context?.document?.location?.href || site);
      if (url.origin === site && /^(?:\/(?:de|fr))?\/products\/[a-z\d-]+\/?$/i.test(url.pathname)) {
        return site + url.pathname;
      }
    } catch {
      // In der Messung nur geprüfte Zielpfade verwenden.
    }
    return site + (name === "add_to_cart" ? "/cart" : "/");
  }

  async function measurementIds(version) {
    for (let attempt = 0; attempt < 5 && allowed && version === consentVersion; attempt++) {
      try {
        const [client, session] = await Promise.all([
          browser.cookie.get("_ga"),
          browser.cookie.get("_ga_" + gaId.slice(2)),
        ]);
        const clientId = parseClient(client);
        const sessionId = parseSession(session);
        if (clientId && sessionId) return { clientId, sessionId };
      } catch {
        return null;
      }
      if (attempt < 4) await new Promise((resolve) => setTimeout(resolve, 150));
    }
    return null;
  }

  async function send(name, event, currency, value, items) {
    if (!allowed || !currency || value === null || !items.length || items.some((x) => !x)) return;
    if (typeof event.id !== "string" || !event.id || sentIds.has(event.id)) return;
    const version = consentVersion;
    sentIds.add(event.id);
    if (sentIds.size > 512) sentIds.delete(sentIds.values().next().value);
    const ids = await measurementIds(version);
    if (!ids || !allowed || version !== consentVersion) return;
    if (!(await loadTag()) || !allowed || version !== consentVersion) return;
    if (!configured) {
      gtag("config", gaId, {
        send_page_view: false,
        allow_google_signals: false,
        allow_ad_personalization_signals: false,
        ignore_referrer: true,
        client_id: ids.clientId,
        page_location: site + "/",
        page_referrer: site + "/",
      });
      configured = true;
    }
    gtag("event", name, {
      send_to: gaId,
      client_id: ids.clientId,
      session_id: ids.sessionId,
      page_location: cleanLocation(event, name),
      page_referrer: site + "/",
      currency,
      value: rounded(value),
      items,
    });
  }

  analytics.subscribe("product_viewed", (event) => {
    if (!allowed) return;
    const variant = event?.data?.productVariant;
    const amount = money(variant?.price);
    return send("view_item", event, currencyCode(variant?.price?.currencyCode),
      amount, [line(variant, 1, amount, 0)]);
  });

  analytics.subscribe("product_added_to_cart", (event) => {
    if (!allowed) return;
    const cart = event?.data?.cartLine;
    const amount = money(cart?.cost?.totalAmount);
    return send("add_to_cart", event, currencyCode(cart?.cost?.totalAmount?.currencyCode),
      amount, [line(cart?.merchandise, cart?.quantity, amount, 0)]);
  });

  analytics.subscribe("checkout_started", (event) => {
    if (!allowed) return;
    const checkout = event?.data?.checkout;
    const lines = checkout?.lineItems;
    const currency = currencyCode(checkout?.currencyCode);
    if (!Array.isArray(lines) || !lines.length || lines.length > 200 || !currency) return;
    let total = 0;
    const items = lines.map((li, index) => {
      const final = li?.finalLinePrice;
      const quantity = li?.quantity;
      const unit = li?.variant?.price;
      const unitAmount = money(unit);
      const amount = final
        ? (final.currencyCode === currency ? money(final) : null)
        : (unit?.currencyCode === currency && unitAmount !== null ? unitAmount * quantity : null);
      if (amount === null || !Number.isFinite(amount)) return null;
      total += amount;
      return line(li?.variant, quantity, amount, index);
    });
    return send("begin_checkout", event, currency, total, items);
  });
})();
