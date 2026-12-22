// Attrappe für automation/lib/bild_frage.mjs: Bildfrage ausgeschaltet (Tor-Tests der Importer ohne Bildmodell). Den echten Weg prüft automation/bild_frage_importer_test.mjs (PRUEF_BILDFRAGE=echt).
export const bildFrei = () => true;
export async function bildFrage() { return { status: 'aus', f: null, fakten: '', farben: 0, tags: [], grund: '' }; }
export async function bildTitelTor({ g }) { return { ok: true, g }; }
