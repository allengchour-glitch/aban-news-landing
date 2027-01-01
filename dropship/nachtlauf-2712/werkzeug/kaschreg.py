# Kaschmir-Behauptungen in Beschreibungen durch ehrliche Angaben ersetzen: kasch(html) -> html
import re
K=r'(?:Kaschmir|Cashmere|Kashmir)'
A=r'(?:(?:rein(?:em|es|er)?|Rein(?:es)?|fein(?:em|er|es|ste[mr])?|Feines|hochwertig(?:em|er|es|en)|Hochwertige[rs]?|weich(?:em|er|es)|Weiches|dünn(?:em|er|e)|Dünne|edlem|wärmendem|warme[ms]|Warmes|solide[mn]|zu|\d+(?:[.,]\d+)?(?: ?%)?(?: ?(?:–|-|bis) ?\d+)? ?%|100) )*'
S='[- ‑]?'
SCHUTZ=[r'(?:[Ff]aux|[Ii]mit\w*|[Kk]unst|[Kk]ünstlich\w*)'+S+r'(?:'+K+r'|kaschmir)\w*',K+S+r'(?:Optik|Look|Gefühl|[äÄ]hnlich\w*|[Aa]rtig\w*|Print\w*|Ästhetik|Matt-Finish)',r'kaschmir'+S+r'(?:ähnlich|artig)\w*',r'an '+K+' erinnert',r'(?:wie|von|Eigenschaften von|Imitat von) '+K+r'(?= ?(?:\.|,|nachahm|mit|beschrieben|anfühlt|sich|Dank|und wirkt))',r'Kaschmirbl\w+(?:-\w+)*',r'Kaschmirball-Stiefel']
R=[(r'Teddy-'+K,'Teddy-Plüsch'),(r'Lammkaschmir-Futter','Teddy-Futter'),(r'Lammkaschmir','Teddy-Fleece'),(r'Kaninchenkaschmir','Plüsch'),(r'Mink-Cashmere-Futter','Plüschfutter'),(r'Kaschmir-Plüsch','Plüsch'),(r'Schafleder \('+K+r'\)','Schafleder'),(r'weichem Kaschmir \(Schafleder\)','weichem Schafleder'),(r'Wildlederimitat \('+K+r'\)','Wildlederimitat'),
(r'Kaschmir-Baumwollfutter|Kaschmirfutter(?=s?\b)|Kaschmir'+S+'Fütterung|Cashmere'+S+'Füllung|Futter aus Kaschmir','Fleecefutter'),(r'gepolstert mit Kaschmir','gepolstert mit weichem Fleece'),
(r'Verbund-Kaschmir-Schlingenstoff','Schlingenplüsch'),(r'Kaschmir-Schnitttechnologie','feinem Flor'),(r'Kaschmirproteinfasern','weichen Fasern'),
(r'Woll-Kaschmir-Mischung|Kaschmir-Woll-Mischung|Wolle/Kaschmir-Mischung','Wollmischung'),(r'Woll- oder Kaschmir-(Material|Mischung)',r'Woll-\1'),(r'Wolle (?:oder|und) Kaschmir','Wolle'),(r'(Baumwoll|Polyester|Acryl)-Kaschmir-(Gemisch|Mischung)',r'\1-\2'),(r'Kaschmir-Baumwoll-?[Mm]ischung','Baumwollmischung'),(r'Kaschmir-Spandex-Mischgewebe','Mischgewebe mit Spandex'),
(r'(Acryl|Polyester|Baumwolle) und '+K,r'\1'),(r'Kaschmir und (Spandex|Baumwolle|Wolle|Polyester)',r'\1'),(r'Polyester, Kaschmir','Polyester'),(r'Chenille und Kaschmirwolle','Chenille'),
(r',? (?:und|mit) Kaschmir-?[Aa]nteil(?: \d+ ?%)?',''),(r'(?:[Kk]aschmir-?[Aa]nteil) ?\d+(?: ?%)?','weiches Mischgewebe'),(r'Kaschmir-Einsatz','weichem Einsatz'),(r'(?<=[Aa]us )(?:Kaschmirwolle|Cashmere'+S+'Wolle|Kaschmir'+S+'Wolle)(?!stoff)','weichem Strick'),(r'Kaschmirwolle|Cashmere'+S+'Wolle|Kaschmir'+S+'Wolle(?!stoff)','Weicher Strick'),(K+S+'Wollstoff','Wollstoff'),(K+'mischung','Mischgewebe'),(r'Kaschmirschal','Schal'),(K+S+'Detail','Weiches Futter'),(r'mit Kaschmir- und Samtanteil','mit Samtanteil'),(r' und '+K+'-Mischungen',''),(r'Bambus(?:faser)?-'+K,'Bambus-Mischgewebe'),(r'Kaschmirgarn','Garn'),(r'Kaschmir-Derivate','Kaschmir-Imitate'),(r'Kaschmirfaser','Strickfaser'),(r'Kaschmirqualität|Cashmere-Qualität','Strickqualität'),
(r'\b([Aa]us|[Aa]n) '+A+K+S+r'(?:Mischung|Mix|Blend|Mischgewebe|Gemisch|Gewebe|Material|Wollstoff)\b',r'\1 weichem Mischgewebe in Kaschmir-Optik'),
(r'\b(eine[rm]|der|die|eine) ('+A+')'+K+S+r'(?:Mischung|Mix|Blend)\b',r'\1 Mischung in Kaschmir-Optik'),
(A+K+S+r'(?:Mischung|Mix|Blend|Mischgewebe|Mischgewebes|Gemisch|Gewebe|Material|Wollstoff)\b','Mischgewebe in Kaschmir-Optik'),
(r'\b([Aa]us) '+A+K+r'\b(?!'+S+r'\w)',r'\1 weichem Material in Kaschmir-Optik'),
(r'(Hauptmaterial|Obermaterial|Oberstoff|Material) ist '+A+K+r'\b(?!'+S+r'\w)',r'\1 ist in Kaschmir-Optik'),(r'(Hauptmaterial|Obermaterial|Oberstoff|Material)(:| besteht aus) '+A+K+r'\b(?!'+S+r'\w)',r'\1: Kaschmir-Optik'),
(K+r'-(Pullover|Cardigan|Top|Schal|Mantel|Weste|Hoodie|Decke|Kissen|Dreiecksschal|Stricktop)',r'\1'),
(r'(?<![\w-])'+A+K+r'(?![\w‑-])','Kaschmir-Optik')]
def kasch(h):
    P=[]
    def merk(m):P.append(m.group(0));return f'\x01{len(P)-1}\x02'
    for s in SCHUTZ:h=re.sub(s,merk,h)
    for a,b in R:h=re.sub(a,b,h)
    for a,b in [(r'besteht zu \d+(?: ?[–-] ?\d+)? ?% aus (weichem Material|weichem Mischgewebe|einer Mischung)',r'besteht aus \1'),(r'Doppelseitiger Mischgewebe','Doppelseitiges Mischgewebe'),(r'Weicher Mischgewebe','Weiches Mischgewebe'),(r'aus einem Mischung','aus einer Mischung'),(r'mit einer Fleecefutter','mit Fleecefutter'),(r'Mischung aus Alpaka Wolle','Mischung mit Alpaka-Wolle')]:h=re.sub(a,b,h)
    for _ in range(3):h=re.sub(r'\x01(\d+)\x02',lambda m:P[int(m[1])],h)
    return h
if __name__=='__main__':
    import json,difflib
    B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';H=set(json.load(open(B+'kasch.json')));n=0;rest=[];S2=set()
    for l in open(B+'frisch.jsonl',encoding='utf8'):
        p=json.loads(l)
        if p['handle'] not in H:continue
        a=p['descriptionHtml'];b=kasch(a)
        ta=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',a));tb=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',b))
        for m in re.finditer(r'[^.!?]{0,60}(?:in Kaschmir-Optik|: Kaschmir-Optik|Fleecefutter|Plüsch|Fleece|Mischgewebe|Wolle|Strickqualität)[^.!?]{0,30}',tb):
            s=m.group(0).strip()
            if s not in ta:S2.add(s)
        x=tb
        for s in SCHUTZ:x=re.sub(s,'',x)
        for m in re.finditer(r'(?i).{0,50}(?:kaschmir(?!-optik)|cashmere).{0,40}',x):rest.append((p['handle'][:40],m.group(0)))
        n+=a!=b
    print(n,len(S2),len(rest))
    for s in sorted(S2):print('·',s)
    print('REST');
    for r in rest:print(r)
