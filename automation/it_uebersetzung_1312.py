#!/usr/bin/env python3
"""Italienisch (und fehlendes Französisch) für LuxeStyle einspielen — 13.12.2026.

Betreiber 13.12.: «italienisch … ja dann mach alles sauber und da it».
Quelle: Übersetzungs-Workflow schreibt /tmp/claude-0/it/out/<datei>.json (gleiche Schlüssel wie in2/).

Prüfung je Wert (fail-closed, Wert wird übersprungen):
  - gleiche HTML-Tag-Folge (Tag-Namen) wie die Quelle
  - alle Liquid-/Platzhalter-Tokens ({{ }}, {% %}, %{x}, {count}, [count]) unverändert vorhanden
  - nicht leer, nicht identisch lang-deutsch (Heuristik: >30 Zeichen und gleich der Quelle → übersprungen)

Modi:
  --pruefen            nur zählen (Default)
  --schreiben          Theme-Locales (it.json/fr.json, Live-Theme) mergen + translationsRegister für Ressourcen
  --veroeffentlichen   «it» auf der Web-Präsenz von luxestyle.ch einschalten und Sprache veröffentlichen
  --selbsttest
"""
import json, re, sys, glob, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IN = '/tmp/claude-0/it/in2'
OUT = '/tmp/claude-0/it/out'
SRC = '/tmp/claude-0/it'
TH = 'gid://shopify/OnlineStoreTheme/214565814663'
WEB_LUXESTYLE = 'gid://shopify/MarketWebPresence/70968934785'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TOK = re.compile(r'\{\{.*?\}\}|\{%.*?%\}|%\{[^}]+\}|\{[a-z_]+\}|\[[a-z_]+\]|__[A-Z_]+__', re.S)
TAG = re.compile(r'<\s*(/?)\s*([a-zA-Z0-9]+)')


def tags(s):
    return [(a, b.lower()) for a, b in TAG.findall(s or '')]


def toks(s):
    return sorted(TOK.findall(s or ''))


def gut(src, dst):
    if not isinstance(dst, str) or not dst.strip():
        return 'leer'
    if tags(src) != tags(dst):
        return 'html'
    if toks(src) != toks(dst):
        return 'platzhalter'
    if len(src) > 30 and src.strip() == dst.strip() and re.search(r'[äöüÄÖÜß]|\b(und|der|die|das|mit|für)\b', src):
        return 'unuebersetzt'
    return None


def laden():
    paare = {}
    for f in sorted(glob.glob(IN + '/*.json')):
        name = os.path.basename(f)
        o = OUT + '/' + name
        if not os.path.exists(o):
            paare[name] = (json.load(open(f)), None)
            continue
        paare[name] = (json.load(open(f)), json.load(open(o)))
    return paare


def pruefen(paare):
    ok = {}
    stat = {}
    for name, (src, dst) in paare.items():
        if dst is None:
            stat[name] = 'fehlt'
            continue
        g = {}
        fehler = {}
        for k, v in src.items():
            e = gut(v, dst.get(k))
            if e:
                fehler[e] = fehler.get(e, 0) + 1
            else:
                g[k] = dst[k]
        ok[name] = g
        stat[name] = f'{len(g)}/{len(src)} ok' + (f' {fehler}' if fehler else '')
    return ok, stat


def unflat(d):
    out = {}
    for k, v in d.items():
        cur = out
        ps = k.split('.')
        for p in ps[:-1]:
            cur = cur.setdefault(p, {})
        cur[ps[-1]] = v
    return out


def deep_merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            deep_merge(a[k], v)
        elif k not in a:
            a[k] = v
    return a


