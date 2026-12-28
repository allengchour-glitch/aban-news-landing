"""seo_autopilot_drossel_test.py — der gemeinsame Shopify-Helfer wartet bei «Throttled», statt nach 12 Versuchen aufzugeben (28.12.2026). Ohne Netz."""
import sys,json,io,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ['SHOPIFY_ADMIN_TOKEN']='x'
import seo_autopilot as s
W=[]; s.time.sleep=lambda x: W.append(x)
dr={"errors":[{"message":"Throttled","extensions":{"code":"THROTTLED"}}],"extensions":{"cost":{"requestedQueryCost":100,"throttleStatus":{"currentlyAvailable":100,"restoreRate":100}}}}
def folge(L):
    it=iter(L)
    def u(r,timeout=0):
        x=next(it)
        if isinstance(x,Exception): raise x
        return io.BytesIO(json.dumps(x).encode())
    s.urllib.request.urlopen=u; W.clear()
ok={"data":{"shop":1}}; s.nachlauf=lambda j: None; P=[]
folge([dr]*20+[ok]); P.append(('20× gedrosselt, dann gut',s.gql('q')=={"shop":1} and len(W)==20 and all(4<w<7 for w in W)))
folge([dr]*200)
try: s.gql('q'); P.append(('Dauerdrossel endet',False))
except RuntimeError as e: P.append(('Dauerdrossel endet','THROTTLED' in str(e) and len(W)==60+11))
folge([{"errors":[{"message":"kaputt"}]}]*12)
try: s.gql('q'); P.append(('echter Fehler nach 12',False))
except RuntimeError: P.append(('echter Fehler nach 12',len(W)==11))
folge([{"errors":[{"message":"kaputt"}]},ok]); P.append(('ein Fehler, dann gut',s.gql('q')=={"shop":1} and len(W)==1))
P.append(('Pause ohne Angabe',s._drossel_pause({})==12.0)); n=sum(p[1] for p in P); print(*[p[0] for p in P if not p[1]], f'Selbsttest: {n}/{len(P)}'); sys.exit(n<len(P))
