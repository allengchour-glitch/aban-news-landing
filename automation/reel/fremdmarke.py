#!/usr/bin/env python3
"""fremdmarke.py — fremde Markennamen/Logos im fertigen Reel finden (16.12.2026).

ANLASS: Das Lipliner-Reel cjreel-CJKH288803101AZ (TikTok, Metricool 471673175) zeigt bei 0,8 s und 6,0 s den Schriftzug
«julystar» auf Stift und Packung. schnitt.py liest ihn nicht (OCR eng: 0 Treffer, geneigte Schreibschrift — gemessen an
beiden Bildern in 0°/90°/270°), die Jury sah nur 0,3 s / 1,2 s / Mitte / Ende und erlaubt «Herstellernamen auf der Ware»
ausdrücklich (Note 8,0, bestanden). Hausregel: keine Fremdlogos — also eigenes Tor.

Weg: Bilder alle 0,6 s (max. 14, 480 px) → (1) OCR eng gegen die Wortliste automation/lib/fremdmarken.txt,
(2) EIN Vision-Aufruf (Gemini), der alle Markennamen/Logos auf Produkt, Verpackung und Hintergrund auflistet — unsere
eigenen Einblendungen (LUXESTYLE, Titel, CHF-Preis, «Link in Bio», luxestyle.ch, Hook) zählen nicht, reine
Produktbeschreibungen («LIP LINER», «INSTANT PEEL-OFF», «Made in China») auch nicht.

  python3 automation/reel/fremdmarke.py <reel.mp4|url> [--json]
  Exit 0 = sauber · 5 = Fremdmarke (Liste auf stdout) · 6 = Film zeigt ein anderes Produkt als das Shopbild auf der Schlusskarte
  (nur mit --karte, für Reels aus produktkarte.py) · 2 = kein Urteil (kein Schlüssel/Netz; der Aufrufer entscheidet)
  python3 automation/reel/fremdmarke.py --selbsttest   (Wortlisten-Logik, ohne Netz)
"""
import base64, json, os, re, subprocess, sys, tempfile, urllib.request
os.environ.setdefault('OMP_THREAD_LIMIT', '1')   # tesseract: 1 Thread — vier bremsen sich unter Last aus (39 s je Bild, gemessen 27.12.)

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, '..', '..'))
LISTE = os.path.join(REPO, 'automation', 'lib', 'fremdmarken.txt')
EIGEN = re.compile(r'luxe\s*style|luxestyle\.ch|link in bio|klarna|twint|gratis versand', re.I)
# Beschreibende Wörter, die ein Modell gern als «Marke» meldet, die aber keine sind
GENERISCH_WORT = re.compile(r'^(lip|liner|lipliner|lipstick|instant|peel|off|peel-off|made|in|china|new|premium|quality|waterproof|organic|'
                            r'natural|eau|de|parfum|toilette|ce|rohs|fcc|usb|led|hd|4k|1080p|smart|watch|bluetooth|wireless|cm|ml|kg|'
                            r'the|and|for|with|pro|max|mini|plus|\d+[a-z]*)$', re.I)


def generisch(n):
    """Nur Beschreibungswörter (z. B. «INSTANT PEEL-OFF», «LIP LINER», «Made in China») → keine Marke."""
    w = re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*", n)
    return bool(w) and all(GENERISCH_WORT.match(x) for x in w)


def liste():
    try:
        return [z.split('#')[0].strip().lower() for z in open(LISTE, encoding='utf-8') if z.split('#')[0].strip()]
    except OSError:
        return []


def treffer_liste(text, woerter=None):
    """Wörter aus der Liste, die (Wortgrenze, ohne Gross/Klein) im Text stehen."""
    woerter = liste() if woerter is None else woerter
    t = text.lower()
    return sorted({w for w in woerter if re.search(r'(?<![a-z0-9])' + re.escape(w) + r'(?![a-z0-9])', t)})


