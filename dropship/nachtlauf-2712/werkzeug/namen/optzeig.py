# ungewoehnliche Auswahlwerte einer Namensliste zeigen: optzeig.py r_x.json neu.txt
import json,re,sys
R=json.load(open(sys.argv[1]));I=[int(l.split('|')[0]) for l in open(sys.argv[2],encoding='utf8') if l.strip()];H={R[i][0]:i for i in I};O={}
F=r'(?:Rot|Blau|Grün|Gelb|Schwarz|Weiss|Grau|Rosa|Orange|Violett|Braun|Beige|Pink|Khaki|Lila|Gold|Silber|Türkis|Bunt|Weinrot|Dunkelblau|Hellblau|Hellgrün|Dunkelgrün|Hellgrau|Dunkelgrau|Rosenrot|Himmelblau|Armeegrün|Marineblau|Marineblau / Blau|Königsblau|Kaffeebraun|Hellrosa|Dunkelbraun|Hellbraun|Creme|Crème|Aprikose|Camel|Tarnmuster|Neongrün|Mint|Burgunderrot|Set|Hellviolett|Seeblau|Cremeweiss|Olivgrün|Minzgrün|Milchweiss|Hellgelb|Pink / Violett)'
G=re.compile(r'^(?:'+F+r'(?: (?:und|/|&|-) '+F+r'|[-/]'+F+r'|/'+F+r')*|(?:\d?X{0,3}[SML]|X{1,3}[SL]|\d+XL|Einheitsgrösse|Gross|Klein|Mittel)|[\d.,]+ ?(?:×|x) ?[\d.,]+(?: ?(?:×|x) ?[\d.,]+)? ?cm|[\d.,]+ ?(?:cm|m|ml|l|g|kg|mm|W)|\d+ (?:Stück|Stk\.?))$')
for l in open('hl/texte3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:
        o=[(n,[v for v in w if not G.match(v)]) for n,w in d['o'] if w!=['Default Title']];o=[x for x in o if x[1]]
        if o:O[H[d['h']]]=' ## '.join(n+': '+' ; '.join(w[:14]) for n,w in o)
for i in I:
    if i in O:print(i,O[i])
