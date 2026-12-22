// erotik_tor_test/hooks.mjs (21.12.2026, Aufbau des Prüfers R1 übernommen): Loader-Hook — ersetzt im Importer-Graph die Module mit geteiltem /tmp-Zustand durch Attrappen (kein Netz, kein Zustand).
const STUBS = new URL('./', import.meta.url).href;
const MAP = { 'groq_text.mjs': 'groq_text.mjs', 'cj_takt.mjs': 'cj_takt.mjs', 'cj_claim.mjs': 'cj_claim.mjs', ...(process.env.PRUEF_BILDFRAGE === 'echt' ? {} : { 'bild_frage.mjs': 'bild_frage.mjs' }) };
export async function resolve(specifier, context, nextResolve) {
  const base = specifier.split('/').pop();
  if (MAP[base] && context.parentURL && !context.parentURL.startsWith(STUBS)) {
    return { url: STUBS + MAP[base], shortCircuit: true };
  }
  return nextResolve(specifier, context);
}
