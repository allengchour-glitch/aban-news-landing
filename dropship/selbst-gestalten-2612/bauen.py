# -*- coding: utf-8 -*-
import json,re,sys,html
B='/tmp/claude-0/s/427061884732/scratchpad/sg/'
sys.path.insert(0,B+'texte')
from inhalt import T
P={p['handle']:p for p in json.load(open(B+'produkte.json'))}
WEG={'bekleidung':('T-Shirts, Sweatshirts und Hoodies selbst gestalten','T-shirts, sweats et hoodies à personnaliser'),'trinken':('Tassen und Trinkflaschen selbst gestalten','Tasses et gourdes à personnaliser'),'accessoires':('Handyhüllen und Aufkleber selbst gestalten','Coques et autocollants à personnaliser'),'wohnen':('Poster, Notizbuch und Mauspad selbst gestalten','Affiches, carnets et tapis de souris à personnaliser'),'taschen':('Stofftaschen und Umhängetaschen selbst gestalten','Sacs à personnaliser')}
FR_RET='''<div class="ls-pod-retoure" style="background:#fff7e6;border-left:3px solid #e0a300;border-radius:4px;padding:9px 12px;margin:12px 0;font-size:14px;line-height:1.5;"><strong>Articles personnalisés : remplacement en cas de défaut d’impression, pas de retour.</strong><br>Votre article est imprimé uniquement après votre commande, selon votre création. Un retour pour changement d’avis est donc exclu, de même qu’un échange en cas de mauvais choix de taille ou de couleur. Pour une livraison au Liechtenstein, le droit de rétractation légal ne s’applique pas non plus aux articles réalisés selon vos instructions (art. 19, al. 1, let. c FAGG).<br>En cas de défaut d’impression, de dommage, d’erreur de livraison ou de perte, nous remplaçons l’article gratuitement ou remboursons le prix d’achat. Contactez-nous dans les 30 jours suivant la réception (colis non arrivé : jusqu’à 30 jours après la date de livraison prévue) à info@luxestyle.ch, avec le numéro de commande et une photo. Vos droits légaux en cas de défaut restent applicables. <a href="/fr/policies/refund-policy#selbst-gestaltete-artikel">Toutes les règles et exceptions</a>
</div>'''
FR_MAT={
'samsung-huelle-selbst-gestalten':'''<div class="lx-material">
<h4>Comparaison des matières</h4>
<p>Données du fabricant. Le prix de chaque version s’affiche en haut lors du choix.</p>
<ul>
<li><strong>Coque rigide mate ou brillante :</strong> extérieur en polycarbonate (PC), intérieur en polyuréthane (TPU), double couche plus robuste, charge par induction possible.</li>
<li><strong>Coque transparente :</strong> dos rigide en polycarbonate, côtés transparents, bord surélevé de 0,5 mm, charge sans fil possible, facile à mettre et à enlever.</li>
<li><strong>Coque fine :</strong> en polycarbonate (PC), légère, charge sans fil possible. Évitez les liquides riches en alcool, qui peuvent effacer le motif, et le soleil direct, qui peut jaunir la coque.</li>
</ul>
</div>''',
'hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten':'''<div class="lx-material">
<h4>Comparaison des matières</h4>
<p>Données du fabricant. Le prix de chaque version s’affiche en haut lors du choix.</p>
<ul>
<li><strong>Coque rigide MagSafe :</strong> aimants MagSafe® intégrés, extérieur en polycarbonate, intérieur en polyuréthane thermoplastique (TPU), protection à deux couches, charge par induction possible.</li>
<li><strong>Coque rigide :</strong> sans aimants MagSafe®, extérieur en polycarbonate résistant aux chocs, intérieur en polyuréthane thermoplastique (TPU), protection à deux couches, charge par induction possible.</li>
<li><strong>Coque transparente :</strong> sans aimants MagSafe®, dos rigide en polycarbonate, côtés souples et transparents en polyuréthane, bord surélevé de 0,5 mm, charge sans fil possible. Un film de protection peut se trouver à l’intérieur ; retirez-le avant l’utilisation.</li>
</ul>
</div>''',
'unisex-hoodie-selbst-gestalten':'''<div class="lx-material">
<h4>Comparaison des modèles</h4>
<p>Le prix de chaque modèle et de chaque taille s’affiche lors du choix.</p>
<ul>
<li><strong>Sweat à col rond :</strong> 50 % coton, 50 % polyester, prérétréci, coupe classique, col côtelé avec élasthanne, doubles coutures au col, aux épaules, aux emmanchures, aux poignets et à l’ourlet. Le blanc peut paraître plutôt crème.</li>
<li><strong>Hoodie bio :</strong> avec capuche, 80–85 % coton bio et 15–20 % polyester recyclé selon le lieu de production, tissu d’épaisseur moyenne, coupe unisexe, demi-lune au dos. Comparez les mesures avec un hoodie qui vous va bien.</li>
</ul>
</div>''',
'poster-zum-selbstgestalten':'''<div class="ls-produktdetails">
<h4>Comparaison des matières</h4>
<p>Données du fabricant. Le prix de chaque version s’affiche en haut lors du choix.</p>
<ul>
<li><strong>Papier mat :</strong> papier épais et mat ; épaisseur 0,26 mm ; 189 g/m² ; papier du Japon.</li>
<li><strong>Papier photo brillant :</strong> papier photo en partie brillant, en partie mat ; épaisseur 0,25 mm ; résiste aux traces de doigts ; papier du Japon.</li>
<li><strong>Toile :</strong> mélange polyester et coton ; épaisseur totale 3,18 cm ; 344 g/m² (± 25 g/m²) ; ne se décolore pas ; tendue à la main sur un châssis en bois massif ; attache comprise.</li>
<li><strong>Encadré noir ou blanc :</strong> impression sur papier épais et mat ; 189 g/m² ; cadre en aulne ; vitre en Acrylite ; matériel de fixation compris.</li>
<li><strong>Encadré chêne :</strong> impression sur papier épais et mat ; 189 g/m² ; cadre en chêne massif ; vitre en Acrylite ; matériel de fixation compris.</li>
</ul>
</div>''',
'unisex-t-shirt-selbst-gestalten':'''<div class="ls-produktdetails">
<h4>Comparaison des matières</h4>
<p>Données du fabricant. Le prix de chaque tissu s’affiche en haut lors du choix.</p>
<ul>
<li><strong>Coton peigné :</strong> 100 % coton peigné filé à l’anneau (les teintes chinées contiennent du polyester) ; 142 g/m² ; prérétréci ; un peu transparent, surtout dans les teintes claires.</li>
<li><strong>Coton bio :</strong> 100 % coton bio filé à l’anneau ; 180 g/m² ; jersey simple ; coton bio certifié GOTS et OCS ; tissu certifié OEKO-TEX® STANDARD 100 ; PETA-Approved Vegan.</li>
<li><strong>Coton épais :</strong> 100 % coton filé à l’anneau ; 206,8 g/m² ; teint en pièce ; coupe décontractée ; col et épaules renforcés par une bande de sergé.</li>
</ul>
</div>'''}
MASS_DE='''<div id="poster-formatmasse">
<h4>Druckformat von Fotopapier und Leinwand</h4>
<table>
<thead><tr><th>Auswahl</th><th>Druckformat</th></tr></thead>
<tbody>
<tr><td>30×40 cm</td><td>12×16″ (rund 30,5×40,6 cm)</td></tr>
<tr><td>50×70 cm</td><td>20×28″ (rund 50,8×71,1 cm)</td></tr>
<tr><td>70×100 cm, nur Leinwand</td><td>28×40″ (rund 71,1×101,6 cm)</td></tr>
</tbody>
</table>
</div>'''
MASS_FR=MASS_DE.replace('Druckformat von Fotopapier und Leinwand','Format réel du papier photo et de la toile').replace('<th>Auswahl</th><th>Druckformat</th>','<th>Choix</th><th>Format réel</th>').replace('rund','environ').replace('70×100 cm, nur Leinwand','70×100 cm, toile uniquement')
def liste(d): return '<div class="ls-produktdetails">\n<h4>%s</h4>\n<ul>\n%s\n</ul>\n</div>'%(d[0],'\n'.join('<li><strong>%s:</strong> %s</li>'%(k,v) for k,v in d[1])) if d[1] else ''
def teil(x,sp):
    dp=' :' if sp=='fr' else ':'
    a='<p>%s</p>\n<h3>%s</h3>\n<ol>\n%s\n</ol>'%(x['intro'],x['h'],'\n'.join('<li><strong>%s%s</strong> %s</li>'%(k,dp,v) for k,v in x['s']))
    for q in x['p']: a+='\n<p>%s</p>'%q
    return a
