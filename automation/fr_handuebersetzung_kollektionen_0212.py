#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_handuebersetzung_kollektionen_0212.py — vier von Hand übersetzte Kollektionen (02.12.2026), registriert über fr_uebersetzen.registrieren().

ANLASS: Der FR-Nachtbatch (00:45 UTC) kam bei den Kollektionen nur bis «beauty-pflege» und «nachtwaesche-pyjamas»: danach war das Groq-Tageskontingent
aller Modelle/Schlüssel leer («RuntimeError Groq-Tageskontingent aller Modelle/Schlüssel erschöpft»), und bei «weihnachten-2026» schlug die Längenprüfung an
(«Weihnachten 🎄» → «Noël 🎄» = ×0.46). fr_stand.py meldete danach: weihnachten-2026 «veraltet», wasserfester-schmuck und personalisierte-ringe «unvollständig»
(FR-Landeseiten 5 von 18 mit Lücke). Die letzten zwei Bestellungen über /fr/-Seiten (#1046, #1052) zeigen, dass diese Besucher kaufen → von Hand, wie am 01.12.
(fr_handuebersetzung_0112.py), Struktur garantiert: der französische body_html entsteht aus dem deutschen, indem NUR Textstücke ersetzt werden
(Tags, Kommentare, Klassen bleiben byte-gleich; interne Links bekommen das Präfix /fr). Jedes Feld läuft durch fr_uebersetzen.pruefe() — inklusive der neuen
Fristen-Prüfung («jours ouvrés» nur, wo das Original «Werktage» sagt) — ein Befund schreibt NICHTS. Sie-Form durchgehend («vous»).
Wortwahl wie in den vorhandenen FR-Texten: «dès CHF 50 après rabais», «30 jours pour retourner», «après déduction des rabais», «–10 % avec le code WELCOME10».

  python3 automation/fr_handuebersetzung_kollektionen_0212.py [--live]      (ohne --live: nur prüfen und den sichtbaren Text zeigen)
"""
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

# Bausteine, die in mehreren Kollektionen wörtlich gleich vorkommen
FAQ_KOPF = ("<h2>Häufige Fragen</h2>", "<h2>Questions fréquentes</h2>")
LIEFERUNG = ('''<h3>Wie lange dauert die Lieferung?</h3><p>In die Schweiz rechnest du im Direktversand mit 10–20 Werktagen, nach Liechtenstein mit 15–45 Tagen. Massgeblich ist das Lieferdatum auf der Produktseite.</p>''',
             '''<h3>Combien de temps dure la livraison ?</h3><p>Pour la Suisse, comptez en expédition directe 10–20 jours ouvrés, pour le Liechtenstein 15–45 jours. La date de livraison indiquée sur la fiche produit fait foi.</p>''')

KOLLEKTIONEN = {
    "c:weihnachten-2026": {
        "title": "Fêtes de Noël 🎄",
        "meta_title": "Décorations de Noël, pyjamas de Noël & cadeaux | LuxeStyle",
        "meta_description": "Décorations de Noël, pulls de Noël et pyjamas de famille, housses de coussin et cadeaux pour chiens et chats. Commandez à temps, livraison en Suisse.",
        "ersetze": [
            ('''Weihnachten 2026 bei LuxeStyle: rund 300 Artikel, die du heute bestellen kannst, die meisten unter CHF 30. Den grössten Teil macht die Deko aus: LED-Kerzen, Glocken mit Tannenzweig, Girlanden, Christbaumschmuck zum Selbermachen und Stuhlhussen im Schneemann-Look. Dazu kommen <a href="/collections/weihnachtspullover">Weihnachtspullover, Hoodies</a> und <a href="/collections/weihnachtspyjama-familie">Pyjamas im Partnerlook für die ganze Familie</a>, Kissenbezüge fürs Sofa und für Hund und Katze Halsbänder mit Schleife, Spielzeug und ein Countdown-Kalender.''',
             '''Noël 2026 chez LuxeStyle : environ 300 articles que vous pouvez commander dès aujourd'hui, la plupart à moins de CHF 30. La plus grande partie est constituée de décorations : bougies LED, cloches avec branche de sapin, guirlandes, décorations de sapin à fabriquer soi-même et housses de chaise façon bonhomme de neige. S'y ajoutent des <a href="/fr/collections/weihnachtspullover">pulls de Noël et hoodies</a> et des <a href="/fr/collections/weihnachtspyjama-familie">pyjamas assortis pour toute la famille</a>, des housses de coussin pour le canapé et, pour chiens et chats, des colliers à nœud, des jouets et un calendrier de compte à rebours.'''),
            ('''🎄 Für Weihnachten: <a href="/collections/spielzeug-ch-lager">Spielzeug ab Schweizer Lager</a> kommt in der Schweiz am schnellsten an – das genaue Lieferdatum siehst du auf jeder Produktseite und in der Kasse. Ware im Direktversand aus Asien kommt nicht sicher vor Weihnachten an.''',
             '''🎄 Pour Noël : les <a href="/fr/collections/spielzeug-ch-lager">jouets en stock en Suisse</a> arrivent le plus vite en Suisse – la date de livraison exacte figure sur chaque fiche produit et à la caisse. Les articles expédiés directement d'Asie n'arrivent pas à coup sûr avant Noël.'''),
            ("<h2>Christbaumschmuck und Weihnachtskugeln</h2>", "<h2>Décorations de sapin et boules de Noël</h2>"),
            ('''Für den Christbaum gibt es Weihnachtskugeln in mehreren Varianten: <a href="/products/30er-set-weihnachtskugeln-6-cm-629400">Weihnachtskugeln im 30er-Set</a> mit 6 cm, <a href="/products/retro-weihnachtskugeln-12er-set-615500">Retro-Weihnachtskugeln im 12er-Set</a>, <a href="/products/weihnachtskugeln-antik-look-601300">Weihnachtskugeln im Antik-Look</a> und ein <a href="/products/christbaumkugel-exquisites-design-geschenkball-647300">Christbaumkugel-Set in der Geschenkbox</a>. Wer lieber selbst bastelt, findet ein Häkel-Set für eigene Baumanhänger.''',
             '''Pour le sapin, il existe des boules de Noël en plusieurs variantes : <a href="/fr/products/30er-set-weihnachtskugeln-6-cm-629400">un lot de 30 boules de Noël</a> de 6 cm, <a href="/fr/products/retro-weihnachtskugeln-12er-set-615500">un lot de 12 boules de Noël rétro</a>, <a href="/fr/products/weihnachtskugeln-antik-look-601300">des boules de Noël effet ancien</a> et <a href="/fr/products/christbaumkugel-exquisites-design-geschenkball-647300">un set de boules de sapin en coffret cadeau</a>. Si vous préférez bricoler, vous trouverez un kit de crochet pour fabriquer vos propres suspensions de sapin.'''),
            ('''<h2>Rechtzeitig bestellen</h2><p>Viele Artikel kommen per Direktversand. Die genaue Lieferzeit steht auf jeder Produktseite. Wer alles bis Weihnachten zu Hause haben will, bestellt am besten früh und prüft die Lieferangabe beim Artikel.</p>''',
             '''<h2>Commander à temps</h2><p>De nombreux articles sont expédiés directement. Le délai de livraison exact figure sur chaque fiche produit. Si vous voulez tout avoir à la maison avant Noël, le mieux est de commander tôt et de vérifier l'indication de livraison sur l'article.</p>'''),
            ('''<strong>Mehr Ideen:</strong> <a href="/collections/geschenke-fuer-sie">Geschenke für sie</a> · <a href="/collections/geschenke-fuer-ihn">Geschenke für ihn</a> · <a href="/collections/geschenke-fuer-kinder">Geschenke für Kinder</a> · <a href="/collections/adventskalender">Adventskalender</a> · <a href="/collections/weihnachtspyjama-familie">Weihnachtspyjamas für die Familie</a> · <a href="/collections/weihnachtspullover">Weihnachtspullover</a> · <a href="/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen">Ratgeber: Weihnachtsgeschenke 2026</a>''',
             '''<strong>Plus d'idées :</strong> <a href="/fr/collections/geschenke-fuer-sie">Cadeaux pour elle</a> · <a href="/fr/collections/geschenke-fuer-ihn">Cadeaux pour lui</a> · <a href="/fr/collections/geschenke-fuer-kinder">Cadeaux pour enfants</a> · <a href="/fr/collections/adventskalender">Calendriers de l'Avent</a> · <a href="/fr/collections/weihnachtspyjama-familie">Pyjamas de Noël pour la famille</a> · <a href="/fr/collections/weihnachtspullover">Pulls de Noël</a> · <a href="/fr/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen">Guide : cadeaux de Noël 2026</a>'''),
            ('''<p>🚚 Lieferzeit auf jeder Produktseite · Gratis-Versand in der Schweiz ab CHF 50 nach Rabatt · ↩️ 30 Tage Rückgabe · TWINT, Klarna oder Karte · –10 % auf die erste Bestellung mit Code WELCOME10</p>''',
             '''<p>🚚 Délai de livraison sur chaque fiche produit · Livraison gratuite en Suisse dès CHF 50 après rabais · ↩️ 30 jours pour retourner · TWINT, Klarna ou carte · –10 % sur la première commande avec le code WELCOME10</p>'''),
            ('''<strong>Passend dazu:</strong> <a href="/products/weihnachts-pyjama-sets-fur-die-ganze-familie-613100">Familien Pyjama Weihnachten</a></p><p class="ls-verwandt-eltern">Zur Übersicht: <a href="/collections/premium-geschenke">Geschenke &amp; Weihnachten</a>''',
             '''<strong>À associer :</strong> <a href="/fr/products/weihnachts-pyjama-sets-fur-die-ganze-familie-613100">Pyjama de Noël en famille</a></p><p class="ls-verwandt-eltern">Vue d'ensemble : <a href="/fr/collections/premium-geschenke">Cadeaux &amp; Noël</a>'''),
            ('''<h2>Häufige Fragen</h2><h3>Was findest du in der Weihnachtsauswahl?</h3><p>Rund 300 Artikel: Deko wie Christbaumkugeln, Girlanden und Lichter, dazu Weihnachtspullover und -pyjamas, Adventskalender sowie Artikel für Hund und Katze.</p>''',
             '''<h2>Questions fréquentes</h2><h3>Que trouvez-vous dans la sélection de Noël ?</h3><p>Environ 300 articles : décorations comme boules de sapin, guirlandes et lumières, ainsi que pulls et pyjamas de Noël, calendriers de l'Avent et articles pour chiens et chats.</p>'''),
            ('''<h3>Was kosten die Artikel?</h3><p>Ab CHF 14.90 bis CHF 100.00, der mittlere Einstiegspreis liegt bei CHF 20.90. Fast alle Artikel starten unter CHF 50.</p>''',
             '''<h3>Combien coûtent les articles ?</h3><p>De CHF 14.90 à CHF 100.00 ; le prix d'entrée médian est de CHF 20.90. Presque tous les articles commencent à moins de CHF 50.</p>'''),
            ('''<h3>Ab wann ist der Versand gratis?</h3><p>Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Standardversand in die Schweiz gratis, darunter kostet er CHF 7. Nach Liechtenstein kostet der Versand CHF 14.90. Die wenigen Artikel ab Schweizer Lager versenden wir in die Schweiz und nach Liechtenstein immer gratis.</p>''',
             '''<h3>À partir de quand la livraison est-elle gratuite ?</h3><p>À partir d'une commande de CHF 50 après déduction des rabais, la livraison standard en Suisse est gratuite ; en dessous, elle coûte CHF 7. Vers le Liechtenstein, la livraison coûte CHF 14.90. Les quelques articles en stock en Suisse sont toujours expédiés gratuitement vers la Suisse et le Liechtenstein.</p>'''),
            ('''<h3>Bis wann muss ich bestellen, damit es vor Weihnachten ankommt?</h3><p>Ein festes Datum sichern wir nicht zu: Im Direktversand rechnest du mit 10–20 Werktagen in die Schweiz und 15–45 Tagen nach Liechtenstein, ab Schweizer Lager meist mit kürzerer Wartezeit. Das voraussichtliche Lieferdatum steht bei jedem Artikel; je früher du bestellst, desto mehr Spielraum hast du.</p>''',
             '''<h3>Jusqu'à quand dois-je commander pour que cela arrive avant Noël ?</h3><p>Nous ne garantissons pas de date précise : en expédition directe, comptez 10–20 jours ouvrés vers la Suisse et 15–45 jours vers le Liechtenstein ; depuis le stock suisse, l'attente est généralement plus courte. La date de livraison prévue figure sur chaque article ; plus vous commandez tôt, plus vous avez de marge.</p>'''),
            ('''<h3>Wie kann ich bezahlen und zurückgeben?</h3><p>Du zahlst mit TWINT, Klarna (Rechnung), Karte, PayPal oder Apple Pay. Unbenutzte Artikel in der Originalverpackung kannst du innert 30 Tagen ab Erhalt zurückgeben; melde die Rückgabe per E-Mail an info@luxestyle.ch. Ausgenommen sind personalisierte Artikel, zum Beispiel mit Namen, und hygienisch versiegelte Artikel wie Kosmetik oder Socken, sobald die Versiegelung geöffnet ist, ausser bei einem Mangel.</p>''',
             '''<h3>Comment puis-je payer et retourner un article ?</h3><p>Vous payez par TWINT, Klarna (facture), carte, PayPal ou Apple Pay. Les articles non utilisés, dans leur emballage d'origine, peuvent être retournés dans un délai de 30 jours à compter de la réception ; annoncez le retour par e-mail à info@luxestyle.ch. Sont exclus les articles personnalisés, par exemple avec un nom, ainsi que les articles hygiéniques scellés, comme les cosmétiques ou les chaussettes, dès que le scellé est ouvert, sauf en cas de défaut.</p>'''),
        ],
    },
    "c:wasserfester-schmuck": {
        "title": "Bijoux résistants à l'eau",
        "meta_title": "Bijoux résistants à l'eau – sans ternissure | LuxeStyle Suisse",
        "meta_description": "Bijoux en acier inoxydable qui ne ternissent pas : douche, mains, lac. Bracelets, colliers, bagues & boucles d'oreilles. Livraison gratuite en Suisse dès CHF 50.",
        "ersetze": [
            ('''Schmuck, den du nicht ausziehen musst: Edelstahl und Titan-Edelstahl laufen nicht an — beim Duschen, Händewaschen, am See. In Gold- und Silber-Optik: Armbänder, Halsketten, Armreife, Ringe, Ohrringe und Sets.''',
             '''Des bijoux que vous n'avez pas besoin d'enlever : l'acier inoxydable et l'acier titane ne ternissent pas — sous la douche, en se lavant les mains, au bord du lac. En finition or et argent : bracelets, colliers, joncs, bagues, boucles d'oreilles et sets.'''),
            ('''<strong>Ehrlich dazu:</strong> Vergoldete Stücke sind anlauffrei, die Beschichtung mag aber keinen Dauerkontakt mit Chlor oder Salzwasser — nach dem Baden kurz abtrocknen, dann bleibt sie lange schön. Leder-, Perlen- und Muschel-Schmuck findest du bewusst NICHT in dieser Kategorie: die Materialien vertragen Wasser nicht.''',
             '''<strong>En toute franchise :</strong> les pièces plaquées or ne ternissent pas, mais le revêtement n'aime pas le contact prolongé avec le chlore ou l'eau salée — séchez-les brièvement après le bain, elles resteront belles longtemps. Les bijoux en cuir, en perles et en coquillages ne figurent volontairement PAS dans cette catégorie : ces matériaux ne supportent pas l'eau.'''),
            ('''<p>🚚 Lieferzeit auf jeder Produktseite · Versand in der Schweiz CHF 7, gratis ab CHF 50 · ↩️ 30 Tage Rückgabe · –10 % mit Code WELCOME10</p>''',
             '''<p>🚚 Délai de livraison sur chaque fiche produit · Livraison en Suisse CHF 7, gratuite dès CHF 50 · ↩️ 30 jours pour retourner · –10 % avec le code WELCOME10</p>'''),
            ('''<h2>Häufige Fragen</h2><h3>Aus welchem Material ist der wasserfeste Schmuck?</h3><p>Die meisten Artikel sind aus Edelstahl, teils vergoldet. Am häufigsten sind Armbänder, dazu kommen Ringe, Anhänger, Halsketten und Ohrringe, einige mit Zirkonia.</p>''',
             '''<h2>Questions fréquentes</h2><h3>En quelle matière sont les bijoux résistants à l'eau ?</h3><p>La plupart des articles sont en acier inoxydable, en partie plaqués or. Les bracelets sont les plus courants, auxquels s'ajoutent des bagues, des pendentifs, des colliers et des boucles d'oreilles, certains avec des zircones.</p>'''),
            ('''<h3>Ist jeder Artikel wirklich wasserfest?</h3><p>Ob ein Artikel als wasserfest oder anlauffrei beschrieben ist und welche Pflegehinweise gelten, steht auf seiner Produktseite. Verlass dich auf diese Angaben beim Artikel.</p>''',
             '''<h3>Chaque article est-il vraiment résistant à l'eau ?</h3><p>La fiche produit indique si un article est décrit comme résistant à l'eau ou non ternissant et quels conseils d'entretien s'appliquent. Fiez-vous à ces indications sur l'article.</p>'''),
            ('''<h3>Was kostet wasserfester Schmuck?</h3><p>Ab CHF 14.90 bis CHF 69.90, der mittlere Einstiegspreis liegt bei CHF 16.90, und fast alle Artikel starten unter CHF 25. Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Versand in die Schweiz gratis, darunter kostet er CHF 7.</p>''',
             '''<h3>Combien coûtent les bijoux résistants à l'eau ?</h3><p>De CHF 14.90 à CHF 69.90 ; le prix d'entrée médian est de CHF 16.90, et presque tous les articles commencent à moins de CHF 25. À partir d'une commande de CHF 50 après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 7.</p>'''),
            LIEFERUNG,
            ('''<h3>Kann ich Schmuck zurückgeben?</h3><p>Unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt; melde die Rückgabe per E-Mail an info@luxestyle.ch. Wird Schmuck mit Hautkontakt hygienisch versiegelt geliefert, ist er nach dem Öffnen der Versiegelung von der Rückgabe ausgenommen, ausser bei einem Mangel.</p>''',
             '''<h3>Puis-je retourner un bijou ?</h3><p>Inutilisé et dans son emballage d'origine, dans un délai de 30 jours à compter de la réception ; annoncez le retour par e-mail à info@luxestyle.ch. Si un bijou en contact avec la peau est livré scellé pour des raisons d'hygiène, il est exclu du retour une fois le scellé ouvert, sauf en cas de défaut.</p>'''),
        ],
    },
    "c:personalisierte-ringe": {
        "title": "Bagues personnalisées",
        "meta_title": "Bagues personnalisées en ligne | LuxeStyle CH",
        "meta_description": "Bagues personnalisées à acheter en ligne. Livraison en Suisse, livraison gratuite dès CHF 50 après rabais.",
        "ersetze": [
            ('''Hier findest du Ringe mit Gravur, mit Buchstaben oder Namen und mit Geburtsstein. Viele Modelle sind laut Artikelangabe mit Zirkonia besetzt, darunter einige Geburtsstein-Ringe. Als Material nennen die Artikel meist Kupfer, oft galvanisiert, bei einigen Edelstahl, Titanstahl oder Messing. Viele Ringe gibt es in den Farbtönen Silber, Gold oder Roségold, einige auch in Schwarz. Dazu kommen einige Ringe zum Studienabschluss und einige offene, verstellbare Modelle.''',
             '''Vous trouverez ici des bagues avec gravure, avec lettres ou prénoms et avec pierre de naissance. Selon la fiche de l'article, de nombreux modèles sont sertis de zircones, dont quelques bagues avec pierre de naissance. Comme matière, les articles indiquent le plus souvent du cuivre, souvent galvanisé, pour certains de l'acier inoxydable, de l'acier titane ou du laiton. De nombreuses bagues existent en argenté, doré ou or rose, certaines aussi en noir. S'y ajoutent quelques bagues de remise de diplôme et quelques modèles ouverts et réglables.'''),
            ('''<strong>So wählst du:</strong> Die Grösse wählst du bei den meisten Ringen als Nummer, bei vielen von 5 bis 13. Nur einige Artikel nennen ausdrücklich US-Grössen. Miss deshalb einen passenden Ring und vergleiche ihn mit einer Ringgrössentabelle. Material und Farbton stehen beim Artikel. Frag vor der Bestellung nach, wenn das Grössensystem unklar ist.''',
             '''<strong>Comment choisir :</strong> pour la plupart des bagues, vous choisissez la taille sous forme de numéro, pour beaucoup de 5 à 13. Seuls quelques articles mentionnent expressément des tailles US. Mesurez donc une bague qui vous va et comparez-la avec un tableau des tailles de bagues. La matière et la teinte figurent sur l'article. Posez-nous la question avant la commande si le système de tailles n'est pas clair.'''),
            ('''<h2>Häufige Fragen</h2><h3>Welche Ringgrösse brauche ich?</h3><p>Die meisten Ringe gibt es in den Grössen 5 bis 13, bei einigen Modellen ausdrücklich als US-Grösse angegeben (zum Beispiel US7). Die verfügbaren Grössen siehst du beim jeweiligen Ring.</p>''',
             '''<h2>Questions fréquentes</h2><h3>Quelle taille de bague me faut-il ?</h3><p>La plupart des bagues existent en tailles 5 à 13 ; pour certains modèles, la taille est expressément indiquée en US (par exemple US7). Les tailles disponibles figurent sur la fiche de chaque bague.</p>'''),
            ('''<h3>In welchen Farben und Materialien gibt es die Ringe?</h3><p>Viele Ringe kannst du in Silber- oder Goldton wählen. Je nach Modell sind sie aus Edelstahl oder Kupfer, teils mit Zirkonia oder Geburtsstein.</p>''',
             '''<h3>Dans quelles couleurs et matières existent les bagues ?</h3><p>Vous pouvez choisir de nombreuses bagues en ton argenté ou doré. Selon le modèle, elles sont en acier inoxydable ou en cuivre, en partie avec zircone ou pierre de naissance.</p>'''),
            ('''<h3>Was kostet ein personalisierter Ring?</h3><p>Ab CHF 14.90 bis CHF 44.90, der mittlere Einstiegspreis liegt bei CHF 17.90. Der Versand in die Schweiz kostet CHF 7 und ist ab CHF 50 Bestellwert nach Abzug von Rabatten gratis.</p>''',
             '''<h3>Combien coûte une bague personnalisée ?</h3><p>De CHF 14.90 à CHF 44.90 ; le prix d'entrée médian est de CHF 17.90. La livraison en Suisse coûte CHF 7 et est gratuite à partir d'une commande de CHF 50 après déduction des rabais.</p>'''),
            ('''<h3>Kann ich einen gravierten Ring zurückgeben?</h3><p>Ringe, die nach deinen Angaben graviert oder personalisiert werden, sind von der 30-Tage-Rückgabe ausgenommen. Bei einem Mangel oder einer Falschlieferung bekommst du nach Prüfung Ersatz oder dein Geld zurück. Melde dich dafür mit Foto innert 30 Tagen bei info@luxestyle.ch.</p>''',
             '''<h3>Puis-je retourner une bague gravée ?</h3><p>Les bagues gravées ou personnalisées selon vos indications sont exclues du retour sous 30 jours. En cas de défaut ou d'erreur de livraison, vous recevez après vérification un remplacement ou un remboursement. Contactez-nous à cet effet avec une photo dans un délai de 30 jours à info@luxestyle.ch.</p>'''),
            ('''<h3>Wie lange dauert die Lieferung, und wie kann ich bezahlen?</h3><p>In die Schweiz rechnest du im Direktversand mit 10–20 Werktagen; massgeblich ist das Datum auf der Produktseite. Du zahlst mit TWINT, Klarna (Rechnung), Karte, PayPal oder Apple Pay.</p>''',
             '''<h3>Combien de temps dure la livraison et comment puis-je payer ?</h3><p>Pour la Suisse, comptez en expédition directe 10–20 jours ouvrés ; la date indiquée sur la fiche produit fait foi. Vous payez par TWINT, Klarna (facture), carte, PayPal ou Apple Pay.</p>'''),
        ],
    },
    "c:herren-jeans-bootcut": {
        "title": "Bootcut & Flared",
        "meta_title": "Bootcut & Flared à acheter en ligne | LuxeStyle CH",
        "meta_description": "Bootcut & Flared pour hommes à acheter en ligne. Livraison en Suisse, livraison gratuite dès CHF 50 après rabais.",
        "ersetze": [
            ('''<p>Bootcut &amp; Flared aus unserer Auswahl «Jeans» für Herren.</p>''',
             '''<p>Bootcut &amp; Flared de notre sélection «Jeans» pour hommes.</p>'''),
            ('''<h2>Häufige Fragen</h2><h3>Was ist der Unterschied zwischen Bootcut und Flared?</h3><p>Bootcut-Jeans sitzen am Oberschenkel schmaler und werden zum Saum hin weiter; Flared-Jeans weiten sich stärker. Welchen Schnitt ein Artikel hat, steht im Titel und auf der Produktseite.</p>''',
             '''<h2>Questions fréquentes</h2><h3>Quelle est la différence entre bootcut et flared ?</h3><p>Les jeans bootcut sont plus ajustés sur la cuisse et s'évasent vers l'ourlet ; les jeans flared s'évasent davantage. La coupe d'un article figure dans le titre et sur la fiche produit.</p>'''),
            ('''<h3>Welche Stile gibt es?</h3><p>Die meisten Modelle sind Bootcut, dazu kommen einzelne Flared-Jeans. Die Titel nennen Vintage-, Washed- und Distressed-Optik; einzelne Modelle sind High-Waist, Loose-Fit oder Cropped.</p>''',
             '''<h3>Quels styles existe-t-il ?</h3><p>La plupart des modèles sont bootcut, auxquels s'ajoutent quelques jeans flared. Les titres mentionnent des looks vintage, washed et distressed ; certains modèles sont taille haute, coupe loose ou cropped.</p>'''),
            ('''<h3>Wie finde ich die richtige Grösse?</h3><p>Du wählst die Grösse im Auswahlfeld des Artikels; die Mass-Tabelle steht auf der Produktseite. Asiatische Konfektion fällt oft kleiner aus – im Zweifel eine Nummer grösser.</p>''',
             '''<h3>Comment trouver la bonne taille ?</h3><p>Vous choisissez la taille dans le champ de sélection de l'article ; le tableau des mesures figure sur la fiche produit. Les tailles asiatiques sont souvent plus petites – en cas de doute, prenez une taille au-dessus.</p>'''),
            ('''<h3>Was kostet eine Bootcut-Jeans?</h3><p>Ab CHF 17.90 bis CHF 48.90, der mittlere Einstiegspreis liegt bei CHF 25.90, und alle Jeans starten unter CHF 50. Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Versand in die Schweiz gratis, darunter kostet er CHF 7.</p>''',
             '''<h3>Combien coûte un jean bootcut ?</h3><p>De CHF 17.90 à CHF 48.90 ; le prix d'entrée médian est de CHF 25.90, et tous les jeans commencent à moins de CHF 50. À partir d'une commande de CHF 50 après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 7.</p>'''),
            LIEFERUNG,
            ('''<h3>Kann ich eine Jeans zurückgeben?</h3><p>Ja, unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt. Melde die Rückgabe per E-Mail an info@luxestyle.ch; die Rücksendekosten trägst du, ausser bei einem Mangel oder einer Falschlieferung.</p>''',
             '''<h3>Puis-je retourner un jean ?</h3><p>Oui, inutilisé et dans son emballage d'origine, dans un délai de 30 jours à compter de la réception. Annoncez le retour par e-mail à info@luxestyle.ch ; les frais de retour sont à votre charge, sauf en cas de défaut ou d'erreur de livraison.</p>'''),
        ],
    },
}

KOLLEKTIONEN["c:beauty-selfcare"] = {
    "title": "Beauté & self-care",
    "meta_title": "Acheter Beauty & Self-Care | LuxeStyle Suisse",
    "meta_description": "Beauty & Self-Care chez LuxeStyle : découvrez soins, accessoires et organiseurs de cosmétiques pour votre routine. Vérifiez les variantes et l'utilisation directement sur l'article.",
    "ersetze": [
        ('''Beauty &amp; Self-Care entdecken: Beauty-Produkte, Zubehör und Aufbewahrung für deine persönliche Routine. Produktbilder, Varianten und aktuelle Angaben findest du direkt auf der jeweiligen Produktseite.''',
         '''Découvrez Beauty &amp; Self-Care : produits de beauté, accessoires et rangements pour votre routine personnelle. Vous trouverez les images, variantes et indications actuelles directement sur la fiche de chaque produit.'''),
        ('''Für mehr Überblick auf dem Schminktisch: <a href="/products/bambus-kosmetik-organizer-premium">Kosmetik-Organizer für den Schminktisch ansehen</a>.''',
         '''Pour plus d'ordre sur la coiffeuse : <a href="/fr/products/bambus-kosmetik-organizer-premium">voir l'organiseur de cosmétiques pour la coiffeuse</a>.'''),
        ('''Gratis-Versand in der Schweiz ab CHF 50. Informationen zu Fristen, Voraussetzungen und Ausnahmen findest du in unseren <a href="/policies/refund-policy">Rückgabebedingungen</a>.''',
         '''Livraison gratuite en Suisse dès CHF 50. Vous trouverez les informations sur les délais, conditions et exceptions dans nos <a href="/fr/policies/refund-policy">conditions de retour</a>.'''),
        ('''<strong>Passend dazu:</strong> <a href="/products/cellulite-massage-roller">Roller Cellulite</a> · <a href="/collections/beauty-duefte">Parfum &amp; Düfte</a>''',
         '''<strong>À associer :</strong> <a href="/fr/products/cellulite-massage-roller">Rouleau de massage cellulite</a> · <a href="/fr/collections/beauty-duefte">Parfums &amp; fragrances</a>'''),
    ],
}

# Produkte (Handle ohne «c:»), Felder wie fr_uebersetzen.FELDER
PRODUKTE = {
    "papierwickler-fur-bastelarbeiten-aeddd8": {
        "title": "Enrouleur de papier pour loisirs créatifs",
        "product_type": "Outils & bricolage",
        "meta_title": "Enrouleur de papier pour loisirs créatifs | LuxeStyle CH",
        "meta_description": "Pour les travaux de papier délicats, cet enrouleur est un outil pratique. Matière : plastique.",
        "ersetze": [
            ('''Für filigrane Bastelarbeiten mit Papier ist dieser Wickler ein praktisches Werkzeug. Er hilft dir, Papierstreifen präzise zu formen und zu fixieren. Mit einer Länge von 15,5 cm und einer Breite von 9,2 cm liegt er gut in der Hand. Das Gerät besteht aus strapazierfähigem ABS-Material. Es verfügt über Schlitzstahlnadeln, die ein Verrutschen beim Wickeln verhindern.''',
             '''Pour les travaux de bricolage délicats avec du papier, cet enrouleur est un outil pratique. Il vous aide à former et à fixer précisément des bandes de papier. Avec une longueur de 15,5 cm et une largeur de 9,2 cm, il tient bien en main. L'appareil est en ABS résistant. Il est doté d'aiguilles en acier fendues qui empêchent le papier de glisser pendant l'enroulement.'''),
            ("<h3>Das zeichnet es aus</h3>", "<h3>Ses atouts</h3>"),
            ("<li>Innovatives Schubladendesign für Nadeln</li>", "<li>Design innovant à tiroir pour les aiguilles</li>"),
            ("<li>Untere Rille für Papierkreise</li>", "<li>Rainure inférieure pour cercles de papier</li>"),
            ("<li>Umweltfreundliches und ungiftiges Material</li>", "<li>Matériau respectueux de l'environnement et non toxique</li>"),
            ("<h4>Produktdetails</h4>", "<h4>Détails du produit</h4>"),
            ("<strong>Material:</strong> Kunststoff", "<strong>Matière :</strong> plastique"),
            ("<strong>Gewicht:</strong> ca. 70 g", "<strong>Poids :</strong> env. 70 g"),
            ("<strong>🛡️ Sorglos shoppen:</strong> ✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage · 🔄 30 Tage Rückgabe · 🇨🇭 Schweizer Shop · 💳 TWINT, Karte &amp; Klarna.",
             "<strong>🛡️ Achetez l'esprit tranquille :</strong> ✅ Informations vérifiées · 🚚 Livraison 10–20 jours ouvrés · 🔄 30 jours de retour · 🇨🇭 Boutique suisse · 💳 TWINT, carte &amp; Klarna."),
        ],
    },
}


def bauen(qu, spez):
    body = qu["body_html"]
    for de, fr in spez["ersetze"]:
        if body.count(de) != 1:
            raise SystemExit(f"Textstück nicht genau einmal im deutschen Body ({body.count(de)}×): {de[:70]!r}")
        body = body.replace(de, fr)
    out = {k: spez[k] for k in ("title", "product_type", "meta_title", "meta_description") if k in spez}
    out["body_html"] = body
    return out


def sichtbar(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def main():
    live = "--live" in sys.argv
    nur = [a for a in sys.argv[1:] if not a.startswith("--")]
    for h, spez in list(KOLLEKTIONEN.items()) + list(PRODUKTE.items()):
        if nur and h not in nur:
            continue
        p = f.lesen(h)
        if not p or p["status"] != "ACTIVE":
            print("nicht aktiv:", h)
            continue
        qu = f.quelle(p)
        erwartet = {"title", "meta_title", "meta_description", "body_html"} | ({"product_type"} if h in PRODUKTE else set())
        if set(qu) != erwartet:
            print("⚠️ Felder der Quelle weichen ab:", h, sorted(qu))
            continue
        fr = bauen(qu, spez)
        befund = {k: f.pruefe(k, qu[k], v) for k, v in fr.items() if f.pruefe(k, qu[k], v)}
        if befund:
            print("⚠️", h, befund)
            continue
        if "--text" in sys.argv:
            print("=====", h, "\n", sichtbar(fr["body_html"]))
        n = f.registrieren(p, fr, live)
        print(("geschrieben+zurückgelesen " if live else "geprüft (trocken) ") + h, len(fr), "Felder", n if live else "")


if __name__ == "__main__":
    main()
