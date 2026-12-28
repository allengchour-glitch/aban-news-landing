// Fragt Gemini nach einer Bildkritik: node kritik.mjs <frage.md> <bild1.jpg> [bild2.jpg ...]
// Schlüssel nur aus der Umgebung (GEMINI_API_KEY, Ersatz GEMINI_API_KEY2). Gibt die Antwort als Text aus, nie den Schlüssel.
import fs from 'fs';
const [, , frage, ...bilder] = process.argv, schluessel = [process.env.GEMINI_API_KEY, process.env.GEMINI_API_KEY2].filter(Boolean);
const modelle = (process.env.MODELLE || 'gemini-3.1-pro-preview,gemini-3.8-flash,gemini-flash-lite-latest').split(',');
if (!schluessel.length) { console.error('Kein Gemini-Schlüssel in der Umgebung.'); process.exit(3); }
const parts = [{ text: fs.readFileSync(frage, 'utf8') }]; bilder.forEach((b, i) => parts.push({ text: `Bild ${i + 1}:` }, { inline_data: { mime_type: 'image/jpeg', data: fs.readFileSync(b).toString('base64') } }));
for (const m of modelle) for (const [i, k] of schluessel.entries()) {
  try {
    const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, { method: 'POST', signal: AbortSignal.timeout(170000), headers: { 'content-type': 'application/json', 'x-goog-api-key': k }, body: JSON.stringify({ contents: [{ role: 'user', parts }], generationConfig: { maxOutputTokens: 16000, temperature: .4 } }) });
    const j = await r.json().catch(() => ({})), t = (j.candidates?.[0]?.content?.parts || []).filter(p => !p.thought).map(p => p.text || '').join('').trim();
    if (r.ok && t) { console.log(`Modell ${m}, Eingabe ${j.usageMetadata?.promptTokenCount}, Ausgabe ${j.usageMetadata?.candidatesTokenCount}, gedacht ${j.usageMetadata?.thoughtsTokenCount || 0} Tokens\n\n${t}`); process.exit(0); }
    console.error(`${m}, Schlüssel ${i + 1}: HTTP ${r.status} ${j.error?.status || j.candidates?.[0]?.finishReason || 'leer'}`);
  } catch (e) { console.error(`${m}, Schlüssel ${i + 1}: ${e.name}`); }
}
process.exit(1);
