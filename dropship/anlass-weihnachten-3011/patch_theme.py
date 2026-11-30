# Weihnachtshinweis ab sofort für ALLE Direktversand-Ware (Betreiber «1 2 ja» 30.11.2026, über die PC-Sitzung, vom Betreiber im Chat bestätigt).
# Vorher zeigte der Block lux_anlass_hinweis den Hinweis nur auf Ware mit Tag weihnachten/geschenkwelt-*; ein Kleid mit Lieferfenster 14.–28.12. zeigte nichts.
# Neu: ohne Treffer auf ein Tag zeigt der Block den Eintrag «geschenkwelt-alle» (Anlass Weihnachten) für Ware OHNE fortura/ch-lager/blitzversand
# (die äussere unless-Klammer schliesst weiterhin profil-ch-lager, EU-Lager, Druck, Geschenkkarte aus). Zeitfenster bleibt das Metafeld (ab … Anlass-Datum),
# nach dem 24.12. verschwindet der Hinweis von selbst; der Rückbau des Metafelds bleibt bei anlass_lieferzeit_wache.py.
#   python3 patch_theme.py           # Trockenlauf
#   python3 patch_theme.py --live    # schreiben + Rücklesen
import sys, json, time, hashlib
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
import main_theme
D = '/home/user/aban-news-landing/dropship/anlass-weihnachten-3011/'
LIVE = '--live' in sys.argv
FILES = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
BLOCK = 'lux_anlass_hinweis'
MARKE = 'LX-WEIHNACHT-3011'
tid = main_theme.gid(frisch=True)
q = '''query($id:ID!,$f:[String!]){theme(id:$id){role files(filenames:$f,first:10){nodes{filename checksumMd5 body{...on OnlineStoreThemeFileBodyText{content}}}}}}'''
t = gql(q, {"id": tid, "f": FILES})['theme']
assert t['role'] == 'MAIN'

KASTEN_ANF = ('<div class="lux-anlass-hinweis" style="display:flex;align-items:flex-start;gap:.5rem;margin:.2rem 0 .6rem;padding:.6rem .8rem;'
              'background:#fff6e5;border:1px solid #f0d49b;border-radius:8px;font-size:.9rem;line-height:1.4;color:#6b4a0f;">')


def neu_liquid(alt):
    assert MARKE not in alt, 'schon gepatcht'
    a1 = "{%- assign lx_heute = 'now' | date: '%Y%m%d' | plus: 0 -%}"
    assert alt.count(a1) == 1, 'Anker 1'
    out = alt.replace(a1, a1 + "{%- assign lx_ah_gezeigt = 0 -%}")
    a2 = "{%- break -%}\n{%- endif -%}\n{%- endfor -%}\n{%- endunless -%}"
    assert out.count(a2) == 1, 'Anker 2'
    allg = (
        "{%- comment -%} " + MARKE + " (Betreiber 30.11.2026): ohne Tag-Treffer zeigt Direktversand-Ware (nicht fortura/ch-lager/blitzversand; profil-ch-lager, EU, Druck, "
        "Geschenkkarte sind oben schon ausgeschlossen) den Eintrag «geschenkwelt-alle» des Metafelds im selben Zeitfenster (ab … Anlass-Datum). Ihr Lieferfenster "
        "(9–19 Werktage nach Bearbeitung) reicht seit Ende November über den 24.12. hinaus. {%- endcomment -%}\n"
        "{%- unless lx_ah_gezeigt == 1 or lx_pt contains 'fortura' or lx_pt contains 'ch-lager' or lx_pt contains 'blitzversand' -%}\n"
        "{%- for lx_h in lx_ah.hinweise -%}\n"
        "{%- assign lx_hd = lx_h.datum | plus: 0 -%}{%- assign lx_hab = lx_h.ab | plus: 0 -%}{%- assign lx_hk = lx_h.kipptag | plus: 0 -%}{%- assign lx_hs = lx_h.schnell_bis | plus: 0 -%}\n"
        "{%- if lx_h.tag == 'geschenkwelt-alle' and lx_h.anlass == 'Weihnachten' and lx_heute >= lx_hab and lx_heute <= lx_hd -%}\n"
        + KASTEN_ANF + "\n"
        "<span style=\"font-size:1.1rem;\" aria-hidden=\"true\">⏰</span>\n"
        "<span>{%- if lx_heute >= lx_hk -%}<strong>Kommt erst nach {{ lx_h.anlass }} ({{ lx_h.datum_text }}) an</strong> &ndash; Direktversand aus Asien.{%- else -%}"
        "<strong>Lieferung vor {{ lx_h.anlass }} ({{ lx_h.datum_text }}) nicht garantiert</strong> &ndash; Direktversand aus Asien.{%- endif -%}\n"
        "{%- if lx_h.link != blank and lx_heute <= lx_hs -%}<br><a href=\"{{ lx_h.link }}\" style=\"color:#6b4a0f;font-weight:600;text-decoration:underline;\">"
        "{% if lx_h.mit_datum %}Rechtzeitig vor {{ lx_h.anlass }}: {% else %}Am schnellsten: {% endif %}{{ lx_h.link_text | default: 'Ware ab Schweizer Lager' | escape }} &rarr;</a> "
        "<span style=\"color:#8a6a2f;\">{% if lx_h.mit_datum %}bestellt bis {{ lx_h.schnell_bis_text }}{% else %}das genaue Lieferdatum zeigt die Kasse{% endif %}</span>{%- endif -%}\n"
        "<br><a href=\"/products/luxestyle-gutschein\" style=\"color:#6b4a0f;font-weight:600;text-decoration:underline;\">Oder die Geschenkkarte &ndash; kommt sofort per E-Mail &rarr;</a>\n"
        "</span>\n</div>\n{%- break -%}\n{%- endif -%}\n{%- endfor -%}\n{%- endunless -%}\n")
    ersatz = "{%- assign lx_ah_gezeigt = 1 -%}{%- break -%}\n{%- endif -%}\n{%- endfor -%}\n" + allg + "{%- endunless -%}"
    return out.replace(a2, ersatz)


