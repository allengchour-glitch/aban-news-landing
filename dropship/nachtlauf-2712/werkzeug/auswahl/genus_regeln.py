import json
adj='((?:[a-zäöüß-]+e )*)';end='(?![-‑\\\\wäöüß])'.replace('\\\\\\\\','\\\\')
def r(a,stamm,b,verb=''):return ['/(?<![\\wäöüß])'+a+' '+adj+'([A-ZÄÖÜ][\\wäöüß‑-]*(?:'+stamm+')|(?:'+stamm.replace('|','|')+'))(?![-‑\\wäöüß])'+(' ('+verb+')' if verb else '')+'/',b+' $1$2'+(' $3' if verb else '')]
V='ist|besteht|hat|sorgt|bietet|wird|misst|passt|lässt|kann|trägt|verfügt|schützt|hält|kommt|verleiht|enthält|macht'
n='[Oo]bermaterial|[Uu]ntergrundmaterial|[Aa]rmbandmaterial|ohlenmaterial|[Ii]nnenfutter|[Aa]rmband|ehäuse|[Uu]hrwerk|[Qq]uarzwerk|[Zz]ifferblatt|[Ll]adegerät|[Ll]adekabel|[Pp]olster|[Bb]adetuch|[Ss]chneidebrett|[Ff]euerbrett|[Ss]chuhregal|[Ss]weatshirt|[Gg]amepad|[Dd]isplay|[Hh]eadset|[Hh]auptfach|[Kk]aromuster|[Rr]indsleder|[Ss]chmuckstück|[Oo]berteil|[Kk]unstwerk|[Ss]pielzeug|[Ff]liegengitter|[Kk]leid'
m='[Rr]ucksack|[Kk]issenbezug|[Kk]issenbeutel|[Gg]lasdeckel|[Tt]ragegriff|[Oo]rganizer|[Ll]ieferumfang|[Hh]erzanhänger|[Kk]orb|[Bb]ehälter|[Ss]neaker|[Hh]oodie|[Bb]aukasten|[Ff]utterball|[Pp]lüschball|[Hh]aarschneider'
f='[Ss]ohle|[Kk]apuze|[Kk]rone|[Ss]chale|[Ss]cheibe|[Ss]chafthöhe|[Vv]erarbeitung|[Qq]uarzbewegung|[Ss]martwatch|[Ss]teuerungshülle|[Ss]chliesse|[Hh]undehalsung|[Ff]arbtabelle'
W='ist|hat|besteht|verfügt|bietet|misst|wird|lässt|kommt|eignet'
def pr(art,stamm,falsch,neu):return ['/((?:'+art+') (?:[a-zäöüß-]+e )*[\\wäöüß‑-]*(?:'+stamm+')(?![-‑\\wäöüß])[^.<>]*\\. )(?:'+falsch+') ('+W+')(?![\\wäöüß])/','$1'+neu+' $2']
L=[['Der Schale ist ein mittellanger','Der Schal ist ein mittellanger'],r('Der',n,'Das'),r('Dieser',n,'Dieses'),r('Das',m,'Der',V),r('Dieses',m,'Dieser'),r('Der',f,'Die',V),r('Dieser',f,'Diese',V),
r('Die','[Oo]bermaterial|[Ii]nnenfutter|[Ss]ilikon-[Aa]rmband|[Ll]ederarmband|[Qq]uarzuhrwerk|[Hh]errenportemonnaie|[Bb]and','Das',V),
r('Die','[Hh]oodie|[Ss]tänder|[Uu]nterrock|[Rr]ock|[Ss]challenverschluss|[Ss]chnallenverschluss','Der','ist|sorgt|misst|hat|besteht'),
['/, der Innenfutter/',', das Innenfutter'],['/, die Innenfutter aus/',', das Innenfutter aus'],['/, der Obermaterial/',', das Obermaterial'],pr('Das|Dieses','[Aa]rmband|[Gg]amepad|[Hh]eadset|[Ss]weatshirt|[Bb]adetuch|[Ss]pielzeug|[Ss]chmuckstück|[Kk]unstwerk','Er|Sie','Es'),pr('Der|Dieser',m,'Es|Sie','Er'),pr('Die|Diese','[Ss]cheibe|[Ss]teuerungshülle|[Ss]martwatch|[Hh]undehalsung|[Ff]arbtabelle','Es|Er','Sie')]
json.dump(L,open('hl/genus_regeln.json','w'),ensure_ascii=False,indent=0);print(len(L));print(L[2][0][:200])
