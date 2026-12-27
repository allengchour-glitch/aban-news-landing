import json
K=json.load(open('val/kand.json'))
W='''kette 0 1 5 7 8 9 10 11 12 13 17 19 22 23 32 34 35
ring 1 3 7 8 11 15 19
ohr 0 1 2 4 5 6 8 11
armband 0 6 8 9 11 14 17 20 24 25 29 35
paar 0 1 2 8 11 22 29
rose 0 1 2 3 4 5 6 9 10 12 13 14 15 17 23 25 29 34
rosen 0 4 6 15 18 22 29 33 35
baer 0 1 10 23
pluesch 1 2 13 21 22
lampe 0 1 2 4 6 10 28
tasse 3 16 18 20 31
box 1 3 5 6 7 10 12 25 27 28
pyjama 0 1 2 17 19 23 35
backen 0
kerze 0 3 4 11 12
rahmen 1 3 4 6 15 30
kissen 0 6
schatulle 0 1 22
socken 6 12 21 25
karte 2 9 12 28 30
herr 1 3 6 13 15 31
musik 8 11 17 25
titel 0 1 3 4 5 8 29 31 34 35 36'''
O=[]
for z in W.split('\n'):
    k,*n=z.split()
    for i in n:x=K[k][int(i)];O.append(dict(k=k+i,h=x['h'],i=x['i'],t=x['t']))
for h in ('herzanhanger-kette-470080','bestickte-make-up-tasche-mit-buchstaben-621900','goldener-buchstaben-anhanger-mit-halskette-601500','zirkon-armband-mit-26-buchstaben-fur-damen-604800'):O.append(dict(k='buch',h=h,i='',t=''))
json.dump(O,open('val/wahl.json','w'),ensure_ascii=False);print(len(O))
