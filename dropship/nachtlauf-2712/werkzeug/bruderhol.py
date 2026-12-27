import json,subprocess,time,os,re,html,sys
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
P=json.load(open(B+'bruder1.json'));N=[p['variants']['nodes'][0]['barcode'][7:12] for p in P]
for n in N:
    f=B+f'bruder/{n}.html'
    if os.path.exists(f) and os.path.getsize(f)>200000:continue
    r=subprocess.run(['curl','-s','-L','--max-time','30','-A','Mozilla/5.0','-o',f,'-w','%{http_code} %{url_effective}',f'https://www.bruder.de/shop/de/search?search={n}'],capture_output=True,text=True);open(B+'bruder/log.txt','a').write(n+' '+r.stdout+'\n');time.sleep(0.8)
print('fertig',len(N))
