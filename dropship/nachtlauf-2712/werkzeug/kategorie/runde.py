# Kleine Korrekturrunde: python3 hl/runde.py name <<JSON  {"tp":{handle:platz},"tg":{handle:[[plus],[minus]]}} -> name_eb.json, name_tg.json
import json,sys,subprocess
n=sys.argv[1];d=json.load(sys.stdin);T=d.get('tp') or {};G=d.get('tg') or {}
json.dump([{'h':h} for h in T],open(f'hl/{n}_l.json','w'))
if T:print(subprocess.run(['python3','hl/ts_setz.py',f'hl/{n}_l.json',f'{n}_eb.json',','.join(f'{i}:{p}' for i,p in enumerate(T.values()))],capture_output=True,text=True).stdout.strip())
json.dump([{'h':h,'plus':p,'minus':m} for h,(p,m) in G.items()],open(f'{n}_tg.json','w'),ensure_ascii=False);print('tags',len(G))