def marken_filtern(namen):
    """Vision-Antwort bereinigen: eigene Elemente und generische Beschreibungen raus."""
    out = []
    for n in namen:
        n = (n or '').strip().strip('«»"\'')
        if len(n) < 2 or EIGEN.search(n) or generisch(n) or re.fullmatch(r'[\d\s.,%chfCHF-]+', n):
            continue
        if n.lower() not in [x.lower() for x in out]:
            out.append(n)
    return out


def bilder(quelle, tmp, schritt=0.6, maxn=14):
    try:
        import av
        with av.open(quelle) as c:
            dauer = float(c.duration / 1e6) if c.duration else 10.0
    except Exception:
        dauer = 10.0
    n = min(maxn, max(4, int(dauer / schritt)))
    out = []
    for i in range(n):
        t = 0.05 + i * (max(dauer - 0.2, 0.5) / max(n - 1, 1))
        f = os.path.join(tmp, f'f{i:02d}.jpg')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.2f}', '-i', quelle, '-frames:v', '1', '-vf', 'scale=480:-2', '-q:v', '3', f])
        if os.path.exists(f):
            out.append((round(t, 2), f))
    return out


def ocr_text(pfade):
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return ''
    t = []
    for _, p in pfade:
        try:
            t.append(pytesseract.image_to_string(Image.open(p).convert('L'), lang='eng'))
        except Exception:
            pass
    return '\n'.join(t)


PROMPT = """Du prüfst Standbilder aus einem Werbe-Reel des Schweizer Shops LuxeStyle (Bild 1 bis {n}, zeitlich geordnet).
Finde jeden sichtbaren Schriftzug auf dem Produkt, der Verpackung, Etiketten oder im Hintergrund — auch klein, schräg oder in
Schreibschrift — und ordne ihn ein:
  "marke" = Marken-/Firmenname oder Logo-Schriftzug (Eigenname eines Herstellers/Shops, z. B. «julystar», «MISS RÔSE», «Xiaomi»),
  "handle" = Social-Media-Handle/URL, "wasserzeichen" = eingeblendetes Wasserzeichen,
  "text" = sonstiger Text (Beschreibung wie «LIP LINER», Deko-Spruch, Zahlen, Grössen).
NICHT melden: unsere Einblendungen (Schriftzug «LUXESTYLE», deutscher Titel in grauen Kästen, CHF-Preis, «Link in Bio»,
«luxestyle.ch», «Klarna & TWINT»).
Antworte NUR mit JSON: {{"funde": [{{"text": "<genau wie gelesen>", "art": "marke|handle|wasserzeichen|text", "bild": <nr>}}],
"fremdpreis": <true wenn ein Preis in fremder Währung ($, €, ¥, 元) zu sehen ist>{zusatz}}}"""
# 27.12.2026: Lieferanten hängen denselben Film an mehrere Produkte. Der Tiger-Schlüsselanhänger-Film warb für ein Set mit Igeln, eines mit
# Katzen und eines mit Baufahrzeugen. Seit das Reel mit dem Shopbild endet, lässt sich beides im SELBEN Aufruf vergleichen (keine Mehrkosten).
ZUSATZ = """, "produkt_film": "<was der Film zeigt: Art, Motiv/Modell, Farbe>", "produkt_shopbild": "<was das Shopbild in den LETZTEN Bildern
(helle Karte mit Name und Preis) zeigt: Art, Motiv/Modell>", "film_zeigt_produkt": "ja|nein|unklar"
  (ja = dieselbe Ware; andere Farbe oder Variante ist ja. nein = andere Ware oder anderes Motiv, z. B. Film zeigt einen Tiger, Shopbild zeigt
  Lastwagen. unklar = nicht zu entscheiden)"""


def _schluessel():
    for name in ('GEMINI_API_KEY', 'GEMINI_API_KEY_TEXT'):
        k = os.environ.get(name, '').strip()
        if not k and os.path.exists('/tmp/dienste.env'):
            m = re.search(r'(?m)^\s*(?:export\s+)?' + re.escape(name) + r"=['\"]?([^\s'\"]+)", open('/tmp/dienste.env').read())
            k = m.group(1) if m else ''
        if k:
            yield name, k


