import json,re,sys
D=json.load(open('en_daten.json',encoding='utf8'));a,b=int(sys.argv[1]),int(sys.argv[2]);n=int(sys.argv[3]) if len(sys.argv)>3 else 105
W=re.compile(r'^(?:Für [^.]{0,50}? (?:bietet|sorgt|eignet|ermöglicht) )|(?:ist|sind) (?:ein|eine|der|die|das) (?:ideale[rs]?|perfekte[rs]?|passende[rs]?|vielseitige[rs]?) (?:Wahl|Begleiter|Ergänzung)[^.]{0,40}|Entdecke |Diese[rs]? |Verleih deinen Nägeln [^.]{0,40}? mit ')
for i in range(a,min(b,len(D))):
    h,t,c,x=D[i];x=W.sub('',x);print(i,t,'|',c[:16],'|',x[:n])
