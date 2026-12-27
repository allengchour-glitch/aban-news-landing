import json,re
a=open('product_jetzt.json').read()
import sys
fix="""  comment
    LX-VORTEILE-2612: Steht im Rahmen «ls-produktdetails» die Liste «Deine Vorteile», ist es Text und keine Faktenliste: Rahmen neutral machen, sonst verschwindet sie.
  endcomment
  if d contains '<div class="ls-produktdetails">'
    assign lx_innen = d | split: '<div class="ls-produktdetails">' | last | split: '</div>' | first
    if lx_innen contains 'Vorteile</h3>'
      assign d = d | replace: '<div class="ls-produktdetails">', '<div>'
    endif
  endif
"""
tag='''{%- if d contains '<div class="ls-produktdetails">' -%}{%- assign lx_innen = d | split: '<div class="ls-produktdetails">' | last | split: '</div>' | first -%}{%- if lx_innen contains 'Vorteile</h3>' -%}{%- assign d = d | replace: '<div class="ls-produktdetails">', '<div>' -%}{%- endif -%}{%- endif -%}
'''
p=json.loads(re.sub(r'^\s*/\*[\s\S]*?\*/','',a));n=0
B=p['sections']['main']['blocks']['product-details']['blocks']
for k in('lux_spezifikationen','lux_beschreibung'):
    s=B[k]['settings']['custom_liquid'].replace(fix,'');m=re.findall(r"assign d = product\.description[^\n]*\n",s);print(k,len(m),m[:1])
    assert len(m)==1;alt=json.dumps(s,ensure_ascii=False);neu=(s.replace(m[0],m[0]+tag) if m[0].rstrip().endswith('-%}') else s.replace(m[0],m[0]+fix));B[k]['settings']['custom_liquid']=neu;n+=1
kopf=re.match(r'^\s*/\*[\s\S]*?\*/\s*',a);open('product_neu.json','w').write((kopf.group(0) if kopf else '')+json.dumps(p,ensure_ascii=False,indent=2));print(n)
