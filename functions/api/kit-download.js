// Cloudflare Pages Function — GET /api/kit-download?session_id=cs_...&slug=...
// Gibt den Kit-Download erst frei, NACHDEM die Stripe-Zahlung serverseitig
// verifiziert wurde. Dateiname ist mit DOWNLOAD_SALT gehasht (unrätbar).
// Env (Pages-Projekt): STRIPE_API_KEY (geheim), DOWNLOAD_SALT (geheim).
// ASSETS stellt Cloudflare Pages bereit; HEAD prüft Verfügbarkeit, nicht ZIP-Inhalte.

const SECURITY = {
  "Access-Control-Allow-Origin": "*",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
  "Cache-Control": "no-store",
  "Content-Type": "application/json; charset=utf-8",
};

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: SECURITY });
}

async function dlHash(slug, salt) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${slug}:${salt}`));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 24);
}

export async function onRequestGet(context) {
  const { request, env } = context;
  const key = (env.STRIPE_API_KEY || "").trim();
  // Derselbe normalisierte Salt wie beim Paketbau; ohne ihn gibt es keinen
  // belegten Dateinamen. Niemals einen scheinbar fertigen Link berechnen.
  const salt = (env.DOWNLOAD_SALT || "").trim();
  const assets = env.ASSETS;
  if (!key || !salt || !assets || typeof assets.fetch !== "function") {
    return json({ error: "Download derzeit nicht verfügbar. Bitte den Support kontaktieren." }, 503);
  }

  const params = new URL(request.url).searchParams;
  const ids = params.getAll("session_id");
  const expected = params.getAll("slug");
  const productCode = /^[A-Za-z0-9][A-Za-z0-9_-]*$/;
  if (ids.length !== 1 || !/^cs_[A-Za-z0-9_]+$/.test(ids[0])) {
    return json({ error: "Ungültige Session." }, 400);
  }
  // Ältere Rückkehrlinks enthalten nur die Bestellkennung.
  if (expected.length > 1 || (expected.length === 1 && !productCode.test(expected[0]))) {
    return json({ error: "Ungültige Produktkennung." }, 400);
  }
  const id = ids[0];

  let session;
  const controller = new AbortController();
  let timeout;
  const deadline = new Promise((_, reject) => {
    timeout = setTimeout(() => {
      controller.abort();
      reject(new Error("Zahlungsprüfung abgelaufen"));
    }, 8000);
  });
  try {
    const r = await Promise.race([fetch(`https://api.stripe.com/v1/checkout/sessions/${id}`, {
      headers: { Authorization: `Bearer ${key}` },
      signal: controller.signal,
    }), deadline]);
    if (r.status === 404) return json({ error: "Zahlung nicht gefunden." }, 404);
    if (!r.ok) return json({ error: "Zahlung derzeit nicht prüfbar. Bitte später erneut prüfen." }, 503);
    session = await Promise.race([r.json(), deadline]);
    // Nur dokumentierte Stripe-Statuswerte erlauben eine Zahlungsentscheidung.
    // Eine defekte Antwort darf keinen fehlgeschlagenen Kauf vortäuschen.
    if (!session || typeof session !== "object" || Array.isArray(session) || session.id !== id
        || !["paid", "unpaid", "no_payment_required"].includes(session.payment_status)) {
      return json({ error: "Verifizierung fehlgeschlagen." }, 502);
    }
  } catch (e) {
    return json({ error: "Verifizierung fehlgeschlagen." }, 502);
  } finally {
    clearTimeout(timeout);
  }

  if (session.payment_status !== "paid") return json({ error: "Zahlung nicht abgeschlossen.", status: session.payment_status }, 402);
  const slug = (session.metadata && session.metadata.slug) || "";
  if (typeof slug !== "string" || !productCode.test(slug)) {
    return json({ error: "Kein gültiges Produkt zugeordnet.", code: "product_unassigned" }, 422);
  }
  // Das Rückkehrziel darf die Freigabe nur einschränken. Für die Datei
  // zählt ausschliesslich das Produkt aus der bestätigten Stripe-Sitzung.
  if (expected.length && expected[0] !== slug) {
    return json({ error: "Produkt und Bestellung stimmen nicht überein.", code: "product_mismatch" }, 409);
  }

  const url = `/downloads/kits/${await dlHash(slug, salt)}.zip`;
  // Erst nach bestätigter Zahlung intern nur die Dateiköpfe prüfen. Keine
  // ZIP-Inhalte laden und weder Stripe-Zugang noch Käufer-Cookies weitergeben.
  const fileController = new AbortController();
  let fileTimeout;
  try {
    const deadline = new Promise((_, reject) => {
      fileTimeout = setTimeout(() => { fileController.abort(); reject(new Error("Dateiprüfung abgelaufen")); }, 4000);
    });
    const file = await Promise.race([assets.fetch(new Request(new URL(url, request.url), {
      method: "HEAD", redirect: "manual", signal: fileController.signal,
    })), deadline]);
    const type = (file.headers.get("Content-Type") || "").split(";", 1)[0].trim().toLowerCase();
    const size = file.headers.get("Content-Length");
    if (file.status !== 200 || !["application/zip", "application/x-zip-compressed", "application/octet-stream"].includes(type)
        || (size !== null && (!/^\d+$/.test(size) || Number(size) < 22))) {
      return json({ code: "file_unavailable", error: "Die bezahlte Datei ist derzeit nicht verfügbar. Bitte nicht nochmals kaufen und den Support kontaktieren." }, 503);
    }
  } catch {
    return json({ code: "file_unavailable", error: "Die bezahlte Datei ist derzeit nicht prüfbar. Bitte später erneut prüfen oder den Support kontaktieren." }, 503);
  } finally {
    clearTimeout(fileTimeout);
  }
  return json({ ok: true, slug, url });
}

export function onRequestOptions() {
  return new Response(null, { status: 204, headers: SECURITY });
}
