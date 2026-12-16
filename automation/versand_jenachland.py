#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
versand_jenachland.py — entfernt den letzten «Lieferzeit (je nach Land)»-Block.

WARUM ES DEN NOCH GIBT: Der grosse Versandaussagen-Lauf vom 14.08.2026 hat 1'037 Produkte
auf eine Wahrheit gebracht. Am 20.08. tragen aber **1'000 weitere** denselben Baustein in
einer Variante, die das damalige Muster nicht traf — gefunden über die Klasse `ls-liefer`
statt über den Fliesstext.

WAS DARAN FALSCH IST — zwei Dinge:
1. Die Zahlen (10–18 / 8–16 Tage) gehören zu keiner der vier gültigen Stufen
   (CH-Lager 1–2 · EU-Lager 2–7 · Druck auf Bestellung 7–14 · Direktversand 10–20).
2. Schlimmer: **ALLE 1'000 versprechen eine Lieferzeit in die USA.** Der Shop hat genau
   EINEN aktiven Markt («Switzerland», Region CH) — niemand ausserhalb der Schweiz kann
   überhaupt auschecken. Die Zusage ist also nicht bloss ungenau, sie ist unerfüllbar.

WARUM PUNKTGENAU UND NICHT PER ABSATZ-TAUSCH: Der Baustein ist ein sauber geschlossenes
`<p class="ls-liefer" data-tier="…">…</p>`. Genau dieses eine Element wird ersetzt — die
Lehre vom 14.08. lautet, dass ein grober Absatz-Tausch Nachbarinformation mitreisst
(damals fast «Gratis-Versand ab CHF 50 · 30 Tage Rückgabe» bei zwei Produkten).

WARUM GEGEN LIVE: Der Export ist ein Schnappschuss, und ein Massen-Schreiber, der seine
Textbasis Stunden vor dem Schreiben einsammelt, überschreibt zwischenzeitliche Reparaturen
(Lehre 15.08.: 149 Produkte bekamen so einen längst entfernten Block zurück). Der Export
liefert hier nur die KANDIDATENLISTE; der Text kommt unmittelbar vor dem Schreiben live.

Nutzung:  DRY=1 python3 automation/versand_jenachland.py     (zeigt nur)
          python3 automation/versand_jenachland.py           (schreibt)