def vision(pfade, karte=False):
    teile = [{'text': PROMPT.format(n=len(pfade), zusatz=ZUSATZ if karte else '')}]
    for i, (t, p) in enumerate(pfade):
        teile.append({'text': f'Bild {i + 1} ({t} s):'})
        teile.append({'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(open(p, 'rb').read()).decode()}})
    body = json.dumps({'contents': [{'parts': teile}], 'generationConfig': {'temperature': 0.0, 'response_mime_type': 'application/json'}}).encode()
    modell = os.environ.get('JURY_MODELL', 'gemini-2.5-flash')
    letzter = 'kein Gemini-Schlüssel'
    for name, k in _schluessel():
        try:
            url = f'https://generativelanguage.googleapis.com/v1beta/models/{modell}:generateContent?key={k}'
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json'}), timeout=120))
            txt = j['candidates'][0]['content']['parts'][0]['text']
            return json.loads(re.search(r'\{.*\}', txt, re.S).group(0)), None
        except Exception as e:
            letzter = f'{name}: {type(e).__name__} {str(e)[:100]}'
    return None, letzter


def boegen(pfade, je=5, breite=400):
    """Bilder als höchstens 3 Streifen (je Streifen `je` Bilder nebeneinander, Nummer oben) — der Ersatzprüfer nimmt nur 3 Bilder je
    Frage. Eigene Streifen statt zweitmodell.raster(): dessen Quadrate (360 px) machen ein Hochkant-Bild 198 px schmal, Schriftzüge
    auf Stiften sind dann nicht mehr zu lesen."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    try:
        schrift = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    except OSError:
        schrift = ImageFont.load_default()
    je = max(je, -(-len(pfade) // 3)); out = []
    for a in range(0, len(pfade), je):
        ims = []
        for t, p in pfade[a:a + je]:
            im = Image.open(p).convert('RGB'); ims.append(im.resize((breite, round(im.height * breite / im.width)), Image.LANCZOS))
        bogen = Image.new('RGB', (breite * len(ims) + 6 * (len(ims) - 1), max(i.height for i in ims) + 36), 'white'); d = ImageDraw.Draw(bogen)
        for j, im in enumerate(ims):
            x = j * (breite + 6); bogen.paste(im, (x, 36)); d.text((x + 8, 3), f'Bild {a + j + 1}', fill='black', font=schrift)
        b = io.BytesIO(); bogen.save(b, 'JPEG', quality=88); out.append(b.getvalue())
    return out


def vision_ersatz(pfade, karte=False):
    """Dieselbe Frage an den Zweitprüfer (ChatGPT, dann Groq; automation/zweitmodell.py). 27.12.2026: Gemini antwortet HTTP 402 (Guthaben
    leer) — das Tor gab seither «kein Urteil», und der Motor lässt ein Reel ohne Urteil durch. Ein blindes Tor ist keines."""
    sys.path.insert(0, os.path.join(REPO, 'automation'))
    try:
        import zweitmodell
        s = boegen(pfade)
        return zweitmodell.chat_json(f'Die Standbilder sind zu {len(s)} Streifen zusammengesetzt, über jedem steht seine Nummer («Bild 1» …).\n\n'
                                     + PROMPT.format(n=len(pfade), zusatz=ZUSATZ if karte else ''), s), None
    except Exception as e:
        return None, f'Zweitprüfer: {type(e).__name__} {str(e)[:120]}'


def pruefen(quelle, karte=False):
    with tempfile.TemporaryDirectory() as tmp:
        if re.match(r'https?://', quelle):
            lokal = os.path.join(tmp, 'reel.mp4')
            subprocess.run(['curl', '-s', '-L', '--fail', '--max-time', '120', '-o', lokal, quelle])
            quelle = lokal
        pf = bilder(quelle, tmp)
        if not pf:
            return dict(ok=None, grund='keine Bilder dekodiert')
        liste_tr = treffer_liste(ocr_text(pf))
        v, fehler = vision(pf, karte); weg = 'gemini'
        if v is None:
            v, f2 = vision_ersatz(pf, karte); weg = 'zweitprüfer'; fehler = f'{fehler} · {f2}' if v is None else None
        if v is None and not liste_tr:
            return dict(ok=None, grund=fehler, ocr=liste_tr)
        funde = (v or {}).get('funde') or (v or {}).get('marken') or []
        namen = [m.get('text', '') for m in funde if isinstance(m, dict) and m.get('art', 'marke') in ('marke', 'handle', 'wasserzeichen')]
        texte = [m.get('text', '') for m in funde if isinstance(m, dict) and m.get('art') == 'text']
        marken = marken_filtern(namen + liste_tr)
        fp = bool((v or {}).get('fremdpreis'))
        marken += [t for t in marken_filtern(texte) if treffer_liste(t)]          # Listenwort, vom Modell nur als «Text» gemeldet
        passt = str((v or {}).get('film_zeigt_produkt') or '').strip().lower() if karte else ''
        return dict(ok=not marken and not fp, film_zeigt_produkt=passt, film=str((v or {}).get('produkt_film') or '')[:120],
                    shopbild=str((v or {}).get('produkt_shopbild') or '')[:120], marken=marken, fremdpreis=fp, ocr=liste_tr, sonstiger_text=texte[:8], vision=v, bilder=len(pf), pruefer=weg)


def selbsttest():
    f = 0
    def p(name, ist, soll):
        nonlocal f
        if ist != soll:
            f += 1; print('FEHLER', name, ist, '≠', soll)
    w = ['julystar', 'miss rose', 'dropshipper']
    p('julystar in OCR', treffer_liste('abc JulyStar lip', w), ['julystar'])
    p('Wortgrenze', treffer_liste('julystarx', w), [])
    p('Mehrwort', treffer_liste('MISS ROSE® matte', w), ['miss rose'])
    p('eigene raus', marken_filtern(['LUXESTYLE', 'luxestyle.ch', 'julystar', 'LIP LINER', 'Instant Peel-Off', 'CHF 17.90']), ['julystar'])
    p('doppelt', marken_filtern(['Julystar', 'julystar']), ['Julystar'])
    p('Liste geladen', 'julystar' in liste(), True)
    for z in ('', ZUSATZ):                                    # die Vorlage muss sich mit und ohne Zusatz füllen lassen
        s_ = PROMPT.format(n=3, zusatz=z); p('Vorlage füllbar', '{' in s_ and s_.rstrip().endswith('}') and ('film_zeigt_produkt' in s_) == bool(z), True)
    with tempfile.TemporaryDirectory() as t:                 # höchstens 3 Streifen, jedes Bild drin, Schrift bleibt gross genug
        from PIL import Image
        import io
        for n in (1, 4, 5, 14, 15, 17):
            pf = []
            for i in range(n):
                f_ = os.path.join(t, f'{i}.jpg'); Image.new('RGB', (480, 854), (i * 9 % 255, 90, 120)).save(f_); pf.append((i, f_))
            s = [Image.open(io.BytesIO(b)) for b in boegen(pf)]
            p(f'{n} Bilder: höchstens 3 Streifen', len(s) <= 3, True)
            p(f'{n} Bilder: alle drin', sum(round((i.width + 6) / 406) for i in s), n)
    print('SELBSTTEST', 'BESTANDEN' if not f else f'{f} FEHLER'); return 0 if not f else 1


def main():
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        print(__doc__); sys.exit(1)
    r = pruefen(a[0], '--karte' in sys.argv)
    print(json.dumps({k: v for k, v in r.items() if k != 'vision'}, ensure_ascii=False))
    sys.exit(2 if r.get('ok') is None else 5 if not r['ok'] else 6 if r.get('film_zeigt_produkt') == 'nein' else 0)


if __name__ == '__main__':
    main()
