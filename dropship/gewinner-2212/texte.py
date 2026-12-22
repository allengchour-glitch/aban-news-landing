"""Neue Texte 22.12.2026. Wird von anwenden.py gelesen."""
H='rizinusol-wickel-wiederverwendbar-bauch-nacken'
def wickel(alt,fr=False):
    # Kopf bis zum Block ls-produktdetails neu, Details + Ratgeber-Kasten bleiben, toter Linkblock neu
    i=alt.index('<div class="ls-produktdetails">'); j=alt.index('<!-- ls-riz-link-v1 -->')
    mitte=alt[i:j]
    if fr:
        kopf='''<p>Enveloppement en tissu réutilisable pour les applications d'huile de ricin, aussi appelé « castor oil pack » en anglais. Imbibez l'insert d'huile de ricin, posez-le sur le ventre ou autour du cou et fermez-le avec des boutons, un velcro ou un élastique.</p>
<p><strong>Set ventre + cou : CHF 22.90.</strong> C'est CHF 6 de plus que l'enveloppement abdominal à velcro seul (CHF 16.90) et CHF 5 de plus que le modèle à boutons (CHF 17.90).</p>
<h3>Quelle fermeture choisir ?</h3><ul>
<li><strong>Velcro :</strong> deux larges bandes passées dans des boucles. Le modèle le plus commandé chez nous.</li>
<li><strong>Boutons :</strong> deux bandes avec une rangée de boutonnières.</li>
<li><strong>Élastique :</strong> de fins cordons élastiques des deux côtés.</li>
</ul>
<h3>Caractéristiques principales</h3><ul>
<li>Réutilisable au lieu de lingettes jetables</li>
<li>Enveloppement abdominal 24 × 48 cm, enveloppement pour le cou séparé ou en set</li>
<li>Quatre couleurs : kaki, blanc, rose, noir (en noir, l'enveloppement abdominal seul existe uniquement avec velcro)</li>
</ul>
<p><strong>L'huile de ricin n'est pas comprise.</strong> Utilisez une huile de ricin pure, pressée à froid.</p>
<h3>Questions fréquentes</h3>
<p><strong>Comment utiliser l'enveloppement sur le ventre ?</strong><br>Répartissez une à deux cuillères à soupe d'huile sur l'insert, posez l'enveloppement sur le ventre et fermez-le sans serrer. En général, on le garde 20 à 45 minutes.</p>
<p><strong>Peut-on le porter la nuit ?</strong><br>Certaines personnes le font. L'huile tache : placez un vieux linge dessous et portez de vieux vêtements. Testez d'abord l'huile sur une petite zone de peau.</p>
<p><strong>Quelle est la taille ?</strong><br>L'enveloppement abdominal mesure 24 × 48 cm. Le fournisseur n'indique pas de tour de taille.</p>
'''
        k=('Autre produit à l\'huile de ricin','/fr/products/rizinusol-roll-on-fur-haar-kopfhaut-10-ml-737089','Roll-on d\'huile de ricin · 10 ml','— bille roll-on, pratique pour les déplacements','/fr/collections/rizinusoel','Voir tous les produits à l\'huile de ricin')
    else:
        kopf='''<p>Wiederverwendbarer Stoffwickel für Anwendungen mit Rizinusöl, auf Englisch «Castor Oil Pack». Einlage mit Rizinusöl beträufeln, um Bauch oder Nacken legen und mit Knöpfen, Klett oder Gummiband schliessen.</p>
<p><strong>Set mit Bauch- und Nackenwickel: CHF 22.90.</strong> Das sind CHF 6 mehr als der Bauchwickel mit Klett allein (CHF 16.90) und CHF 5 mehr als der mit Knöpfen (CHF 17.90).</p>
<h3>Welcher Verschluss passt zu dir?</h3><ul>
<li><strong>Klett:</strong> zwei breite Bänder, durch Schnallen geführt. Wird bei uns am häufigsten bestellt.</li>
<li><strong>Knöpfe:</strong> zwei Bänder mit einer Reihe Knopflöcher.</li>
<li><strong>Gummiband:</strong> dünne elastische Kordeln auf beiden Seiten.</li>
</ul>
<h3>Das zeichnet es aus</h3><ul>
<li>Wiederverwendbar statt Einweg-Tücher</li>
<li>Bauchwickel 24 × 48 cm, Nackenwickel einzeln oder im Set</li>
<li>Vier Farben: Khaki, Weiss, Rosa, Schwarz (in Schwarz gibt es den Bauchwickel einzeln nur mit Klett)</li>
</ul>
<p><strong>Rizinusöl ist nicht enthalten.</strong> Für den Wickel brauchst du reines, kaltgepresstes Rizinusöl.</p>
<h3>Häufige Fragen</h3>
<p><strong>Wie legst du den Rizinusöl-Wickel am Bauch an?</strong><br>Ein bis zwei Esslöffel Öl auf der Einlage verteilen, den Wickel auf den Bauch legen und locker schliessen. Üblich sind 20 bis 45 Minuten.</p>
<p><strong>Geht das auch über Nacht?</strong><br>Manche machen das. Öl macht Flecken: Leg ein altes Tuch unter und trag alte Kleidung. Teste das Öl vorher an einer kleinen Hautstelle.</p>
<p><strong>Wie gross ist der Wickel?</strong><br>Der Bauchwickel misst 24 × 48 cm. Einen passenden Bauchumfang gibt der Lieferant nicht an.</p>
'''
        k=('Weiteres Rizinusöl-Produkt bei uns','/products/rizinusol-roll-on-fur-haar-kopfhaut-10-ml-737089','Rizinusöl Roll-On · 10 ml','— Roll-on-Kugel, handlich für unterwegs','/collections/rizinusoel','Alle Rizinusöl-Produkte ansehen')
    fuss=f'''<!-- ls-riz-link-v1 -->
<div class="ls-riz-verwandt" style="border-top:1px solid #e6e6e6;margin:14px 0 0;padding-top:11px;font-size:14px;line-height:1.6">
<strong>{k[0]}:</strong> <a href="{k[1]}">{k[2]}</a> <span style="opacity:.75">{k[3]}</span><br>
<a href="{k[4]}">{k[5]}</a>
</div>'''
    return kopf+mitte+fuss

