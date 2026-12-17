"""Baut dropship/de-test-1712/eldris_produktliste_50.csv (Eldris EU-RP-Portal, 50 Modelle = 50 SKUs).
Liest auswahl_50.tsv + hs_codes_50.tsv und live aus Shopify (SKU/Handle). Texte von Hand (Quelle: Shopify-Faktenblock
und CJ-Datenblatt 17.12.2026). Aufruf vom Repo-Root: python3 dropship/de-test-1712/eldris_liste_bau.py — schreibt nur die CSV."""
import csv,json,re,sys
sys.path.insert(0,'automation')
from shop_gql import gql
_ids=[r['id'] for r in csv.DictReader(open('dropship/de-test-1712/auswahl_50.tsv'),delimiter='\t')]
_Q='''query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle variants(first:100){nodes{sku}}}}}'''
_live=[]
for i in range(0,len(_ids),10): _live+=gql(_Q,{"ids":_ids[i:i+10]})['data']['nodes']
live={p['id']:p for p in _live}
A=[r for r in csv.DictReader(open('dropship/de-test-1712/auswahl_50.tsv'),delimiter='\t')]
HS={r['id']:r['hs6'] for r in csv.DictReader(open('dropship/de-test-1712/hs_codes_50.tsv'),delimiter='\t')}
W="luxestyle.ch – Germany (online)"
# handle -> (name, description, category, variants)
T={
"2-teiliges-leinen-set-provence-hemd-wide-leg-hose":("Women's two-piece set, shirt and wide-leg trousers","Women's two-piece set of a V-neck shirt and wide-leg trousers in a cotton-linen blend.","Apparel – women's sets","sizes S–3XL, 6 colours"),
"abendkleid-sirene-high-slit-meerjungfrau-mit-schleppe":("Women's mermaid evening dress with side slit","Women's floor-length mermaid-cut evening dress with high side slit and train, made of polyester.","Apparel – women's dresses","sizes S–XL, 2 colours"),
"armellose-strickweste-mit-rundhalsausschnitt-633100":("Women's sleeveless knitted vest","Women's sleeveless round-neck knitted vest; main fibre stated by supplier as milk fibre.","Apparel – women's knitwear","sizes S–XXL, 5 colours"),
"herren-leinenhose-lino-locker-atmungsaktiv":("Men's loose-fit linen trousers","Men's long casual trousers with a loose fit in a linen-cotton blend.","Apparel – men's trousers","sizes S–3XL, 8 colours"),
"polka-dot-retro-kleid-daisy-deep-v-mit-schleife":("Women's polka-dot dress with V-neck","Women's polka-dot dress with deep V-neck and bow detail, made of polyester.","Apparel – women's dresses","sizes S–XL, 4 colours"),
"cropped-blazer-damen-mit-pailletten-detail":("Women's cropped blazer with sequin detail","Women's cropped blazer-style jacket in denim with sequin detail.","Apparel – women's jackets","sizes S–XL, 1 colour"),
"slip-kleid-nuit-v-ausschnitt-langarm-elegant":("Women's long-sleeve V-neck slip dress","Women's long-sleeve slip dress with V-neck; fabric stated by supplier as polyester.","Apparel – women's dresses","sizes S–XL, 1 colour"),
"2-teilige-mesh-bluse-resille-langarm-mit-hollow-out":("Women's two-piece mesh blouse set","Women's long-sleeve mesh blouse with hollow-out details and matching top, made of polyester.","Apparel – women's tops","sizes S–XXL, 2 colours"),
"mini-kleid-mit-ruschen-spaghetti-trager-elastisch-somme":("Women's ruffled mini dress with spaghetti straps","Women's ruffled mini dress with spaghetti straps in a stretch fabric; fibre composition not stated by supplier.","Apparel – women's dresses","sizes S–XL, 4 colours"),
"schnurkleid-noir-schleifen-detail":("Women's dress with tie and bow details","Women's dress with lace-up tie and bow details, made of polyester.","Apparel – women's dresses","sizes S–2XL, 1 colour"),
"blumen-maxikleid-fleurette-neckholder-mit-fishtail":("Women's floral halterneck fishtail maxi dress","Women's floral-print halterneck dress with fishtail hem and open back, made of polyester fibre.","Apparel – women's dresses","sizes XS–XL, 9 colours/prints"),
"etuikleid-lumea-cut-out-sheath":("Women's sheath dress with cut-out","Women's fitted sheath dress with cut-out detail, made of polyester fibre.","Apparel – women's dresses","sizes XS–L, 6 colours"),
"spitzen-bluse-mit-schleife-damen-patchwork-design-somme":("Women's lace blouse with bow","Women's lightweight blouse with lace patchwork and bow detail.","Apparel – women's tops","sizes XS–L, 1 colour"),
"t-shirt-kleid-casa-locker-mit-print":("Women's loose printed T-shirt dress","Women's loose-fit round-neck T-shirt dress with print, made of polyester jersey.","Apparel – women's dresses","sizes S–3XL, 5 colours"),
"midikleid-mit-zopfmuster-und-blumenprint-600200":("Women's sleeveless cable-knit midi dress with floral print","Women's sleeveless straight midi dress with cable-knit pattern and floral print; fibre composition not stated by supplier.","Apparel – women's dresses","sizes S–XXL, 8 colours/prints"),
"boho-kleid-indigo-armellos-mit-knopfleiste-volant":("Women's sleeveless button-front dress","Women's sleeveless short dress with button placket and ruffle, made of polyester.","Apparel – women's dresses","sizes S–3XL, 5 colours"),
"herren-sommerhemd-monsieur-french-court-style-kurzarm":("Men's short-sleeve summer shirt","Men's short-sleeve button shirt in denim (cotton) fabric.","Apparel – men's shirts","sizes S–2XL, 3 colours"),
"damen-a-linien-kleid-fiorella-neckholder-bestickt":("Women's embroidered halterneck A-line dress","Women's A-line halterneck dress with embroidery and patchwork, made of polyester.","Apparel – women's dresses","sizes S–L, 1 colour"),
"sommer-top-sole-v-neck-mit-knopfleiste":("Women's V-neck top with button placket","Women's relaxed-fit V-neck top with button placket, made of polyester.","Apparel – women's tops","sizes S–XL, 4 colours"),
"sommerkleid-armellos-damen-tailliert-elegant-schwarz":("Women's sleeveless fitted dress","Women's sleeveless round-neck dress with fitted waist, made of viscose fibre.","Apparel – women's dresses","sizes S–XL, 1 colour"),
"herren-langarmshirt-stehkragen-610800":("Men's long-sleeve shirt with stand collar","Men's long-sleeve shirt with stand-up collar, made of polyester.","Apparel – men's shirts","sizes M–3XL, 6 colours"),
"strandkleid-mit-spaghettitragern-614400":("Women's pleated beach dress with spaghetti straps","Women's pleated summer dress with spaghetti straps, made of polyester.","Apparel – women's dresses","sizes S–XL, 1 colour"),
"leinen-set-lino-weste-weite-hose":("Women's two-piece set, sleeveless top and wide trousers","Women's two-piece set of a sleeveless cardigan-style top and straight-leg trousers; main fabric stated by supplier as polyester.","Apparel – women's sets","sizes XS–2XL, 4 colours"),
"strick-cape-aria-solid-poncho-optik":("Women's knitted cape","Women's lightweight knitted cape in poncho style; fibre composition not stated by supplier.","Apparel – women's knitwear","one size, 12 colours"),
"herren-strickhemd-amalfi-ajour-knit-camp-kragen":("Men's open-knit shirt with camp collar","Men's short-sleeve knitted shirt with open-work pattern and camp collar; fibre composition not stated by supplier.","Apparel – men's shirts","sizes M–3XL, 3 colours"),
"kubanische-gliederkette-mit-strass-45-cm-629400":("Cuban link chain with rhinestones","Fashion jewellery Cuban link chain made of zinc alloy, set with rhinestones.","Jewellery – necklaces","lengths 20/45/50/60 cm, 2 colours"),
"cuban-link-armband-aus-edelstahl-623300":("Stainless steel Cuban link bracelet","Fashion jewellery chain bracelet in Cuban link style made of stainless steel.","Jewellery – bracelets","lengths 19/21/23 cm"),
"4mm-zirkonia-armband-fur-herren-602700":("Men's 4 mm cubic zirconia bracelet","Fashion jewellery tennis-style bracelet made of copper, set with cubic zirconia stones.","Jewellery – bracelets","lengths 7/8/9 in, 2 finishes (gold, platinum colour)"),
"geflochtenes-edelstahl-lederarmband-632300":("Braided leather bracelet with stainless steel infinity sign","Fashion jewellery bracelet of braided leather with a stainless steel infinity element.","Jewellery – bracelets","lengths 18.5–23 cm (6), 3 colours"),
"muschel-set-halskette-armband-aus-edelstahl-620000":("Shell jewellery set, necklace and bracelet","Fashion jewellery set of necklace and bracelet made of stainless steel with acrylic and shell elements.","Jewellery – sets","3 colours"),
"eleganter-marquise-ring-mit-zirkonia-606900":("Marquise ring with cubic zirconia","Fashion jewellery ring made of copper with a marquise-cut cubic zirconia stone.","Jewellery – rings","ring sizes 5–9"),
"eleganter-lebensbaum-armreif-fur-damen-608000":("Women's tree-of-life bangle","Fashion jewellery elastic bangle with tree-of-life motif made of metal alloy.","Jewellery – bracelets","3 colours"),
"retro-armband-aus-edelstahl-627100":("Retro stainless steel bracelet","Fashion jewellery bracelet in retro style made of stainless steel.","Jewellery – bracelets","2 colours"),
"breites-edelstahlarmband-fur-damen-631400":("Women's wide stainless steel bracelet","Fashion jewellery wide bracelet made of titanium steel (stainless steel).","Jewellery – bracelets","9 versions (6 colours, 3 sets)"),
"5-lagiges-handgewebtes-armband-601700":("Five-layer hand-woven bracelet","Fashion jewellery five-strand hand-woven bracelet of faux leather with stone beads.","Jewellery – bracelets","one variant"),
"kupferarmband-fur-herren-614700":("Men's copper bracelet","Fashion jewellery bracelet for men made of copper.","Jewellery – bracelets","2 colours"),
"zirkonia-ohrringe-facher-grun-gold-optik-025280":("Fan-shaped green cubic zirconia earrings","Fashion jewellery earrings with green cubic zirconia in a gold-plated metal setting.","Jewellery – earrings","one variant"),
"herren-uhr-mit-automatikwerk-614000":("Men's automatic wristwatch with steel bracelet","Men's mechanical self-winding wristwatch (no battery) with stainless steel case back and link bracelet, mineral glass.","Watches – mechanical wristwatches","4 colour versions"),
"mahagoni-automatik-taschenuhr-633300":("Mechanical pocket watch with wooden case","Mechanical self-winding pocket watch (no battery) with wooden case and metal parts.","Watches – mechanical pocket watches","3 colour versions"),
"mechanische-automatikuhr-im-casual-stil-473344":("Casual mechanical wristwatch with faux-leather strap","Mechanical wristwatch (no battery) with 40.5 mm metal case, coated glass and faux-leather strap with stainless steel buckle.","Watches – mechanical wristwatches","4 colours"),
"mechanische-uhr-mit-kalenderfunktion-609100":("Mechanical wristwatch with date display","Men's mechanical wristwatch (no battery) with large dial and calendar function, metal case.","Watches – mechanical wristwatches","one variant"),
"herren-automatikuhr-mit-grossem-schwungrad-611000":("Men's automatic wristwatch with visible balance wheel","Men's fully automatic mechanical wristwatch (no battery) with 46 mm alloy case and stainless steel bracelet.","Watches – mechanical wristwatches","one variant"),
"mechanische-taschenuhr-mit-automatikwerk-637800":("Mechanical automatic pocket watch","Mechanical self-winding pocket watch (no battery) with alloy case.","Watches – mechanical pocket watches","4 versions (2 colours, Arabic/Roman numerals)"),
"quadratische-doppelsteg-sonnenbrille-aus-metal-621900":("Square double-bridge metal sunglasses","Women's square sunglasses with double bridge and metal frame.","Eyewear – sunglasses","7 frame/lens colours"),
"oversize-sonnenbrille-riviera-getont-uv400":("Oversized tinted sunglasses with UV400","Oversized sunglasses with plastic and metal frame and tinted UV400 lenses.","Eyewear – sunglasses","10 frame/lens colours"),
"cheetah-print-schal-mit-pompons-634900":("Square leopard-print scarf with pompoms","Square 65 x 65 cm scarf with leopard print and pompoms, made of polyester.","Accessories – scarves","3 designs"),
"atmungsaktiver-viskose-schal-fur-damen-630300":("Women's lightweight viscose scarf","Women's machine-woven plain scarf; main fabric stated by supplier as 100% viscose.","Accessories – scarves","28 colours"),
"baseball-cap-paris-schwarz-stickerei":("Embroidered cotton baseball cap","Baseball cap made of cotton with embroidery, curved peak and adjustable back strap.","Accessories – hats & caps","8 colours, adjustable"),
"weitband-gurtel-mit-silberner-zink-globus-602600":("Women's wide belt with metal buckle","Wide belt of PU faux leather, 110 cm long and 4 cm wide, with zinc alloy buckle.","Accessories – belts","one variant"),
"dreiteiliges-winter-set-mutze-schal-handschuhe-615100":("Three-piece winter set, hat, scarf and gloves","Unisex knitted winter set of hat, scarf and pair of gloves, made of acrylic.","Accessories – winter sets","10 colours"),
}
def modell(skus):
    s=[x for x in skus if x]
    out=set()
    for x in s:
        x=re.sub(r'^CJ-','',x)
        m=re.fullmatch(r'(CJ[A-Z]{2,4}\d{7})\d{2}[A-Z]{2}',x)
        out.add(m.group(1) if m else x)
    return out
rows=[]
for a in A:
    p=live[a['id']]; h=p['handle']; assert h==a['handle'],h
    ms=modell([v['sku'] for v in p['variants']['nodes']])
    assert len(ms)==1,(h,ms)
    k=[x for x in T if h.startswith(x)]; assert len(k)==1,(h,k)
    name,desc,cat,var=T[k[0]]
    rows.append({"SKU":ms.pop(),"Product name":name,"Short description":desc,"Category":cat,"HS code":HS[a['id']],"Country of origin":"CN","Variants":var,"Where sold":W})
w=csv.DictWriter(open('dropship/de-test-1712/eldris_produktliste_50.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]))
w.writeheader(); w.writerows(rows)
print(len(rows))