def schreiben(ok):
    from kaufwille_zeile import gql
    # 1) Theme-Locales
    for lang in ('it', 'fr'):
        neu = {}
        for name, g in ok.items():
            if name.startswith(f'theme_{lang}_'):
                neu.update(g)
        if not neu:
            continue
        fn = f'locales/{lang}.json'
        q = '''query($f:[String!]){theme(id:"%s"){files(first:2,filenames:$f){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}''' % TH
        r = gql(q, {'f': [fn]})
        c = r.get('data', r)['theme']['files']['nodes'][0]['body']['content']
        os.makedirs(REPO + '/theme_backup', exist_ok=True)
        open(f'{REPO}/theme_backup/locales__{lang}.json.vor-it-1312', 'w').write(c)
        m = re.match(r'(?s)^(\s*/\*.*?\*/\s*)?', c)
        head = m.group(0)
        d = json.loads(c[len(head):])
        vorher = json.dumps(d)
        deep_merge(d, unflat(neu))
        body = head + json.dumps(d, ensure_ascii=False, indent=2)
        r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){userErrors{filename message}}}',
                {'t': TH, 'f': [{'filename': fn, 'body': {'type': 'TEXT', 'value': body}}]})
        print(fn, len(neu), 'Schlüssel', r)
    # 2) Ressourcen (Links, Kollektionstitel, Produkte/Kollektionen, Richtlinien) → translationsRegister
    digest = {}
    for f in ('links.json', 'coll_titles.json', 'full_res.json', 'policies.json'):
        p = SRC + '/' + f
        if os.path.exists(p):
            for x in json.load(open(p)):
                for k, v in x['c'].items():
                    digest[x['id'] + '|' + k] = v['d']
    proRes = {}
    for name, g in ok.items():
        if name.startswith('theme_'):
            continue
        for k, v in g.items():
            rid, key = k.split('|', 1)
            if k not in digest:
                continue
            proRes.setdefault(rid, []).append({'key': key, 'value': v, 'locale': 'it', 'translatableContentDigest': digest[k]})
    n = fehler = 0
    for rid, trs in proRes.items():
        r = gql('mutation($r:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$r,translations:$t){userErrors{field message}}}', {'r': rid, 't': trs})
        ue = r.get('data', r)['translationsRegister']['userErrors']
        if ue:
            fehler += 1
            print('FEHLER', rid, ue[:2])
        else:
            n += len(trs)
    print('Ressourcen-Übersetzungen registriert:', n, 'Felder,', len(proRes) - fehler, 'Ressourcen ok,', fehler, 'Fehler')
    json.dump({'zeit': 'siehe git', 'felder': n, 'ressourcen': len(proRes)}, open(REPO + '/dropship/_it_uebersetzung_1312.json', 'w'))


def veroeffentlichen():
    from kaufwille_zeile import gql
    r = gql('query($i:ID!){node(id:$i){... on MarketWebPresence{alternateLocales{locale} defaultLocale{locale} subfolderSuffix domain{host}}}}', {'i': WEB_LUXESTYLE})
    n = r.get('data', r)['node']
    alt = [x['locale'] for x in n['alternateLocales']]
    print('vorher', n['domain'], n['defaultLocale'], alt)
    if 'it' not in alt:
        alt.append('it')
    r = gql('mutation($i:ID!,$w:MarketWebPresenceUpdateInput!){marketWebPresenceUpdate(webPresenceId:$i,webPresence:$w){userErrors{field message}}}',
            {'i': WEB_LUXESTYLE, 'w': {'alternateLocales': alt}})
    print(r)
    r = gql('mutation{shopLocaleUpdate(locale:"it",shopLocale:{published:true}){shopLocale{locale published} userErrors{message}}}')
    print(r)


def selbsttest():
    f = 0
    f += gut('<p>Hallo {{ x }}</p>', '<p>Ciao {{ x }}</p>') is not None
    f += gut('<p>Hallo {{ x }}</p>', '<p>Ciao</p>') != 'platzhalter'
    f += gut('<p>Hallo <b>du</b></p>', '<p>Ciao tu</p>') != 'html'
    f += gut('Versand und Rückgabe mit der Post', 'Versand und Rückgabe mit der Post') != 'unuebersetzt'
    f += gut('abc', '') != 'leer'
    f += unflat({'a.b': 1, 'a.c': 2}) != {'a': {'b': 1, 'c': 2}}
    f += deep_merge({'a': {'b': 1}}, {'a': {'b': 9, 'c': 2}}) != {'a': {'b': 1, 'c': 2}}
    print('Selbsttest', 'OK 7/7' if not f else f'ROT {f}')
    return f == 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selbsttest' in a:
        sys.exit(0 if selbsttest() else 1)
    paare = laden()
    ok, stat = pruefen(paare)
    for k, v in stat.items():
        print(k, v)
    if '--schreiben' in a:
        schreiben(ok)
    if '--veroeffentlichen' in a:
        veroeffentlichen()
