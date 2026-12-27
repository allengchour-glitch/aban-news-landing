# Stellen in Ratgebern/Seiten/Kategorien von Hand ersetzen: python3 texthand.py -> texthand.json [{art,id,h,alt,neu}] (Listenblock kommt aus blockplan.json dazu)
import json,re,html,sys
Q=json.load(open('arttexte.json'));B={(q['art'],q['handle']):q for q in Q}
E={}
def r(art,h,alt,neu):
    k=next((x for x in B if x[0]==art and x[1].startswith(h)),None)
    if not k:raise SystemExit('fehlt '+h)
    t=E.get(k,B[k]['text']);p=re.compile(r'\s+'.join(re.escape(w) for w in alt.split()))
    if len(p.findall(t))!=1:raise SystemExit(f'{h}: {len(p.findall(t))} Treffer für {alt[:70]}')
    E[k]=p.sub(lambda m:neu,t)
a='article';g='page';c='collection'
r(a,'anti-aging-serum-hyaluron-vitamin-c','Genau diesen Ansatz verfolgt unser <a href="/products/24k-anti-aging-serum-710722">24k Anti-Aging-Serum mit Hyaluronsäure und Vitamin C</a> für CHF 19.90. Es lässt sich unkompliziert in nahezu jede Pflegeroutine integrieren und bildet eine solide Basis, auf der weitere Pflegeschritte aufbauen.','Genau diesen Ansatz verfolgen viele <a href="/collections/serum-essenzen-gesicht">Seren und Essenzen fürs Gesicht</a>. Sie passen in fast jede Pflegeroutine und bilden eine gute Basis für die weiteren Schritte.')
r(a,'anti-aging-serum-hyaluron-vitamin-c','Das <a href="/products/24k-anti-aging-serum-710722">24k Anti-Aging-Serum</a> für CHF 19.90 ist ein guter Einstieg und lässt sich Schritt für Schritt mit weiterer Pflege ergänzen.','Ein <a href="/collections/serum-essenzen-gesicht">Gesichtsserum</a> ist ein guter Einstieg und lässt sich Schritt für Schritt mit weiterer Pflege ergänzen.')
r(a,'wohn-ideen-herbst-2026','Der <a href="/products/kurbis-gusseisentopf-mit-emaille-24cm-e59b09">Kürbis-Gusseisentopf mit Emaille, 24cm</a> (CHF 151.90) fasst 3–4 Liter, passt auf alle Herdarten inklusive Induktion und darf nach dem Kochen direkt auf den Tisch.','Ein <a href="/collections/toepfe-kochgeschirr-schmoertoepfe">Schmortopf</a> hält die Suppe lange warm und darf nach dem Kochen direkt auf den Tisch.')
r(a,'geschenke-unter-30-franken-2026','<p>Am Ring lässt sich das kleine Ladegerät am Schlüsselbund befestigen. Die Bilder zeigen eine Apple Watch. Prüfe vor dem Kauf, ob das genaue Uhrenmodell passt.</p> <p><a href="/products/mobil-portable-ladestation-639900?variant=56104938733953">Ladegerät und Modelle prüfen</a> · CHF 18.90</p>','<p>Ein neues Armband macht aus der alten Uhr wieder eine schöne. Prüfe vor dem Kauf, welche Uhr und welche Breite sie trägt.</p>\n<p><a href="/collections/armbaender-apple-watch">Armbänder für Apple Watch ansehen</a></p>')
r(a,'halloween-kostuem-damen-12-ideen','<p>Für die gruseligen Ideen passt dazu <a href="/products/kunstblut-250-ml-fgack14466">Kunstblut 250 ml</a> (CHF 24.90, Stand 2026-12-17, ab Schweizer Lager).</p>','')
r(a,'beamer-test-ratgeber-heimkino','Für Android-Nutzer, die Inhalte ihres Telefons an die Wand projizieren möchten, ist der <a href="/products/wlan-android-beamer-fur-zuhause-306304">WLAN Android Beamer für Zuhause</a> (CHF 120.90) mit einer Projektionsgrösse von bis zu 120 Zoll eine leistungsstarke Lösung.','Weitere Modelle, auch für Android, findest du unter <a href="/collections/beamer-heimprojektoren">Beamer und Heimprojektoren</a>.')
r(a,'fahrzeuge-fuer-kinder-ratgeber','<a href="/products/tesla-spielzeugauto-modellbausatz-635328">Elektro-Limousine Spielzeugauto-Modellbausatz</a>','<a href="/products/baustein-luxuslimousine-auf-raedern-334528">Baustein-Set «Luxus-Limousine»</a>')
r(a,'fahrzeuge-fuer-kinder-ratgeber','(ab CHF 22.90) eine ausgezeichnete Wahl','(CHF 24.90) eine gute Wahl')
r(a,'fahrzeuge-fuer-kinder-ratgeber','Für interaktiven Spielspass sorgt das <a href="/products/metall-modellauto-mit-sound-ruckzug-802944">Metall-Modellauto mit Sound &amp; Rückzug</a> (ab CHF 23.90). Dieses detailgetreue Modell im Massstab 1:28 bietet eine Rückzugsfunktion und realistische Soundeffekte.','Für kleine Autofans gibt es <a href="/collections/spielzeugautos-eisenbahn">Spielzeugautos und Eisenbahnen</a>, einige mit Rückzug, Licht oder Ton.')
r(a,'parfum-kaufen-herren-guide','Für den Mann, der holzige und markante Noten schätzt, empfehlen wir das <a href="/products/amber-wood-eau-de-cologne-fur-herren-361026">Amber Wood Eau de Cologne für Herren</a> (CHF 36.90). Es verbindet Amber- und Holzaromen mit einer frischen Kopfnote aus Limette und Zitrusfrüchten und kommt in einem 100-ml-Glasflakon mit Farbverlauf – passend fürs Büro wie für den Abend.','Mag er holzige und markante Noten, achte bei <a href="/collections/parfum-duefte">Parfum und Düften</a> auf Angaben wie Amber, Zeder oder Sandelholz. Eine frische Kopfnote mit Zitrus macht den Duft leichter und damit auch fürs Büro tauglich.')
r(a,'luftreiniger-test-worauf','<li> <a href="/products/ozon-generator-zur-sterilisation-geruchsentfer-618700">Ozon-Generator zur Sterilisation &amp; Geruchsentfernung</a> (CHF 56.90): Kompakter Generator in Schwarz zur Neutralisierung von Gerüchen und Desinfektion.</li>','')
r(a,'klemmbausteine-weihnachten-ratgeber','<li> <a href="/products/bausatz-raumschiff-aus-bausteinen-800-teile-631200">Bausatz Raumschiff aus Bausteinen – 800 Teile</a> (CHF 43.90): Ein grosses Projekt für Kinder von 7 bis 14 Jahren, das viel Kreativität und Geduld erfordert.</li>','')
r(a,'geschenke-fuer-kinder-ratgeber','Für ältere Kinder von 7 bis 14 Jahren bietet sich der <a href="/products/bauklotze-fur-kinder-7-14-jahre-cbc5a1">Bauklötze für Kinder 7-14 Jahre</a> (CHF 43.90) an. Diese Bausteine aus ABS-Plastik messen 43 × 32,5 × 6,9 cm und lassen der Fantasie freien Raum.','Für ältere Kinder ab etwa 7 Jahren eignen sich grössere <a href="/collections/bausteine-fahrzeug-bausaetze">Bausätze mit Fahrzeugen</a>. Sie fordern Geduld und bleiben danach im Regal stehen.')
r(a,'pc-komponenten-test-ratgeber','<p><a href="/products/tastatur-handballenauflage-aus-memory-schaumst-14d879">Tastatur-Handballenauflage aus Memory-Schaumstoff</a> (ab CHF 26.90): Stützt deine Hände vor der Tastatur am Schreibtisch. Das Polster besteht aus langsam rückfederndem Memory-Schaumstoff und passt sich dem Druck an. Die Oberfläche ist mit Stoff bezogen, und die Unterseite ist für die feste Platzierung ausgelegt.</p>','<p>Mehr Auswahl findest du unter <a href="/collections/tastaturen">Tastaturen und Zubehör</a>.</p>')
r(g,'rfid-schutz-erklaert','<h2>✦ Unsere Empfehlung: LuxeStyle Slim Wallets</h2><p>Unsere <strong>Premium Slim Wallets</strong> bieten zertifizierten RFID-Schutz – aus echtem Vollnarbenleder, in 7 Farben.</p><p><a href="/products/premium-leder-geldborse-slim">👉 Premium Slim Wallet entdecken</a></p>','<h2>Kartenetuis mit RFID-Schutz</h2><p>Schmale Etuis und Portemonnaies findest du unter <a href="/collections/kartenhalter-kartenetuis">Kartenhalter und Kartenetuis</a>. Ob ein Modell RFID-Schutz hat, steht in der Beschreibung des Artikels.</p>')
r(g,'echtleder-wallet-pflege','Unsere <a href="/products/premium-leder-geldborse-slim">Premium Slim Wallets</a> aus Vollnarbenleder sind perfekt zum Pflegen – und entwickeln eine wunderschöne Patina.','Auswahl findest du unter <a href="/collections/herren-geldboersen-leder">Portemonnaies aus Leder</a>. Mit etwas Pflege bekommen sie über die Jahre eine schöne Patina.')
r(g,'seide-vs-baumwolle-kissenbezug','<p>Unser <a href="/products/seidenkissenbezug-aus-100-maulbeerseide-128704">Seiden-Kissenbezug</a> erfüllt alle Premium-Kriterien:</p><ul> <li>100% Maulbeerseide 6A</li> <li>22 Momme</li> <li>Verdeckter Reissverschluss</li> <li>2 Farben: Schwarz &amp; Rosé</li> </ul>','<p>Im Shop findest du zum Beispiel den <a href="/products/seidenkissenbezug-22-momme-beidseitig-639600">Seidenkissenbezug mit 22 Momme</a> und einen <a href="/products/seidenkissenbezug-25-momme-48x74cm-619400">dichteren Bezug mit 25 Momme</a>. Vergleiche vor dem Kauf die Masse mit deinem Kissen.</p>')
r(g,'minimalismus-wallet','Unser <a href="/products/premium-leder-geldborse-slim">Premium Slim Wallet</a> bietet 6 Karten-Slots – genau richtig für ein minimalistisches Leben. Mit RFID-Schutz und in 7 Farben.','Ein schmales <a href="/collections/kartenhalter-kartenetuis">Kartenetui</a> mit Platz für rund sechs Karten reicht für ein minimalistisches Leben völlig aus.')
r(g,'schweizer-geschenketrends-2026','<a href="/products/premium-leder-geldborse-slim">💑 Sie &amp; Ihn-Wallet-Set</a>','<a href="/collections/partner-paare">💑 Geschenke für Paare</a>')
r(g,'hochzeitsgeschenke-guide-2026','<a href="/products/premium-leder-geldborse-slim">💑 Sie &amp; Ihn-Wallet-Set</a>','<a href="/collections/partner-paare">💑 Geschenke für Paare</a>')
r(g,'schweizer-lifestyle-sommer-2026','<a href="/products/matte-sport-yoga-set-mit-shorts-und-bh-747905">🏃 Sport-Set mit Shorts und BH</a>','<a href="/collections/damen-sportbekleidung">🏃 Sportbekleidung für Damen</a>')
r(g,'schoenste-reiseziele-schweiz-2026','<a href="/products/outdoor-solar-powerbank-10000mah-mit-led-kompass-602800">🔋 Solar Powerbank</a>','<a href="/products/outdoor-solar-powerbank-fur-mobiltelefone-331776">🔋 Solar-Powerbank</a>')
r(g,'wanderziele-schweiz-2026','<a href="/products/20-000mah-solar-powerbank-mit-wireless-chargin-638600">Solar-Powerbank</a>','<a href="/products/outdoor-solar-powerbank-fur-mobiltelefone-331776">Solar-Powerbank</a>')
r(g,'beauty-routine-10-minuten','<a href="/products/seidenkissenbezug-aus-100-maulbeerseide-128704">🛏️ Seiden-Kissenbezug</a>','<a href="/products/seidenkissenbezug-22-momme-beidseitig-639600">🛏️ Seidenkissenbezug</a>')
r(g,'vollnarbenleder-material-guide','<a href="/products/premium-leder-geldborse-slim">👛 Premium Slim Wallet</a>','<a href="/collections/herren-geldboersen-leder">👛 Portemonnaies aus Leder</a>')
r(g,'rfid-hacking-2026','<a href="/products/premium-leder-geldborse-slim">Unser Premium Slim Wallet</a>','<a href="/collections/kartenhalter-kartenetuis">Kartenetuis ansehen</a>')
r(g,'premium-wallet-vs-bargeld','👉 <a href="/products/premium-leder-geldborse-slim">Unser Premium Slim Wallet</a> erfüllt alle 4 Kriterien.','👉 Auswahl findest du unter <a href="/collections/portemonnaies-geldboersen">Portemonnaies und Geldbörsen</a>.')
r(c,'sg-accessoires','/products/hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten','/products/iphone-huelle-selbst-gestalten')
for h in ('fitness-training','wellness-gesundheit','bandagen-gelenkstuetzen'):r(c,h,'<p class="ls-verwandt"><strong>Passend dazu:</strong> <a href="/products/fussgelenkstutze-616900">Fussgelenkstütze</a></p>','')
# Verweis vom Paar-Ratgeber auf den Valentinstag und zurueck
r(a,'partner-geschenke-couple-sets','<p>👉 Alle Ideen im Bereich <a href="https://luxestyle.ch/collections/partner-paare">Partner &amp; Paare</a>.','<p>👉 Alle Ideen im Bereich <a href="https://luxestyle.ch/collections/partner-paare">Partner &amp; Paare</a> und unter <a href="/collections/valentinstag">Valentinstag-Geschenke</a>.')