ART_DE=[ # (alt, neu, Anzahl)
('Deshalb bestehen brauchbare Wickel aus zwei Lagen:</p>','Im Handel gibt es deshalb auch Wickel aus zwei Lagen, zum Beispiel:</p>',1),
('<p>Ohne die äussere Schicht braucht es ein Handtuch darunter, und das ist nach drei Anwendungen\nunrettbar. Wiederverwendbare Wickel sind aus genau diesem Grund praktischer als Einweg-Tücher —\nund über ein Jahr gerechnet deutlich günstiger.</p>',
 '<p>Ohne eine solche äussere Schicht leg ein altes Tuch unter, das Flecken bekommen darf.</p>\n<p><strong>Unser Wickel:</strong> Der Lieferant nennt als Material nur «Stoff». Eine Angabe zu Baumwolle oder PUL\nliegt uns nicht vor. Rechne deshalb damit, dass Öl durchdringen kann, und leg ein altes Tuch unter.</p>',1),
('Der Wickel: warum das Material entscheidet','Der Wickel: worauf es beim Material ankommt',1),
('wird der Wickel von Hand mit etwas Natron und mildem\nWaschmittel ausgewaschen und an der Luft getrocknet — nicht in den Trockner, die PUL-Schicht\nverträgt keine Hitze.',
 'waschen viele ihren Wickel von Hand mit etwas Natron und mildem\nWaschmittel und trocknen ihn an der Luft. Wickel mit PUL-Schicht gehören nicht in den Trockner. Für unseren\nWickel gibt der Lieferant keine Waschanleitung an.',1),
('<li>Wickel: Bio-Baumwolle innen, PUL aussen, sonst leidet die Wäsche.</li>','<li>Wickel: Öl macht Flecken. Altes Tuch unterlegen und alte Kleidung tragen.</li>',1),
('Wie pflege ich meinen Rizinusöl-Wickel und','Wie pflegt man einen Rizinusöl-Wickel und',2),
('wäschst du den Wickel von Hand mit Natron und mildem Waschmittel und lässt ihn an der Luft trocknen, da die PUL-Schicht keine Hitze verträgt.',
 'waschen viele ihren Wickel von Hand mit Natron und mildem Waschmittel und lassen ihn an der Luft trocknen. Halte dich an die Angaben des Herstellers; für unseren Wickel liegt keine Waschanleitung vor.',2),
('Ein Rizinusöl-Wickel ist ein Stück Stoff','Ein Rizinusöl-Wickel ist ein Stück Stoff',2),
('Set Bauch + Nacken CHF 22.90. Das Öl ist nicht im Lieferumfang.</span>','Set Bauch + Nacken CHF 22.90. Das Öl ist nicht im Lieferumfang. Lieferung in die Schweiz und nach Liechtenstein.</span>',1),
('und wann sollte ich ihn nicht benutzen?','und wann verzichtet man darauf?',2),
]
ART_FR=[
("C'est pourquoi les bonnes compresses se composent de deux couches :</p>","On trouve donc aussi dans le commerce des compresses à deux couches, par exemple :</p>",1),
("<p>Sans la couche extérieure, il faut mettre une serviette dessous, et celle-ci est perdue après trois applications. Les compresses réutilisables sont, pour cette raison précisément, plus pratiques que les lingettes jetables — et nettement moins chères sur une année.</p>",
 "<p>Sans cette couche extérieure, placez dessous un vieux linge qui peut être taché.</p>\n<p><strong>Notre compresse :</strong> le fournisseur indique seulement « tissu » comme matière. Nous n'avons aucune indication de coton ou de PUL. L'huile peut donc traverser : placez un vieux linge dessous.</p>",1),
("La compresse : pourquoi la matière est décisive","La compresse : ce qui compte pour la matière",1),
("la compresse se lave à la main avec un peu de bicarbonate et une lessive douce, puis sèche à l'air libre — pas au sèche-linge, la couche PUL ne supporte pas la chaleur.",
 "beaucoup lavent leur compresse à la main avec un peu de bicarbonate et une lessive douce, puis la laissent sécher à l'air libre. Les compresses avec une couche PUL ne vont pas au sèche-linge. Pour notre compresse, le fournisseur ne donne pas de consignes de lavage.",1),
("<li>Compresse : coton bio à l'intérieur, PUL à l'extérieur, sinon le linge en souffre.</li>","<li>Compresse : l'huile tache. Placez un vieux linge dessous et portez de vieux vêtements.</li>",1),
("Comment entretenir ma compresse à l'huile de ricin et quand ne faut-il pas l'utiliser ?","Comment entretenir une compresse à l'huile de ricin et quand faut-il y renoncer ?",2),
("lavez la compresse à la main avec du bicarbonate et une lessive douce et laissez-la sécher à l'air libre, car la couche PUL ne supporte pas la chaleur.",
 "beaucoup lavent leur compresse à la main avec du bicarbonate et une lessive douce et la laissent sécher à l'air libre. Suivez les indications du fabricant ; pour notre compresse, il n'y a pas de consignes de lavage.",2),
("L'huile n'est pas comprise dans la livraison.</span>","L'huile n'est pas comprise dans la livraison. Livraison en Suisse et au Liechtenstein.</span>",1),
]
KOLL=dict(
 body='''<p>Hier findest du unsere Artikel rund um Rizinusöl: den <a href="/products/rizinusol-wickel-wiederverwendbar-bauch-nacken">wiederverwendbaren Rizinusöl-Wickel</a> für Bauch und Nacken und den <a href="/products/rizinusol-roll-on-fur-haar-kopfhaut-10-ml-737089">Rizinusöl Roll-On</a> für Haar und Kopfhaut mit 10 ml.</p>
<p>Den Wickel gibt es einzeln oder als Set, mit Klett, Knöpfen oder Gummiband. Das Öl ist beim Wickel nicht enthalten. Ablauf, Dauer und Ölmenge stehen im Ratgeber <a href="/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung">Rizinusöl-Wickel richtig anwenden</a>.</p>
<p><strong>Was wir nicht behaupten:</strong> Rizinusöl ist ein Pflegeöl, kein Heilmittel. Zu medizinischen Wirkungen machen wir keine Aussagen.</p>''',
 title='Rizinusöl: Wickel und Roll-On kaufen | LuxeStyle',
 desc='Wiederverwendbarer Rizinusöl-Wickel für Bauch und Nacken, einzeln oder als Set, dazu Roll-On mit 10 ml. Versand CH ab CHF 4.90, TWINT und Klarna.',
 fr=dict(body_html='''<p>Nos articles autour de l'huile de ricin : la <a href="/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken">compresse réutilisable</a> pour le ventre et la nuque et le <a href="/fr/products/rizinusol-roll-on-fur-haar-kopfhaut-10-ml-737089">roll-on à l'huile de ricin</a> de 10 ml pour les cheveux et le cuir chevelu.</p>
<p>La compresse existe à l'unité ou en set, avec velcro, boutons ou élastique. L'huile n'est pas comprise. Le déroulement est expliqué dans le guide <a href="/fr/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung">Bien utiliser une compresse à l'huile de ricin</a>.</p>
<p><strong>Ce que nous n'affirmons pas :</strong> l'huile de ricin est une huile de soin, pas un remède.</p>''',
 title='Huile de ricin',meta_title="Huile de ricin : compresses et roll-on | LuxeStyle",
 meta_description="Compresse réutilisable pour le ventre et la nuque, à l'unité ou en set, et roll-on de 10 ml. Livraison en Suisse dès CHF 4.90, TWINT et Klarna."))

