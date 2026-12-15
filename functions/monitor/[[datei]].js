// Die Kurzadresse bleibt die der Verkaufsseite. Unterpfade sind privat.
// Auch alte Kopien im statischen Cache dürfen hier nicht zum Zug kommen.
export function onRequest({ request }) {
  const url = new URL(request.url);
  if (url.pathname === "/monitor") {
    url.pathname = "/ki-sichtbarkeit-monitor.html";
    return Response.redirect(url.href, 301);
  }
  return new Response(null, {
    status: 404,
    headers: { "Cache-Control": "no-store", "X-Robots-Tag": "noindex" },
  });
}