def ra(art,h,alt,neu,n=None):
    # alle Vorkommen (auch im JSON-LD der Fragen) ersetzen
    k=next((x for x in B if x[0]==art and x[1].startswith(h)),None)
    if not k:raise SystemExit('fehlt '+h)
    t=E.get(k,B[k]['text']);p=re.compile(r'\s+'.join(re.escape(w) for w in alt.split()));z=len(p.findall(t))
    if z<1 or (n and z!=n):raise SystemExit(f'{h}: {z} Treffer für {alt[:70]}')
    E[k]=p.sub(lambda m:neu,t)
KE='<a href="/collections/kartenhalter-kartenetuis">'
r(a,'reise-gadgets-2026-7','<h2>2. Slim Wallet RFID — CHF 49.90</h2><p>Auf Reisen sind RFID-Diebstähle häufig. Eine RFID-geschützte Wallet schützt deine Karten. Dünner als eine Kreditkarte. Echtleder. <a href="/collections/portemonnaie">Hier ansehen</a>.</p>','<h2>2. Schmales Kartenetui</h2><p>Unterwegs reichen zwei Karten, der Ausweis und etwas Bargeld. Ein schmales Etui passt in die vordere Hosentasche, dort kommen Taschendiebe schlechter heran. '+KE+'Hier ansehen</a>.</p>')
r(a,'reise-gadgets-2026-7','separat im Slim Wallet','getrennt vom Portemonnaie aufbewahren')
r(a,'reise-gadgets-2026-7','Eine gute Thermosflasche, eine RFID-Wallet und ein Packwürfel-Set — das sind rund 100 Franken, aber sie machen jede Reise besser.','Eine gute Thermosflasche, ein schmales Kartenetui und ein Packwürfel-Set brauchst du auf jeder Reise wieder.')
ra(a,'reise-gadgets-2026-7','Eine RFID-geschützte Wallet schützt deine Karten vor häufigen RFID-Diebstählen. Sie ist aus Echtleder und dünner als eine normale Kreditkarte.','Trag die Karten nah am Körper, zum Beispiel in einem schmalen Etui in der vorderen Hosentasche, und bewahre eine Ersatzkarte getrennt auf. Sperre eine verlorene Karte sofort bei der Bank.',2)
r(a,'manner-geschenke-unter-50','<h2>1. Slim Wallet RFID — CHF 49.90</h2><p>Das Geschenk das jeden Tag verwendet wird. <strong>Dünner als eine Kreditkarte</strong>, RFID-Schutz, Vollnarbenleder. In edler Geschenkbox. Mein Tipp: das beliebteste Geschenk für Männer in unserem Shop. <a href="/collections/portemonnaie">Hier ansehen</a>.</p>','<h2>1. Schmales Kartenetui</h2><p>Ein Geschenk, das er jeden Tag in der Hand hat. Ein schmales Etui für Karten und ein paar Noten trägt in der Hosentasche kaum auf. '+KE+'Kartenetuis ansehen</a>.</p>')
r(a,'manner-geschenke-unter-50','<li> <strong>Klassik-Set:</strong> Slim Wallet + Herrenuhr = CHF 68.80</li>','')
ra(a,'manner-geschenke-unter-50','ein Slim Wallet mit RFID-Schutz, eine klassische Herrenuhr','ein schmales Kartenetui, eine klassische Herrenuhr',2)
r(a,'vatertag-2026-die-perfekten','<h2>2. 👛 Für den Minimalisten: Slim Wallet mit RFID-Schutz</h2>','<h2>2. 👛 Für den Minimalisten: ein schmales Kartenetui</h2>')
r(a,'vatertag-2026-die-perfekten','Unser <a href="/collections/portemonnaie">Slim Wallet aus Echtleder</a> ist nur 8mm dünn — und schützt seine Karten vor RFID-Diebstahl.','Ein '+KE+'schmales Kartenetui</a> fasst die wichtigsten Karten und trägt kaum auf.')
r(a,'vatertag-2026-die-perfekten','Unser <a href="/collections/geschenke-fuer-ihn">Gentleman-Bundle</a> kombiniert Herrenuhr + Slim Wallet — beides Top-Geschenke, in einer Bestellung.','Kombiniere eine Herrenuhr mit einem schmalen Kartenetui. Beides findest du unter <a href="/collections/geschenke-fuer-ihn">Geschenke für ihn</a>.')
r(a,'vatertag-2026-die-perfekten','<li>👛 Slim Wallet RFID</li>','<li>👛 Schmales Kartenetui</li>')
r(a,'sommer-2026-must-haves','<h2>4. 👛 Slim Wallet für Festivals</h2>','<h2>4. 👛 Schmales Kartenetui für Festivals</h2>')
r(a,'sommer-2026-must-haves','Unser Slim Wallet ist nur 8mm dünn, hat RFID-Schutz und passt in jede Tasche.','Ein schmales Etui für Karte, Ausweis und ein paar Noten passt in jede Tasche.')
r(a,'geschenk-guide-2026','<a href="/collections/portemonnaie">Slim Wallet RFID</a> (CHF 49.90). Praktisch + edel.',''+KE+'ein schmales Kartenetui</a>. Praktisch und schlicht.')
r(a,'geschenk-guide-2026','Jade Roller Set · Slim Wallet (mit Code) · Sonnenbrille (mit Code)','Jade Roller Set · Kartenetui · Sonnenbrille')
r(a,'geschenk-guide-2026','Sonnenbrille · Slim Wallet · Projektor · Beauty-Bundle','Sonnenbrille · Kartenetui · Sternenlicht-Projektor')
ra(a,'geschenk-guide-2026','Für Kollegen wird ein Slim Wallet RFID empfohlen. Dieses ist praktisch und sieht edel aus.','Für Kollegen passt ein schmales Kartenetui. Es ist praktisch und nicht zu persönlich.',2)
r(a,'echtleder-vs-kunstleder','Unser <a href="/collections/portemonnaie">Slim Wallet</a> hat alle drei — plus 8 Kartenfächer, Münzfach und 7 Farben. CHF 49.90 statt 200+.','Schau bei jedem Modell in die Beschreibung: Dort stehen Material und Fächer. Zur Auswahl: <a href="/collections/herren-geldboersen-leder">Portemonnaies aus Leder</a>.')
r(a,'herrenuhr-kaufen-ratgeber','einer schlichten <a href="/collections/portemonnaie">Slim Wallet aus Echtleder mit RFID-Schutz</a> (CHF 49.90) in der Tasche','einem schlichten '+KE+'Kartenetui</a> in der Tasche')
r(a,'herrenuhr-kaufen-ratgeber','was RFID-Schutz wirklich bringt, passend zur Slim Wallet.','was RFID-Schutz wirklich bringt.')
r(a,'rfid-schutz-geldboerse','Eine Slim Wallet verschwindet flach','Ein schmales Etui verschwindet flach')
r(a,'rfid-schutz-geldboerse','<h2>Slim Wallet oder grosses Portemonnaie?</h2>','<h2>Schmales Etui oder grosses Portemonnaie?</h2>')
r(a,'rfid-schutz-geldboerse','Das <a href="/collections/portemonnaie">Slim Wallet aus Echtleder mit RFID-Schutz</a> für CHF 49.90 blockiert das kontaktlose Auslesen, kombiniert Abschirmung mit hochwertigem Vollnarbenleder und passt in jede Tasche.','Die Auswahl findest du unter '+KE+'Kartenhalter und Kartenetuis</a>. Ob ein Modell RFID-Schutz hat, steht in seiner Beschreibung.')
r(a,'vatertag-geschenke-schweiz','Ein klassisches Beispiel ist das <a href="/collections/portemonnaie">Slim Wallet aus Echtleder mit RFID-Schutz</a> für CHF 49.90.','Ein klassisches Beispiel ist ein '+KE+'schmales Kartenetui</a>.')
r(a,'vatertag-geschenke-schweiz','Der RFID-Schutz schirmt Karten zusätzlich vor unbefugtem Auslesen ab.','')
r(a,'vatertag-geschenke-schweiz','eine klassische Herrenuhr, ein Slim Wallet oder ein kürzbarer Gürtel','eine klassische Herrenuhr, ein schmales Kartenetui oder ein kürzbarer Gürtel')
r(a,'vatertag-geschenke-schweiz','<a href="/collections/portemonnaie">Slim Wallet</a> oder einem fertig kuratierten Set',''+KE+'Kartenetui</a> oder einem fertigen Geschenk-Set')
r(g,'rfid-schutz-erklaert','Ein gutes Slim-Wallet ist <strong>nicht dicker als 8 mm</strong> und passt in jede Hosentasche.','Ein schmales Etui trägt kaum auf und passt in jede Hosentasche.')
r(g,'vatertag-geschenkideen-2026','<h3>2. Premium Slim Wallet Echtleder</h3>','<h3>2. Schmales Kartenetui</h3>')
r(g,'vatertag-geschenkideen-2026','Ein Klassiker, der bleibt. Aus Echtleder, mit RFID-Schutz, in 7 Farben verfügbar.','Fasst die wichtigsten Karten und trägt in der Hosentasche kaum auf. '+KE+'Kartenetuis ansehen</a>.')
r(g,'reise-essentials','In Touristen-Hotspots sind RFID-Diebstähle besonders häufig. Ein Slim-Wallet schützt deine Karten – und passt in jede Tasche.','An Orten mit vielen Touristen sind Taschendiebe unterwegs. Ein schmales Etui in der vorderen Hosentasche ist schwerer zu greifen als ein dickes Portemonnaie hinten.')
r(g,'reise-essentials','Kreditkarten im Slim-Wallet','Kreditkarten im schmalen Etui')
r(g,'minimalismus-wallet','Probiere für 7 Tage ein Slim-Wallet mit','Probiere für 7 Tage ein schmales Etui mit')
r(g,'maenner-style-2026','<h2>1. 👛 Slim Wallet aus Echtleder</h2>','<h2>1. 👛 Schmales Kartenetui</h2>')
r(g,'maenner-style-2026','Verabschiede dich vom dicken Klotz. Slim = modern, edel, professionell.','Verabschiede dich vom dicken Klotz in der Hosentasche. Ein schmales Etui reicht für Karten und ein paar Noten.')
r(g,'groessenberatung','<strong>Slim Wallet</strong>','<strong>Schmales Portemonnaie</strong>')
r(g,'last-minute-geschenkideen','<h2>5. 👛 Premium Slim Wallet</h2>','<h2>5. 👛 Portemonnaie</h2>')
r(g,'erstes-date-guide','<li>Premium Slim Wallet (zeigt Statussymbol-Bewusstsein)</li>','<li>Ein schmales Portemonnaie statt ausgebeulter Taschen</li>')
r(g,'premium-wallet-vs-bargeld','<li>✅ <strong>LuxeStyle Premium Slim Wallet</strong>: CHF 49.90 (Echtleder, 10+ Jahre)</li>','')
k=next(x for x in B if x[1].startswith('rfid-schutz-geldboerse'));t=E[k]
t2,z=re.subn(r'eignet sich die <a href="/collections/portemonnaie">Premium Slim Wallet[\s\S]*?eine vielseitige Lösung für Sie und Ihn\.','eignet sich ein '+KE+'schmales Kartenetui</a>. Es hält die wichtigsten Karten griffbereit und bleibt flach. Achte in der Beschreibung darauf, ob ein RFID-Schutz angegeben ist.',t);assert z==1,z;E[k]=t2
k=next(x for x in B if x[1].startswith('vatertag-2026-die-perfekten'));t=E[k]
i=t.find('Nur 8mm dünn');j=t.rfind('<ul',0,i);e=t.find('</ul>',i)+5;assert 0<j<i<e and e-j<500,(j,i,e);E[k]=t[:j]+t[e:]
r(a,'vatertag-2026-die-perfekten','<p><strong>💰 Nur CHF 49.90</strong></p>','')
# Wellness-Ratgeber: falsche Set-Preise
ra(a,'10-wellness-geschenke-unter','Du kannst zum Beispiel den Rosenquarz- und Jade-Roller oder den kompakten Aromadiffusor mit Nachtlicht wählen. Auch die Duftkerze im Aluminiumgehäuse und das 6er Set Ätherische Öle liegen in diesem Preisbereich.','Zum Beispiel den Rosenquarz- und Jade-Roller. Weitere Ideen findest du bei den Wichtelgeschenken und kleinen Mitbringseln unter CHF 20.')
r(a,'10-wellness-geschenke-unter','<h3>🥈 2. Kompakter Aromadiffusor mit Nachtlicht — CHF 18.90</h3>','<h3>🥈 2. Kompakter Aromadiffusor mit Nachtlicht</h3>')
r(a,'9-geschenkideen-fur-frauen','Der TikTok-Trend 2026. Echter Rosenquarz und Jade, in edler Geschenkbox.','Roller und Gua-Sha-Stein für die Gesichtsmassage am Morgen. Im Kühlschrank gelagert, sind sie angenehm kühl.')
ra(a,'9-geschenkideen-fur-frauen','ein Jade Roller & Gua Sha Set aus echtem Rosenquarz und Jade in einer edlen Geschenkbox','ein Set aus Jade Roller und Gua-Sha-Stein')
ra(a,'9-geschenkideen-fur-frauen','ein Jade Roller &amp; Gua Sha Set aus echtem Rosenquarz und Jade in einer edlen Geschenkbox','ein Set aus Jade Roller und Gua-Sha-Stein')
ra(a,'9-geschenkideen-fur-frauen','Eine Duftkerze im Aluminiumgehäuse ist','Eine Duftkerze ist')
k=next(x for x in B if x[1].startswith('10-wellness-geschenke-unter'));t=E[k];t2,z=re.subn(r'<h2>💎 Bundle-Empfehlungen</h2>[\s\S]*?(?=<p><em>LuxeStyle CH)','',t);assert z==1;E[k]=t2
# Listenbloecke
n=0;f=lambda x:f'{x:.2f}'
for o in json.load(open('blockplan.json')):
    if len(o['L'])<2:print('zu wenig',o['i'],o['t'][:50]);continue
    k=('article',o['h']);t=E.get(k,B[k]['text'])
    li=''.join(f'<li>\n<a href="/products/{p["h"]}">{html.escape(p["t"],quote=False)}</a> – {"ab " if p["b"]>p["a"] else ""}CHF {f(p["a"])}</li>\n' for p in o['L'])
    neu=f'<!-- lx-produkte -->\n<h2>Passend dazu im Shop</h2><ul>\n{li}</ul><p>Mehr Auswahl: <a href="/collections/{o["link"]}">{html.escape(o["linkt"],quote=False)}</a></p>\n<!-- /lx-produkte -->'
    t2,z=re.subn(r'<!-- lx-produkte -->[\s\S]*?<!-- /lx-produkte -->',lambda m:neu,t);assert z==1,(o['h'],z);E[k]=t2;n+=1
O=[dict(art=k[0],h=k[1],id=B[k]['id'],alt=B[k]['text'],neu=t) for k,t in E.items() if t!=B[k]['text']]
for o in O:assert 'ß' not in o['neu'] or 'ß' in o['alt'],o['h']
json.dump(O,open('texthand.json','w'),ensure_ascii=False);print('Listen',n,'Texte',len(O))