SORGLOS_AB='<div style="background:#f7faf7'
LED=dict(id=15450836566401,title='Wasserwellen-Lampe · LED-Projektor mit Fernbedienung',
 st='Wasserwellen-Lampe: LED-Projektor mit Fernbedienung',
 sd='Die LED-Lampe wirft Wasserwellen an Wand und Decke. 16 Farben, Fernbedienung, USB-Kabel, als Würfel oder Krone. Ab CHF 18.90, Versand CH ab CHF 4.90.',
 fr=dict(title="Lampe effet vagues d'eau · projecteur LED avec télécommande",meta_title="Lampe effet vagues d'eau : projecteur LED avec télécommande",
  meta_description="Cette lampe LED projette des vagues d'eau sur les murs et le plafond. 16 couleurs, télécommande, câble USB, cube ou couronne. Dès CHF 18.90."))
HAENGE=dict(id=16610153759111,title='Katzenhängematte fürs Fenster mit Saugnäpfen, faltbar',
 st='Katzenhängematte fürs Fenster mit Saugnäpfen, faltbar',
 sd='Fensterliege für Katzen, ohne Bohren montiert. Liegefläche 43 × 30 cm oder 52 × 30 cm, zwei Farben, drei Ausführungen. Ab CHF 34.90, Versand CH ab CHF 4.90.',
 kopf='''<!-- ls-var-v1 --><p>Diese Katzenhängematte befestigst du mit Saugnäpfen am Fenster, ohne zu bohren. Deine Katze liegt auf Fensterhöhe und schaut hinaus. Zum Verstauen lässt sich die Fensterliege falten.</p><h3>Welche Grösse?</h3><ul>
<li><strong>S:</strong> Liegefläche 43 × 30 cm</li>
<li><strong>M:</strong> Liegefläche 52 × 30 cm</li>
</ul><h3>Das zeichnet es aus</h3><ul>
<li>Befestigung mit Saugnäpfen, ohne Bohren</li>
<li>Faltbar</li>
<li>Hellblau oder Milchgelb</li>
<li>Drei Ausführungen: schlicht, mit Pfoten oder mit Bommeln</li>
</ul><p>Eine Traglast gibt der Lieferant nicht an. Reinige das Glas vor der Montage und prüfe den Halt mit der Hand, bevor deine Katze daraufspringt. Kontrolliere die Saugnäpfe danach regelmässig.</p>
''',
 kopf_fr='''<!-- ls-var-v1 --><p>Ce hamac pour chat se fixe à la fenêtre avec des ventouses, sans percer. Votre chat s'allonge à hauteur de fenêtre et regarde dehors. Le hamac se plie pour le rangement.</p><h3>Quelle taille ?</h3><ul>
<li><strong>S :</strong> surface de couchage 43 × 30 cm</li>
<li><strong>M :</strong> surface de couchage 52 × 30 cm</li>
</ul><h3>Caractéristiques principales</h3><ul>
<li>Fixation par ventouses, sans percer</li>
<li>Pliable</li>
<li>Bleu clair ou jaune lait</li>
<li>Trois modèles : simple, avec pattes ou avec pompons</li>
</ul><p>Le fournisseur n'indique pas de charge maximale. Nettoyez la vitre avant le montage et vérifiez la tenue à la main avant que votre chat y monte. Contrôlez ensuite régulièrement les ventouses.</p>
''',
 fr=dict(title='Hamac pour chat à fixer à la fenêtre, avec ventouses, pliable',meta_title='Hamac pour chat à fixer à la fenêtre, avec ventouses',
  meta_description='Couchage de fenêtre pour chats, montage sans percer. Surface 43 × 30 cm ou 52 × 30 cm, deux couleurs, trois modèles. Dès CHF 34.90.'))
