#!/usr/bin/env python3
"""bauen.py: erzeugt neu/ aus alt/ (jede Ersetzung muss genau einmal treffen). Kein Netz, kein Schreiben in den Shop."""
import os
H = os.path.dirname(os.path.abspath(__file__))


def lies(p):
    return open(os.path.join(H, "alt", p), encoding="utf-8", newline="").read()


def baue(quelle, ziel, paare):
    t = lies(quelle)
    for a, b in paare:
        assert t.count(a) == 1, (quelle, t.count(a), a[:80])
        t = t.replace(a, b)
    open(os.path.join(H, "neu", ziel), "w", encoding="utf-8", newline="").write(t)
    print(ziel, len(t.encode()), "Bytes")
    return t


V640 = [
    # Nur für ein gewähltes Foto (:not): Ein gewählter Text muss über anderen Texten bleiben, sonst zieht der Finger den falschen (beide starten an derselben Stelle; vom Prüfer 22.12. gemessen).
    # Am Bildschirm hebt das Original die gewählte Ebene über alle anderen; das eben eingefügte Foto deckte den Text dort weiter zu, obwohl die Druckdatei stimmt.
    ("    '.lsp6-layer.sel{z-index:600!important}',\n", "    '.lsp6-layer.sel{z-index:600!important}.lsp6-layer.sel:not(.lsp6-text-layer)~.lsp6-text-layer{z-index:601!important}',\n"),
    ("el('div', { class: 'lsp6-layer', 'data-lid': e.id })", "el('div', { class: 'lsp6-layer' + (e.type === 'text' ? ' lsp6-text-layer' : ''), 'data-lid': e.id })"),
    ("  var VERSION = '6.4.0';", "  var VERSION = '6.4.0-lx1';   // 22.12.2026: 6.4.0 + Foto unter Text (ebeneHinzufuegen) + Weiss auf dunklem Stoff (standardTextFarbe)"),
    ("      ebenenAktiv().push(e);\n",
     "      // lx1: Ein neues Foto liegt unter den vorhandenen Texten (vorher deckte es sie auch in der Druckdatei zu); alles andere kommt wie bisher nach oben.\n"
     "      var liste = ebenenAktiv(), platz = liste.length;\n"
     "      if (e.type === 'image') for (var n = 0; n < liste.length; n++) if (liste[n].type === 'text') { platz = n; break; }\n"
     "      liste.splice(platz, 0, e);\n"),
    ("    function neuerText() {",
     "    /** lx1: Vorgabe für einen NEUEN Text: Weiss, wenn es auf der bekannten Farbe der gewählten Ausführung besser lesbar ist, sonst #111111. Gesetzte Texte bleiben. */\n"
     "    function standardTextFarbe() {\n"
     "      var rgb = hexZuRgb(st.pfVariante != null && karte.farbeVon ? karte.farbeVon[st.pfVariante] : null);\n"
     "      if (!rgb) return '#111111';\n"
     "      var stoff = leuchtdichte(rgb[0], rgb[1], rgb[2]);\n"
     "      return kontrastVerhaeltnis(1, stoff) > kontrastVerhaeltnis(leuchtdichte(17, 17, 17), stoff) ? '#ffffff' : '#111111';\n"
     "    }\n"
     "    function neuerText() {"),
    ("font: SCHRIFTEN[0].css, color: '#111111', cx: 0.5, cy: 0.42", "font: SCHRIFTEN[0].css, color: standardTextFarbe(), cx: 0.5, cy: 0.42"),
]
# Die Tasse trägt eine eigene, verkleinerte Fassung. Ihre Karten kennen keine Stofffarbe (immer weiss), darum nur Punkt 1.
TASSE = [
    (".lsp6-layer.sel{z-index:600!important}", ".lsp6-layer.sel{z-index:600!important}.lsp6-layer.sel:not(.lsp6-text-layer)~.lsp6-text-layer{z-index:601!important}"),
    ('class:"lsp6-layer","data-lid":e.id', 'class:"lsp6-layer"+(e.type==="text"?" lsp6-text-layer":""),"data-lid":e.id'),
    ('VERSION="6.4.0-tasse.1"', 'VERSION="6.4.0-tasse.1-lx1"'),
    ("reviewAenderung(),ebenenAktiv().push(e),knotenBauen(e)",
     'reviewAenderung();var liste=ebenenAktiv(),platz=liste.length;if(e.type==="image"){for(var n=0;n<liste.length;n++)if(liste[n].type==="text"){platz=n;break}}liste.splice(platz,0,e),knotenBauen(e)'),
]
KOPF_ALT = """      <script src="{{ 'lspod-designer-v5-safe.js' | asset_url }}" defer></script>
    {%- endif -%}
"""
KOPF_NEU = KOPF_ALT.replace("    {%- endif -%}\n", """      {%- comment -%} LX-EDITOR-2212 (22.12.2026): Gestalter 6.4.0 + zwei Korrekturen (neues Foto liegt unter dem Text; Weiss als Vorgabe auf dunklem Stoff). Läuft vor dem Skript der Beschreibung, dessen Doppelstart-Sperre greift. Nur für genau diese Fassungen. Rückweg: dropship/theme-2212/editor/einspielen.py --zurueck {%- endcomment -%}
      {%- if product.description contains '/lspod-designer-v6-6.4.0-tasse1-' -%}
        <script src="{{ 'lspod-designer-v6-6.4.0-tasse1-lx1.js' | asset_url }}" defer></script>
      {%- elsif product.description contains '/lspod-designer-v6-6.4.0.js' -%}
        <script src="{{ 'lspod-designer-v6-6.4.0-lx1.js' | asset_url }}" defer></script>
      {%- endif -%}
    {%- endif -%}
""")

if __name__ == "__main__":
    a = baue("lspod-designer-v6-6.4.0.js", "lspod-designer-v6-6.4.0-lx1.js", V640)
    baue("lspod-designer-v6-6.4.0-tasse1.js", "lspod-designer-v6-6.4.0-tasse1-lx1.js",
         TASSE + [("\n//# sourceMappingURL=/s/files/1/0943/6856/3585/files/lspod-designer-v6-6.4.0-tasse1-8f061ce4cfe119ca.js.map", "")])
    baue("layout__theme.liquid", "layout__theme.liquid", [(KOPF_ALT, KOPF_NEU)])