out={}
for h,t in T.items():
    s=P[h]['descriptionHtml']
    m=re.search(r'<div class="lspod-designer[^>]*></div>\s*<script[\s\S]*?</script>',s);assert m,h
    ed=m.group(0)
    v63=re.search(r'<!-- lx-v63-editor:start[\s\S]*?<!-- lx-v63-editor:end -->',s)
    ed_ganz=v63.group(0) if v63 else ed+'\n<hr>'
    assert ed in ed_ganz
    liefer_oben=re.search(r'<p class="ls-liefer"[\s\S]*?</p>',s)
    versand=re.search(r'<h3>Versand &amp; Lieferung</h3><p>[\s\S]*?</p>',s)
    ret=re.search(r'<div class="ls-pod-retoure"[\s\S]*?</div>',s)
    rat=re.search(r'<div style="border-left:3px solid #d9e7d9[\s\S]*?</div>',s)
    mat=re.search(r'<div class="lx-material">[\s\S]*?</div>',s)
    pd=re.search(r'<div class="ls-produktdetails">\s*<h4>Materialien im Vergleich</h4>[\s\S]*?</div>',s)
    tags=P[h]['tags'];g=[k for k in WEG if 'sg-'+k in tags];assert len(g)>=1,(h,tags);g=g[0]
    R=ret.group(0).replace('nach Erhält','nach Erhalt') if ret else ''
    M=''
    if mat:
        M=mat.group(0)
        M=re.sub(r' · <a href="/fr/pages/[^>]*>[^<]*</a>','',M)
    if pd: M=re.sub(r' Die Beschreibung weiter oben bezieht sich auf [\s\S]*?</p>','</p>',pd.group(0))
    de=[]
    if liefer_oben: de.append(liefer_oben.group(0))
    de+= [ed_ganz,teil(t['de'],'de')]
    if h.startswith('poster'): de.append(MASS_DE)
    if M: de.append(M)
    if t['de']['d']: de.append(liste(('Produktdetails',t['de']['d'])))
    if R: de.append(R)
    if rat: de.append(rat.group(0))
    de.append('<p>Mehr davon: <a href="/collections/sg-%s">%s</a></p>'%(g,WEG[g][0]))
    if versand: de.append(versand.group(0))
    de='\n'.join(x for x in de if x)
    tage=re.search(r'(\d+)–(\d+) Werktage',(versand or liefer_oben).group(0));
    fr=[ed_ganz,teil(t['fr'],'fr')]
    if h.startswith('poster'): fr.append(MASS_FR)
    if h in FR_MAT: fr.append(FR_MAT[h])
    elif M: raise SystemExit('FR-Material fehlt '+h)
    if t['fr']['d']: fr.append(liste(('Détails du produit',t['fr']['d'])).replace(':</strong>',' :</strong>'))
    fr.append(FR_RET)
    fr.append('<p>Voir aussi : <a href="/fr/collections/sg-%s">%s</a></p>'%(g,WEG[g][1]))
    fr.append('<h3>Livraison</h3><p>Délai indicatif en Suisse : %s à %s jours ouvrés. Impression à la commande. Livraison uniquement en Suisse et au Liechtenstein.</p>'%tage.groups())
    fr='\n'.join(fr)
    assert ed in de and ed in fr and de.count('lspod-designer')==s.count('lspod-designer') ,(h,de.count('lspod-designer'),s.count('lspod-designer'))
    sicht=re.sub(r'<script[\s\S]*?</script>|<!--[\s\S]*?-->','',de)
    assert not re.search(r'\b(votre|vous|Guide des|Aide|ß|öl>|Erhält\b|Wäre\b)',sicht),h
    out[h]=dict(id=P[h]['id'],de=de,fr=fr,seo_d=t['seo_d'],seo_t=t.get('seo_t'),fr_titel=t.get('fr_titel'),fr_mt=t.get('fr_mt'),fr_md=t.get('fr_md'))
    alt=len(re.sub(r'<[^>]+>','',re.sub(r'<script[\s\S]*?</script>','',s)));neu=len(re.sub(r'<[^>]+>','',sicht))
    print('%-52s Text %5d → %5d | FR %5d | Retoure %s Material %s Versand %s'%(h[:52],alt,neu,len(re.sub(r'<[^>]+>','',re.sub(r'<script[\s\S]*?</script>','',fr))),bool(ret),bool(M),tage.group(0)))
json.dump(out,open(B+'texte/neu.json','w'),ensure_ascii=False,indent=1)