ARM=dict(id=15447581327745,title='Kupferarmband mit Magneten, offene Spange',
 st='Kupferarmband mit Magneten, offene Spange, 8 mm breit',
 sd='Offene Armspange aus Kupfer mit Magneten an den Enden, 8 mm breit, drei Muster im Retro-Stil. CHF 15.90, Versand CH ab CHF 4.90.',
 kopf='''<!-- ls-var-v1 --><p>Offene Armspange aus Rotkupfer im Retro-Stil. An den Enden sitzen innen je drei kleine Magnete. Das Armband hat keinen Verschluss, du schiebst es seitlich über das Handgelenk. Zur Auswahl stehen drei Muster.</p><h3>Das zeichnet es aus</h3><ul>
<li>Rotkupfer, laut Lieferant 99,99 % rein, mit galvanisierter Oberfläche</li>
<li>Offene Spange ohne Verschluss</li>
<li>Breite 8 mm, Länge 175 mm (Angaben des Lieferanten)</li>
<li>Drei Muster: Linien und Gitter, Wellenranken oder Stufenmuster</li>
</ul><p>Das Armband ist ein Schmuckstück. Es enthält Magnete: Wenn du einen Herzschrittmacher oder ein anderes elektronisches Implantat trägst, frag vorher ärztlich nach.</p>
''',
 var={'CBG030':'Linien und Gitter','CBG026':'Wellenranken','CBG425':'Stufenmuster'})
