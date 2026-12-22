import sys,json,os,time
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from seo_autopilot import gql
D='/home/user/aban-news-landing/dropship/gewinner-2212/sicherung/'
def pid(n): return n if str(n).startswith('gid') else f'gid://shopify/Product/{n}'
PQ='''query($id:ID!){product(id:$id){id handle title status productType tags descriptionHtml updatedAt seo{title description}
 options{id name position optionValues{id name}} media(first:50){nodes{id alt mediaContentType preview{image{url width height}}}}
 variants(first:100){nodes{id title sku price position inventoryItem{unitCost{amount}} media(first:1){nodes{id}}}}
 metafields(first:80){nodes{namespace key type value}}
 translations(locale:"fr"){key value outdated} }}'''
def prod(n): return gql(PQ,{'id':pid(n)})
def sichern(name,obj):
    p=D+name+'.json'
    if os.path.exists(p): p=D+name+'.'+str(int(time.time()))+'.json'
    json.dump(obj,open(p,'w'),ensure_ascii=False,indent=1); return p
