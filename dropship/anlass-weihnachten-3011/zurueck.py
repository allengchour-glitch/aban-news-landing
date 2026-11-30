# Rücknahme des allgemeinen Weihnachtshinweises (30.11.2026): stellt die drei Produktvorlagen aus den Sicherungen *.vor-3011 wieder her.
# Nur, wenn die Live-Datei noch GENAU dem Stand nach dem Patch (*.nach-3011) entspricht — sonst Abbruch (nie über spätere Änderungen schreiben).
#   python3 zurueck.py          # Trockenlauf
#   SCHARF=1 python3 zurueck.py
import sys, os, time
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
import main_theme
D = '/home/user/aban-news-landing/dropship/anlass-weihnachten-3011/'
tid = main_theme.gid(frisch=True)
FILES = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
q = '''query($id:ID!,$f:[String!]){theme(id:$id){role files(filenames:$f,first:10){nodes{filename body{...on OnlineStoreThemeFileBodyText{content}}}}}}'''
m = '''mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}'''
t = gql(q, {"id": tid, "f": FILES})['theme']; assert t['role'] == 'MAIN'
plan = []
for n in t['files']['nodes']:
    fn = n['filename']; live = n['body']['content']; k = D + fn.replace('/', '__')
    nach = open(k + '.nach-3011').read(); vor = open(k + '.vor-3011').read()
    if live != nach:
        print(fn, 'ABBRUCH: Live-Datei wurde nach dem Patch geändert — nichts geschrieben'); sys.exit(2)
    plan.append((fn, vor))
    print(fn, 'bereit zur Rücknahme')
if os.environ.get('SCHARF') != '1':
    print('TROCKEN'); sys.exit()
for fn, vor in plan:
    print(fn, gql(m, {"id": tid, "f": [{"filename": fn, "body": {"type": "TEXT", "value": vor}}]}))
    for i in range(6):
        time.sleep(4)
        if gql(q, {"id": tid, "f": [fn]})['theme']['files']['nodes'][0]['body']['content'] == vor:
            print('rücklesen', fn, True); break
    else:
        print('rücklesen', fn, False)
