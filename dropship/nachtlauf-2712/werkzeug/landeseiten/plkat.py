import json,re
A=[json.loads(l) for l in open('frisch4.jsonl',encoding='utf8') if '"handle"' in l]
B=[a for a in A if 'Stuffed Animals' in ((a.get('category') or {}).get('fullName') or '')]
R=[(r'^lenkradbezug','vp-1-5-4-18','8464',[]),(r'^wandtuch','hg-3-4-1','500045',['sort-wanddeko']),(r'weihnachtsbaumdecke','hg-3-58-2','5504',['sort-saison-weihnachtsdeko']),(r'^decke mit|kuscheldecke','hg-15-1-4','1985',['sort-decken-plaids']),(r'etui','os-3-16','3062',['sort-schreibwaren-stifte']),(r'schlüsselanhänger','aa-4-1','175',['sort-schluessel-taschenanhaenger']),(r'mütze aus plüsch','aa-2-17','173',[]),(r'lauflernschuh','aa-8-2','187',['sort-kinder-lauflernschuhe']),(r'taschen-set','aa-5-4','3032',['sort-damen-umhaengetaschen']),(r'ohrenwärmer','aa-2-12','6238',['sort-damen-handschuhe']),(r'bodenkissen|sitzkissen','hg-3-15','4453',[])]
G={};
for l in open('gtax.txt'):
    m=re.match(r'^(\d+) - (.*)',l)
    if m:G[m.group(1)]=m.group(2).strip()
kat=[];plus=[];minus=[];tier=[]
for a in B:
    t=a['title'].lower();hit=None
    for r,i,g,tg in R:
        if re.search(r,t):hit=(i,g,tg);break
    if hit:
        kat.append({'h':a['handle'],'alt':a['category']['fullName'],'id':hit[0],'g':hit[1]});minus.append([a['handle'],[x for x in a['tags'] if x in('sort-pluesch-kuscheltiere','sort-puppen','sort-kinder-baby')]]);
        if hit[2]:plus.append([a['handle'],hit[2]])
        print(a['title'][:50],'|',G.get(hit[1],'?')[-40:],hit[2])
    elif 'schlafsack' in t or 'countdownkalender' in t:print('einzeln',a['handle'],a['title'])
    elif 'sort-pluesch-kuscheltiere' not in a['tags']:tier.append(a['handle'])
print(len(B),'kat',len(kat),'neu in Plüsch',len(tier));json.dump(kat,open('pl_kat.json','w'),ensure_ascii=False);json.dump({'plus':plus,'minus':minus,'tier':tier},open('pl_tag.json','w'),ensure_ascii=False)