neu = {}
for n in t['files']['nodes']:
    raw = n['body']['content']; fn = n['filename']
    open(D + fn.replace('/', '__') + '.vor-3011', 'w').write(raw)
    s = raw.index('{', raw.index('*/')) if raw.lstrip().startswith('/*') else raw.index('{')
    d = json.loads(raw[s:])
    # Block finden (Pfad kann je Vorlage anders heissen)
    def finde(o, pfad=''):
        if isinstance(o, dict):
            if BLOCK in o and isinstance(o[BLOCK], dict) and 'settings' in o[BLOCK]:
                yield pfad, o[BLOCK]
            for k, v in o.items():
                yield from finde(v, pfad + '/' + k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from finde(v, pfad + f'[{i}]')
    treffer = list(finde(d))
    assert len(treffer) == 1, (fn, len(treffer))
    pfad, blk = treffer[0]
    alt = blk['settings']['custom_liquid']
    neu_l = neu_liquid(alt)
    out = None
    for ea in (False, True):
        a_enc = json.dumps(alt, ensure_ascii=ea); n_enc = json.dumps(neu_l, ensure_ascii=ea)
        if raw.count(a_enc) == 1:
            out = raw.replace(a_enc, n_enc); break
    assert out is not None, f'{fn}: Block im Rohtext nicht eindeutig auffindbar'
    s2 = out.index('{', out.index('*/')) if out.lstrip().startswith('/*') else out.index('{')
    json.loads(out[s2:])
    print(fn, len(raw), '->', len(out), '| Pfad', pfad)
    neu[fn] = (raw, out)
if not LIVE:
    print('TROCKEN'); sys.exit()
m = '''mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}'''
for fn, (raw, out) in neu.items():
    print(fn, gql(m, {"id": tid, "f": [{"filename": fn, "body": {"type": "TEXT", "value": out}}]}))
alle_ok = True
for fn, (raw, out) in neu.items():
    ok = False
    for i in range(6):
        time.sleep(4)
        tt = gql(q, {"id": tid, "f": [fn]})['theme']['files']['nodes'][0]['body']['content']
        if tt == out: ok = True; break
    print('rücklesen', fn, ok); alle_ok &= ok
    open(D + fn.replace('/', '__') + '.nach-3011', 'w').write(out)
sys.exit(0 if alle_ok else 3)