"""
import json, os, re, sys, time, urllib.request

SHOP  = os.environ.get('SHOPIFY_SHOP', 'au3j0y-hq.myshopify.com')
TOKEN = os.environ.get('SHOPIFY_ADMIN_TOKEN') or open('/tmp/cj_shop_token.txt').read().strip()
DRY   = os.environ.get('DRY') == '1'
CAP   = int(os.environ.get('CAP', '1200'))
LEDGER = 'dropship/_versand_jenachland.txt'
QUELLE = os.environ.get('QUELLE', '/tmp/groessen_export.jsonl')
# ⚠️ 13.09.2026: LISTE= — Produkt-IDs aus einer Datei (z. B. dropship/_klassen/usa-lieferzusage-
# im-text.txt des Objektscans). Grund: 245 Produkte trugen den Block LIVE, aber Shopifys Index
# fand sie NICHT (`id:X AND "je nach Land"` → 0, `id:X AND Solar` → 1) — die Inhalts-Suche
# ist fuer einen Teil des Bestands blind, der Objektscan nicht. Der Text kommt auch hier
# unmittelbar vor dem Schreiben live; die Liste ist nur das Sieb.
LISTE  = os.environ.get('LISTE')

STIL = ('background:#f4f6fb;border:1px solid #dde3ef;border-radius:10px;'
        'padding:10px 14px;font-size:13px;margin:0 0 14px;')

# ⚠️ 10.10.2026: Liechtenstein ist seit 09.10. Lieferland — der Zusatz lautet wie im Importer-Baustein
# (delivery_block.mjs) «Versand nur in die Schweiz und nach Liechtenstein». Ohne LI schrieb dieser Lauf am 10.10.
# 548 neue Kästen mit falscher Ausschluss-Aussage (Reparatur + Wächter: automation/lieferblock_li.py).
# Die Zuordnung folgt der bereits appliziertem Form (tier=pod / tier=direkt im Bestand),
# damit im Shop EINE Formulierung steht und nicht eine fünfte Variante entsteht.
STUFE = {
    # Druck-Stufen: die Zeit hier ist nur ein Platzhalter — neuer_block() nimmt 7–14 (Druck-Profil) bzw. 10–20 (sonst)
    # je Produkt aus druck_lieferzeit_regel.py (16.12.2026).
    'eu-druck': ('7–14 Werktage',  'Druck auf Bestellung · Versand nur in die Schweiz und nach Liechtenstein'),
    'pod':      ('7–14 Werktage',  'Druck auf Bestellung · Versand nur in die Schweiz und nach Liechtenstein'),
    'china':    ('10–20 Werktage', 'Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein'),
    'direkt':   ('10–20 Werktage', 'Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein'),
    # «standard» sind ~67 handkuratierte Altprodukte ohne Herkunftstag. Die Stufe ist nicht
    # belegbar, der alte Text sagte 8–16 Tage — also eine lange Laufzeit. Gewählt wird die
    # LÄNGSTE Zusage: wer früher liefert als versprochen, enttäuscht niemanden.
    'standard': ('10–20 Werktage', 'Versand nur in die Schweiz und nach Liechtenstein'),
}

try:  # 03.10.2026: Eimer-Etikette im gemeinsamen gql-Helfer (Regel «helfer-ohne-eimer»)
    from eimer_etikette import nachlauf as _nachlauf
except Exception:  # pragma: no cover
    def _nachlauf(d):
        return 0


def gql(q, v=None):
    req = urllib.request.Request(
        f'https://{SHOP}/admin/api/2026-01/graphql.json',
        data=json.dumps({'query': q, 'variables': v or {}}).encode(),
        headers={'X-Shopify-Access-Token': TOKEN, 'Content-Type': 'application/json'})
    for versuch in range(8):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=45))
            _nachlauf(d)
        except Exception:
            if versuch == 7: raise
            time.sleep(2 ** versuch); continue
        # ⚠️ 05.09.2026: Die OBERE Fehlerebene wurde nie gelesen. Faellt die Auth aus (die
        # Custom-App war weg, «app_not_installed»), antwortet Shopify mit `errors` und
        # `data:null` — `userErrors` ist dann leer, und der Lauf hielt das fuer Erfolg und
        # quittierte «ersetzt». Belegt an zwei POD-Produkten, die zweimal so im Ledger stehen
        # und den alten Block live weitertragen. Eine falsche Quittung ueberspringt den Fall
        # fuer immer — deshalb ist ein Abbruch hier richtig und ein stilles Weiterlaufen falsch.
        # ⚠️ 08.09.2026: Hier wurde JEDER `errors`-Block geworfen — auch eine DROSSELUNG.
        # Der Lauf ueber 996 Produkte starb dadurch mitten in der Arbeit an einem
        # `{'message': 'Throttled'}`, obwohl Shopify damit nur sagt, wie lange zu warten
        # ist. Fuenfte Fassung der Lehre «eine Warteanweisung ist kein Abbruchgrund»
        # (nach Shopify-Throttled 21.08., CJ-QPS 1600200, CJ-Eimer 23.08., Kosten-Backfill
        # 27.08.). Die Haertung von oben BLEIBT: ein totes Token, ein Rechte- oder
        # Schema-Fehler wirft weiterhin laut — nur die Drosselung wird ausgesessen.
        if d.get('errors'):
            nur_drossel = all(
                (e.get('extensions') or {}).get('code') == 'THROTTLED'
                or 'throttl' in str(e.get('message', '')).lower()
                for e in d['errors'])
            if nur_drossel and versuch < 7:
                time.sleep(4 * (versuch + 1))
                continue
            raise RuntimeError('Shopify-Fehler: ' + str(d['errors'])[:200])
        return d

BLOCK = re.compile(r'<p class="ls-liefer"[^>]*data-tier="([^"]*)"[^>]*>.*?</p>', re.S)

# ⚠️ 16.12.2026 (Folgeaufgabe 19): «7–14» gilt nur im Versandprofil «Druck auf Bestellung» (Shop-Metafeld
# luxe.druck_profil_ids); die Kasse rechnet alle übrigen Druck-Produkte 10–20. Die Spanne der Druck-Stufen kommt deshalb
# je Produkt aus automation/druck_lieferzeit_regel.py (gleiche Regel in versandaussagen_wahrheit.py, delivery_block.mjs).
DRUCK_STUFEN = ('eu-druck', 'pod')
try:
    from druck_lieferzeit_regel import profil_ids as _druck_ids, pod_spanne as _pod_spanne
except ImportError:  # pragma: no cover
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from druck_lieferzeit_regel import profil_ids as _druck_ids, pod_spanne as _pod_spanne


def neuer_block(tier, pid=None):
    """None = Druck-Mitgliedschaft unbekannt (Block nicht anfassen)."""
    zeit, zusatz = STUFE[tier]
    if tier in DRUCK_STUFEN:
        sp = _pod_spanne(pid, _druck_ids()) if pid else None
        if sp is None:
            return None
        zeit = f'{sp} Werktage'
    return (f'<p class="ls-liefer" data-tier="{tier}" style="{STIL}">'
            f'📦 <strong>Lieferzeit</strong> Schweiz: <strong>{zeit}</strong> '
            f'<span style="opacity:.7;">· {zusatz}</span></p>')

def kandidaten_live(fertig=frozenset()):
    """Kandidaten LIVE aus dem Katalog — ohne Export, ohne Verfallsdatum.

    ⚠️ 04.09.2026: Das Werkzeug las `/tmp/groessen_export.jsonl`. Die Datei ueberlebt keinen
    Container-Neustart, und der Aufseher rief den Lauf deshalb taeglich ins Leere; das Ledger
    steht seit dem 30.08. bei 1'000. Gemessen am OBJEKT tragen dagegen die ersten 600 aktiven
    Produkte den Block ALLE. Ein Werkzeug, dessen Quelle veraltet, meldet Vollzug ueber eine
    Vergangenheit — deshalb sucht es seine Kandidaten jetzt selbst.
    ⚠️ Neuimporte sind NICHT betroffen (50 neueste: 0) — die Quelle ist seit dem 14.08. dicht,
    es ist reiner Altbestand.
    """
    # ⚠️ 05.09.2026: Der Lauf paginierte den GANZEN Katalog (53'000 Produkte, descriptionHtml
    # je 100 Stueck) und endete regelmaessig mit «PAUSE (Shopify stumm)» — der Eimer traegt
    # diese Abfrage nicht. Die Inhalts-Suche liefert dieselben Kandidaten in Sekunden; sie ist
    # mit einem Unsinnswort gegengeprueft (0 Treffer), der Filter wirkt also wirklich.
    # ⚠️ 08.09.2026: Die Phrase lautete «USA: 12-22 Tage» — mit BINDESTRICH, waehrend der
    # Text einen Halbgeviertstrich traegt, und mit einem <strong> mitten zwischen «USA:» und
    # der Zahl. Gemessen findet diese Phrase 463 von 996 Produkten; 533 waren fuer den Lauf
    # unsichtbar, und er meldete «FERTIG». Gesucht wird jetzt nach «je nach Land» — genau der
    # Zeichenkette, die der lokale Test unten ohnehin verlangt, und die KEIN Tag zerschneidet.
    # Gegengeprueft: 996 Treffer (= Klassenzahl aus dem Objektscan), Unsinnswort 0.
    Q = ('query($c:String){products(first:100,after:$c,query:"status:active AND \\"je nach Land\\""){'
         'pageInfo{hasNextPage endCursor} nodes{id descriptionHtml}}}')
    ids, cur = [], None
    while len(ids) < CAP * 3:
        d = gql(Q, {'c': cur})
        pg = (d.get('data') or {}).get('products')
        if not pg:
            print('PAUSE (Shopify stumm) — kein Ergebnis ist kein Befund.'); break
        for p in pg['nodes']:
            h = p.get('descriptionHtml') or ''
            # ⚠️ 09.09.2026 — DAS LEDGER DARF HIER NICHT FILTERN. Die Abfrage oben liefert
            # ausschliesslich Produkte, die den Block LIVE noch tragen; eine Quittung fuer so
            # ein Produkt ist damit per Definition falsch. Genau daran ist die Klasse dreimal
            # als «erledigt» gemeldet worden: 1'152 Zeilen im Ledger, 1'000 Produkte live mit
            # dem Block, und der Lauf sagte «Kandidaten: 0 offen». Dieselbe Lehre wie am
            # 04.09. bei produktdetails_vereinen — **kommt die Kandidatenliste aus einer
            # LIVE-Messung, ist das Objekt die Wahrheit und der Zettel nur ein Zeugnis ueber
            # die Vergangenheit.** Geschrieben wird das Ledger weiter (als Spur), gelesen wird
            # es in diesem Modus nicht mehr.
            if 'ls-liefer' in h and 'je nach Land' in re.sub(r'<[^>]+>', ' ', h):
                ids.append(p['id'])
        if not pg['pageInfo']['hasNextPage']:
            break
        cur = pg['pageInfo']['endCursor']
        time.sleep(0.2)
    # ⚠️ 14.09.2026 — SISYPHUS-FALLE: Der Container startet ~stuendlich neu (Lehre 03.09.); der
    # Lauf schaffte 750 von 1'000 und begann nach jedem Neustart wieder VORNE (Log: dreimal
    # «… 150/1000»). Der Schwanz der Liste wurde nie erreicht — 346 Produkte trugen den Block
    # fuenf Tage nach «FERTIG». Deshalb: hinter dem zuletzt quittierten Produkt weitermachen.
    try:
        letzte = [l.split('\t')[0] for l in open(LEDGER, encoding='utf-8') if l.strip()][-1]
        if letzte in ids:
            k = ids.index(letzte) + 1
            ids = ids[k:] + ids[:k]
    except (OSError, IndexError):
        pass
    return ids


def kandidaten():
    """IDs aus dem Export — nur die Liste, der Text kommt später live."""
    if LISTE:
        ids = []
        for l in open(LISTE, encoding='utf-8'):
            t = l.strip().split()[0] if l.strip() else ''
            if t.isdigit(): ids.append('gid://shopify/Product/' + t)
            elif t.startswith('gid://shopify/Product/'): ids.append(t)
        return ids
    if QUELLE == 'live' or not os.path.exists(QUELLE):
        return kandidaten_live()
    ids = []
    for line in open(QUELLE, encoding='utf-8'):
        try: o = json.loads(line)
        except Exception: continue
        if not o.get('id', '').startswith('gid://shopify/Product/'): continue
        h = o.get('descriptionHtml') or ''
        if 'ls-liefer' in h and 'je nach Land' in re.sub(r'<[^>]+>', ' ', h):
            ids.append(o['id'])
    return ids

_FERTIG = frozenset()


def main():
    global _FERTIG
    fertig = set()
    # ⚠️ 04.09.2026: DIE ALTEN QUITTUNGEN SIND WERTLOS. 1'000 Produkte stehen seit dem 30.08.
    # als «ersetzt» im Ledger und tragen den Block LIVE weiter (5 von 5 Stichproben) — ein
    # spaeterer Schreiber hat sie zurueckgeholt. Eine falsche Quittung ueberspringt den Fall
    # fuer immer, deshalb hier derselbe Schalter wie bei den anderen Textwerkzeugen.
    if os.path.exists(LEDGER) and not os.environ.get('IGNORIERE_LEDGER'):
        fertig = {l.split('\t')[0] for l in open(LEDGER, encoding='utf-8') if l.strip()}
    _FERTIG = frozenset(fertig)
    # ⚠️ Im LIVE-Modus filtert das Ledger NICHT (siehe kandidaten_live): die Abfrage liefert
    # nur Produkte, die den Block noch tragen — jede Quittung dafuer ist falsch.
    live = bool(LISTE) or QUELLE == 'live' or not os.path.exists(QUELLE)
    offen = kandidaten() if live else [i for i in kandidaten() if i not in fertig]
    print(f"Kandidaten: {len(offen)} offen ({len(fertig)} im Ledger"
          f"{', im LIVE-Modus bewusst ignoriert' if live else ' erledigt'})")
    if not offen:
        print("FERTIG"); return

    geaendert = unklar = schon = 0
    for n, pid in enumerate(offen[:CAP], 1):
        r = gql('query($id:ID!){product(id:$id){title descriptionHtml}}', {'id': pid})
        p = (r.get('data') or {}).get('product')
        if not p:
            print(f"  ?  {pid} nicht gefunden"); continue
        alt = p['descriptionHtml'] or ''
        neu, ersetzt, ungeklaert = alt, 0, 0

        def tausche(m):
            nonlocal ersetzt, ungeklaert
            if 'je nach Land' not in m.group(0):
                return m.group(0)                      # schon repariert — nicht anfassen
            tier = m.group(1)
            if tier not in STUFE:
                ungeklaert += 1
                return m.group(0)                      # unbekannte Stufe NIE raten
            nb = neuer_block(tier, pid)
            if nb is None:
                ungeklaert += 1
                return m.group(0)                      # Druck-Profil unlesbar → nicht raten
            ersetzt += 1
            return nb

        neu = BLOCK.sub(tausche, alt)
        if ungeklaert: unklar += 1
        if not ersetzt:
            schon += 1
            # ⚠️ 05.09.2026: Diese Quittung stand VOR der DRY-Abfrage — ein Anzeigemodus
            # merkte sich damit Fortschritt und haette die Faelle fuer immer uebersprungen
            # (dieselbe Falle wie am 28.08. beim google_size_metafeld).
            if not DRY:
                open(LEDGER, 'a', encoding='utf-8').write(f"{pid}\tnichts-zu-tun\n")
            continue
        # SICHERUNG — prüft genau das, worauf es ankommt: Ausserhalb des ls-liefer-Blocks
        # darf sich kein Zeichen ändern. (Eine reine Längenprüfung wäre falsch: der neue
        # Block ist mal kürzer, mal länger als der alte, und hätte legitime Reparaturen
        # blockiert — beim ersten Testlauf traf das gleich das Slim Wallet.)
        if BLOCK.sub('§', alt) != BLOCK.sub('§', neu):
            print(f"  !  {p['title'][:40]} — Text ausserhalb des Blocks betroffen, uebersprungen")
            continue
        if DRY:
            print(f"  ~  {p['title'][:44]}")
            if n <= 2:
                m = BLOCK.search(neu)
                print(f"     neu: {re.sub(r'<[^>]+>', ' ', m.group(0)).strip()}")
        else:
            rr = gql('''mutation($in:ProductInput!){productUpdate(input:$in){
                        product{id} userErrors{field message}}}''',
                     {'in': {'id': pid, 'descriptionHtml': neu}})
            errs = (rr.get('data') or {}).get('productUpdate', {}).get('userErrors') or []
            if errs:
                print(f"  X  {p['title'][:40]}: {errs[0]['message']}"); continue
            # Quittiert wird NUR gegen einen bestaetigten Rueckgabewert — nicht gegen das
            # blosse Ausbleiben von userErrors (siehe Kommentar in gql()).
            bestaetigt = ((rr.get('data') or {}).get('productUpdate') or {}).get('product') or {}
            if not bestaetigt.get('id'):
                print(f"  X  {p['title'][:40]}: keine Bestaetigung — NICHT quittiert"); continue
            open(LEDGER, 'a', encoding='utf-8').write(f"{pid}\tersetzt\n")
        geaendert += 1
        if n % 50 == 0: print(f"  … {n}/{min(len(offen), CAP)}")
        time.sleep(1.0)                                # 1 Anfrage/s, Shopify schonen

    print(f"{'DRY ' if DRY else ''}geaendert: {geaendert} · schon-sauber: {schon} · "
          f"unklare Stufe: {unklar}")
    if geaendert == 0 and schon and not DRY:
        print("FERTIG")


if __name__ == "__main__":
    main()
