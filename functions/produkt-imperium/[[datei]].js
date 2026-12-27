// Auch ältere Kopien der Produktquellen im Cache bleiben gesperrt.
// Öffentliche Leseproben liegen separat unter /downloads/.
export function onRequest() {
  return new Response(null, {
    status: 404,
    headers: { "Cache-Control": "no-store", "X-Robots-Tag": "noindex" },
  });
}
