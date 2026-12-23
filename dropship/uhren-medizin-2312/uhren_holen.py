#!/usr/bin/env python3
"""Aktive Uhren/Armbänder im Shop holen → /tmp/uhren.json. Nur lesen."""
import sys,json;sys.path.insert(0,'automation')
from seo_autopilot import gql
out={};c=None
Q='status:active AND (title:smartwatch* OR title:fitness-tracker* OR title:tracker* OR title:fitnessarmband* OR title:fitness-armband* OR title:schrittzähler* OR title:smarte OR title:smarter OR title:smart OR title:sportuhr* OR title:gesundheits* OR title:herzfrequenz* OR title:aktivitätstracker* OR title:GPS-uhr* OR title:telefonuhr* OR title:kinderuhr* OR title:kinder-smartwatch* OR title:damen-smartwatch* OR title:herren-smartwatch* OR title:blutdruck* OR title:EKG*)'
while True:
    d=gql('query($q:String!,$c:String){products(first:200,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{legacyResourceId title handle productType variants(first:1){nodes{sku}}}}}',{'q':Q,'c':c})['products']
    for n in d['nodes']: out[n['legacyResourceId']]=[n['title'],n['handle'],(n['variants']['nodes'] or [{}])[0].get('sku'),n['productType']]
    print(len(out),flush=True)
    if not d['pageInfo']['hasNextPage']:break
    c=d['pageInfo']['endCursor']
json.dump(out,open('/tmp/uhren.json','w'),ensure_ascii=False)
