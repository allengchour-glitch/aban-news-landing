import json,os,sys,re
L,Z=sys.argv[1]+'/live',sys.argv[2]
rd=lambda p:open(p,encoding='utf-8',newline='').read()
def wr(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',newline='').write(t)
def eins(t,a,b):
    assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b,1)
# --- price.liquid
f='snippets/price.liquid'; a=rd(f'{L}/{f}'); wr(f'{Z}/alt/{f}',a)
n=eins(a,"  assign selected_variant = product_resource.selected_or_first_available_variant\n","""  assign selected_variant = product_resource.selected_or_first_available_variant

  # LX-KARTE-AB-2212 (22.12.2026): Karten zeigen «Ab» + tiefsten KAUFBAREN Preis statt der ersten Variante.
  # Unberührt: Hauptpreis der Produktseite, Karte mit bewusst gewählter Variante (lx-karten-href mit variant=),
  # erste Variante > 4x teurer als die tiefste (dort ist die tiefste meist nur ein Zubehörteil).
  # Vergleichs- und Grundpreis stammen immer von derselben Variante wie der Preis.
  assign lx_ab = false
  if product_resource.price_varies and product.handle != product_resource.handle
    capture lx_ab_href
      render 'lx-karten-href', product: product_resource
    endcapture
    unless lx_ab_href contains 'variant='
      assign lx_ab_av = product_resource.variants | where: 'available' | sort: 'price'
      if lx_ab_av.size > 1 and lx_ab_av.last.price > lx_ab_av.first.price
        assign lx_ab_4 = lx_ab_av.first.price | times: 4
        if selected_variant.price <= lx_ab_4
          assign selected_variant = lx_ab_av.first
          assign lx_ab = true
        endif
      endif
    endunless
  endif

""")
n=eins(n,"""      <span class="price">{{ price | default: '&nbsp;' }}</span>""","""      <span class="price">{% if lx_ab %}{{ 'luxe_category.from' | t }}&nbsp;{% endif %}{{ price | default: '&nbsp;' }}</span>""")
s="""<span class="price-item--sale price">{{ price | default: '&nbsp;' }}</span>"""
assert n.count(s)==2
n=n.replace(s,"""<span class="price-item--sale price">{% if lx_ab %}{{ 'luxe_category.from' | t }}&nbsp;{% endif %}{{ price | default: '&nbsp;' }}</span>""")
wr(f'{Z}/neu/{f}',n)
# --- Zoom-out-Zeile derselben Karte
f='blocks/_product-card-gallery.liquid'; a=rd(f'{L}/{f}'); wr(f'{Z}/alt/{f}',a)
n=eins(a,"      assign lxab_zv = product.variants | where: 'available' | sort: 'price' | first\n","""      # LX-KARTE-AB-2212: gleiche Regel wie snippets/price («Ab» bei verschiedenen kaufbaren Preisen, 4x-Grenze)
      assign lxab_ab = false
      assign lxab_zav = product.variants | where: 'available' | sort: 'price'
      assign lxab_zv = lxab_zav.first
      if lxab_zv and lxab_zav.last.price > lxab_zv.price
        assign lxab_z4 = lxab_zv.price | times: 4
        if product.selected_or_first_available_variant.price > lxab_z4
          assign lxab_zv = product.selected_or_first_available_variant
        else
          assign lxab_ab = true
        endif
      endif
""")
n=eins(n,"      {{ lxab_zp | money }}\n","      {% if lxab_ab %}{{ 'luxe_category.from' | t }}&nbsp;{% endif %}{{ lxab_zp | money }}\n")
wr(f'{Z}/neu/{f}',n)
# --- 404
f='templates/404.json'; a=rd(f'{L}/{f}'); wr(f'{Z}/alt/{f}',a)
i=a.index('*/')+2; kopf,j=a[:i],json.loads(a[i:])
m=j['sections']['main']; m['settings']['padding-block-start']=48; m['settings']['padding-block-end']=48
SU="""{%- liquid
  case request.locale.iso_code
    when 'fr'
      assign l4a = 'Rechercher dans la boutique'
      assign l4b = 'p. ex. robe, montre, lampe'
      assign l4c = 'Rechercher'
      assign l4d = 'Articles similaires :'
    when 'it'
      assign l4a = 'Cerca nel negozio'
      assign l4b = 'ad es. vestito, orologio, lampada'
      assign l4c = 'Cerca'
      assign l4d = 'Articoli simili:'
    else
      assign l4a = 'Im Shop suchen'
      assign l4b = 'Wonach suchst du? z.B. Kleid, Uhr, Lampe'
      assign l4c = 'Suchen'
      assign l4d = 'Ähnliche Artikel:'
  endcase
-%}
"""
c=m['blocks']['custom_liquid_suche']['settings']; o=c['custom_liquid']
o=eins(o,'action="/search"','action="{{ routes.search_url }}"'); o=eins(o,'>Im Shop suchen<','>{{ l4a }}<')
o=eins(o,'placeholder="Wonach suchst du? z.B. Kleid, Uhr, Lampe"','placeholder="{{ l4b }}"'); o=eins(o,'>Suchen</button></form>','>{{ l4c }}</button></form><p id="lux404-idee" hidden style="text-align:center;margin:-.75rem 0 1rem">{{ l4d }} <a style="display:inline-block;padding:.6rem 0;text-decoration:underline"></a></p>')
JS="""<script>(function(){try{
var m=decodeURIComponent(location.pathname).match(/\\/products\\/([^\\/]+)\\/?$/);if(!m)return;
var w=m[1].split('-').filter(function(x){return x.length>2&&!/\\d/.test(x)&&!/^(mit|und|fur|fuer|aus|der|die|das|den|dem|ein|eine|von|zum|zur|bis|set|stuck|teilig|collections|products|all)$/.test(x)}).slice(0,3).join(' ');if(!w)return;
var p=document.getElementById('lux404-idee'),a=p.querySelector('a');a.textContent=w;a.href={{ routes.search_url | json }}+'?type=product&q='+encodeURIComponent(w);p.hidden=false;
}catch(e){}})()</script>"""
c['custom_liquid']=SU+o+JS
pl=j['sections']['product_list_iA96Tq']; pl['type']='lx-404-auswahl'; pl['name']='404: lieferbare Auswahl'
pl['blocks'].pop('static-header')
pl['settings'].update(collection='hype-jetzt',max_products=8,gap=20)
pl['settings']['padding-block-start']=16
wr(f'{Z}/neu/{f}',kopf+'\n'+json.dumps(j,ensure_ascii=False,indent=2)+'\n')
# --- neue Section: Grundlage product-list
p=rd(f'{L}/sections/product-list.liquid'); schema=json.loads(re.search(r'{% schema %}(.*?){% endschema %}',p,re.S)[1])
schema['name']='404: Auswahl'; schema.pop('presets',None); schema.pop('class',None); schema['blocks']=[]
schema['enabled_on']={'templates':['404']}; schema.pop('disabled_on',None)
sec="""{%- comment -%}
  LX-404-AUSWAHL-2212 (22.12.2026): Artikelreihe der Seite «Nicht gefunden». Zeigt nur, was für das Land der Besucherin
  kaufbar ist (snippets/lx-rot-ok: kaufbar, Bild, Preis, kein Sperr-Tag). Ist nichts kaufbar (Ausland ohne Versand),
  entfällt die Reihe ganz, statt «Ausverkauft» zu zeigen. Rückweg: dropship/theme-2212/karten-404/einspielen.py --zurueck
{%- endcomment -%}
{%- liquid
  assign lx4_stops = 'google-policy-flag,nicht-live,18plus,adult,gmc-adult,compliance-pruefen,verdeckte-ueberwachung,medizinprodukt,social-pause,rueckhol,-raus-,geprueft-gesperrt,marge-verlust,verlust-auto,us-netzteil,nicht-versendbar,waffe-pruefen' | split: ','
  assign lx4_n = 0
  case request.locale.iso_code
    when 'fr'
      assign lx4_titel = 'Tendances du moment'
    when 'it'
      assign lx4_titel = 'Di tendenza ora'
    else
      assign lx4_titel = 'Gerade im Trend'
  endcase
-%}
{%- capture list_items -%}
  {%- paginate section.settings.collection.products by 24 -%}
    {%- for product in section.settings.collection.products -%}
      {%- if lx4_n >= section.settings.max_products -%}{%- break -%}{%- endif -%}
      {%- capture lx4_ok -%}{%- render 'lx-rot-ok', p: product, stops: lx4_stops -%}{%- endcapture -%}
      {%- assign lx4_ok = lx4_ok | strip -%}
      {%- if lx4_ok == '1' -%}
        {%- if lx4_n > 0 -%}<!--@list/split-->{%- endif -%}
        {%- assign lx4_n = lx4_n | plus: 1 -%}
        <div class="resource-list__item">
          {% # theme-check-disable UniqueStaticBlockId %}
          {% content_for 'block', type: '_product-card', id: 'static-product-card', closest.product: product %}
          {% # theme-check-enable UniqueStaticBlockId %}
        </div>
      {%- endif -%}
    {%- endfor -%}
  {%- endpaginate -%}
{%- endcapture -%}
{%- if lx4_n > 0 -%}
<div class="section-background color-{{ section.settings.color_scheme }}"></div>
<div
  class="section section--{{ section.settings.section_width }} color-{{ section.settings.color_scheme }} section-resource-list spacing-style gap-style"
  style="{% render 'spacing-style', settings: section.settings %} {% render 'gap-style', value: section.settings.gap %}"
>
  <h2 class="h4" style="margin:0">{{ lx4_titel }}</h2>
  {%- assign list_items_array = list_items | strip | split: '<!--@list/split-->' -%}
  {% render 'resource-list',
    list_items: list_items,
    list_items_array: list_items_array,
    settings: section.settings,
    slide_count: lx4_n,
    content_type: 'products',
    test_id: 'resource-list-grid'
  %}
</div>
{%- endif -%}

{% schema %}
"""+json.dumps(schema,ensure_ascii=False,indent=2)+"\n{% endschema %}\n"
wr(f'{Z}/neu/sections/lx-404-auswahl.liquid',sec)
