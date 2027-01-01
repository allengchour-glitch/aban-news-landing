import re,html,json,glob,os
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';O={}
for f in sorted(glob.glob(B+'bruder/*.html')):
    n=os.path.basename(f)[:5];s=open(f,encoding='utf8',errors='ignore').read()
    i=s.find('<main');t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[i:] if i>0 else s,flags=re.S);t=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>','|',t)));t=re.sub(r'(\|\s*)+','|',t)
    m=re.search(r'\|([^|]+)\|[\d.,]+ €',t);g=re.search(r'Größe ?\|([^|]+)',t);h=re.search(r'\|Highlights ?\|(.*?)\|Achtung!',t) or re.search(r'\|Highlights ?\|(.*?)\|(?:Altersempfehlung|Made by)',t);a=re.search(r'Altersempfehlung: ([^|]+)',t);b=re.search(r'Artikelbeschreibung ?\|(.*?)\|Highlights',t)
    nr=re.search(r'Artikel Nr\. ?\|\s*(\d{5})',t)
    O[n]={'name':m and m.group(1).strip(),'nr':nr and nr.group(1),'g':g and g.group(1).strip(),'h':h and [x.strip() for x in h.group(1).split('|') if x.strip()],'a':a and a.group(1).strip(),'b':b and b.group(1).strip()}
json.dump(O,open(B+'bruder.json','w'),ensure_ascii=False,indent=0);print(len(O),sum(1 for o in O.values() if o['h']),[k for k,o in O.items() if not o['h']])
