import json,re,html,collections
D=re.compile(r"\b(sinn|isch|vo|dä|fir|fer|si\b(?= (?:sinn|isch|hän))|het|hän|händ|chasch|chame|cha|nid|nöd|öppis|gäge|gäbe|düe|tüend|ds|dr|em|ere|eme|uf|ufe|us|mir|dir|dini|dine|dis|sini|sine|wo|wenn|bi|bis|zum|zur|aber|au|ou|oder|un|u|d|s|e|en|es|het's|sichts|Schwyz|Schwiiz|schwiizer|guet|schön|liecht|chli|chliini|chinder|Chind|Schueh|Farb|Grössi|Längi|wärd|wird|wärde|macht|bruucht|bruche|luegt|gäng|immer|viu|vil|nume|numme|gärn|Fuess|Füess|Tüütsli|verfiega|Monda|vun|mat|net|och|ass|kënnt|fuer|vum|sech|ieren|hir|däi|deng|kann's|eng|engem|dës|dëser|gëtt|ginn|hunn|huet|keng|méi)\b",re.I)
STARK=set('sinn isch vo dä fir hän händ chasch chame nid nöd öppis gäge uf us dini dine chinder chind schueh farb längi wärd wärde bruucht bruche luegt nume numme fuess füess tüütsli verfiega monda vun mat net och ass kënnt vum sech ieren däi deng eng engem dës dëser gëtt ginn hunn huet keng méi het guet liecht chli chliini ds dr eme ere'.split())
NORMAL=re.compile(r'\b(und|die|der|das|ist|sind|mit|für|von|aus|in|ein|eine|du|dein|deine)\b',re.I)
R=[]
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',p['descriptionHtml'])))
    t=re.sub(r'🛡️ Sorglos.*?Klarna\.','',t)
    w=[x.lower() for x in re.findall(r"[A-Za-zÄÖÜäöüéëà']+",t)]
    if len(w)<8:continue
    c=collections.Counter(x for x in w if x in STARK and x not in('mat','us','ass','net','dr','uf'));n=sum(c.values())
    if n>=2 and len(c)>=2:R.append((n/len(w),n,p['handle'],p['title'],dict(c.most_common(6)),t[:230],p['id']))
R.sort(reverse=True)
print(len(R));json.dump(R,open('dialekt.json','w'),ensure_ascii=False)
for r in R[:60]:print(f'{r[0]:.2f}',r[1],r[2][-44:],r[4],'|',r[5][:150])