NAPF=dict(id=15500928680321,title='Katzennapf mit Sensordeckel, öffnet automatisch',
 st='Katzennapf mit Deckel, öffnet automatisch per Sensor',
 sd='Der Deckel öffnet, wenn deine Katze kommt, und schliesst danach. Napf aus Kunststoff, Edelstahl oder Keramik, mit Akku und Ladekabel. Kein Timer.',
 kopf='''<!-- ls-var-v1 --><p>Bei diesem Katzennapf öffnet ein Bewegungssensor den durchsichtigen Deckel, wenn deine Katze kommt, und schliesst ihn danach wieder. So liegt das Futter nicht offen da. Der Napf läuft mit Akku, du kannst ihn also ohne Kabel aufstellen.</p><p><strong>Gut zu wissen:</strong> Das ist kein Futterautomat mit Timer. Der Napf teilt keine Portionen ab und kühlt nicht, du füllst ihn von Hand.</p><h3>Welcher Napf?</h3><ul>
<li><strong>Kunststoff (PP):</strong> 360 ml</li>
<li><strong>Edelstahl:</strong> 380 ml</li>
<li><strong>Keramik:</strong> 280 ml</li>
</ul><h3>Das zeichnet es aus</h3><ul>
<li>Deckel öffnet und schliesst per Bewegungssensor</li>
<li>Kabelloser Betrieb mit Akku, Ladekabel inklusive</li>
<li>Gehäuse aus Kunststoff</li>
</ul>
''',
 var={'Lithium Batterie PP':'Kunststoff (PP)','Lithium Edelstahl':'Edelstahl','Lithium Elektrokeramik':'Keramik'})
