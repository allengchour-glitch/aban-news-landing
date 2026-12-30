// Aban Arcade ist archiviert. Keine Daten lesen, schreiben oder TURN-Zugänge ausstellen.
const arcade = /^\/api\/(arcade-online|spielserver|umleitung|versteck-gruppen|menschheit|menschheit-stimme|rift-profil)(?:\/|$)/i;
export function onRequest({ request, next }) {
  let pfad = new URL(request.url).pathname;
  try { pfad = decodeURIComponent(pfad); } catch { return next(); }
  if (!arcade.test(pfad.replace(/\/{2,}/g, "/"))) return next();
  return Response.json({offline:true, error:"Aban Arcade ist archiviert."},
    {status:410, headers:{"Cache-Control":"no-store"}});
}
