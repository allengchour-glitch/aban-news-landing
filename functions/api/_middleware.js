// Nur die gebündelte App nutzt diesen Kanal. Die Kennzeichnung dient der
// Versionsauswahl, die einzelnen Dienste prüfen weiterhin Herkunft und Berechtigungen.
const arcade = /^\/api\/(arcade-online|spielserver|umleitung|versteck-gruppen|menschheit|menschheit-stimme|rift-profil)(?:\/|$)/i;
export function onRequest({ request, next }) {
  let pfad = new URL(request.url).pathname;
  try { pfad = decodeURIComponent(pfad); } catch { return next(); }
  if (!arcade.test(pfad.replace(/\/{2,}/g, "/"))) return next();
  const h = request.headers;
  if (h.get("X-Aban-App") === "android-1" &&
      / AbanSpiele\/1$/.test(h.get("User-Agent") || "") &&
      h.get("Sec-Fetch-Site") === "same-origin" &&
      new URL(request.url).origin === "https://abannews.com") return next();
  return Response.json({offline:true, error:"Aban Arcade ist archiviert."},
    {status:410, headers:{"Cache-Control":"no-store"}});
}
