import assert from 'node:assert/strict';
import { rechtSperre, REGELN } from './recht_sperre.mjs';
let n = 0;
const ja = (k, ...L) => { for (const t of L) { n++; assert.ok(rechtSperre({ title: t }).some(x => x.kennung === k), `muss sperren (${k}): ${t}`); } };
const nein = (...L) => { for (const t of L) { n++; assert.deepEqual(rechtSperre({ title: t }), [], `darf nicht sperren: ${t}`); } };
// Titel, die am 27.12.2026 wirklich im Shop standen
ja('radarwarner', 'Radarwarner mit LED-Anzeige', 'Blitzer-Warner fürs Auto');
ja('stoersender', 'Mini Störsender', 'GPS-Blocker fürs Auto', 'Signal Jammer');
ja('laserpointer', 'Laserpointer mit USB-Ladefunktion und Lichteffekten', 'Laser-Spielzeug', 'Laser Pen grün');
ja('repeater', 'Handy-Signalverstärker für Zuhause', 'GSM Repeater 900 MHz', '4G Booster');
ja('funkgeraet', 'UV-16PLUSpro Outdoor Funkgerät 10W', 'Walkie-Talkie mit Frequenz-Scanning', 'Outdoor Handfunkgerät 50 Mini Pilot Version', 'Mini-Walkie-Talkie-Set für Kinder (2 Stück)');
ja('ipl', 'IPL-Haarentfernungsgerät für Damen', 'Laser-Epiliergerät für Ganzkörper', 'Haarentfernungsgerät mit Lichtimpuls-Technologie', 'Multifunktionaler Laser zur Haarentfernung', 'IPL Akne Entferner mit blauem Licht');
ja('ipl', 'Haarentfernungsgerät mit Eispunkt-Kühlung');
n++; assert.equal(rechtSperre({ title: 'Augenmassagegerät gegen dunkle Ringe', description: '<p>Dieses Gerät kombiniert IPL, RF und EMS.</p>' })[0]?.kennung, 'ipl');
n++; assert.deepEqual(rechtSperre({ title: 'Kühlende Gelmaske', description: '<p>Angenehm nach IPL oder einem Sonnentag.</p>' }), []);
ja('gasgeraet', 'Camping-Gaskocher faltbar', 'Gasbrenner für Outdoor', 'Tragbarer Gasheizer', 'Campingkocher für Gaskartuschen', 'Outdoor-Kocher gasbetrieben', 'Heizstrahler, gasbetrieben');
ja('feuerzeug', 'Kupferfeuerzeug mit Stahl-Innenleben', 'Lion Lighter mit Aufblasbarem Aschenbecher', 'Handlicher Outdoor-Stabfeuerzeug mit Holzgriff', 'Feuerzeug zum Nachfüllen mit Butan', 'Sturmfeuerzeug mit Jetflamme', 'Taschenfeuerzeug aus Metall', 'Feuerzeug in Form eines Autos');
nein('Elektrisches Lichtbogen-Feuerzeug mit USB', 'Elektrisches USB-Feuerzeug mit Ringhalter', 'Wiederaufladbares Sturmfeuerzeug mit Uhr', 'Elektrischer Lichtbogen-Stabanzünder USB', 'USB-Autoladegerät für Zigarettenanzünder', 'Highlighter-Palette mit vier Farben und Spiegel', 'MISS ROSE Highlighter Puder', 'Feuerstahl mit Holzgriff', 'Hülle für Feuerzeuge aus Leder', 'Lighterkette');
ja('chemikalie', 'Ätherisches Öl Lavendel 10 ml', 'Duftöl-Set 8 × 10 ml', 'Sekundenkleber 20 g', 'Epoxidharz-Set kristallklar 500 ml', 'UV-Harz 100 g', 'Lackstift fürs Auto');
nein('Gusseiserner Wok für den Gasherd', 'Tragbare Grillplatte für Gaskocher', 'Elektronischer Gasherd-Zünder', 'Glühzünder für Gasherde mit Anschlusskabel', 'Marine-Thema Nachtlicht aus Epoxidharz', 'Tablett aus Nussbaumholz und Epoxidharz, rechteckig', 'Bartpflege-Set mit ätherischen Ölen', 'Nagellackstift für Haustiere – 12er-Set', 'Biogaskocher-Modell', 'Zubehör für UV-Harz', 'Schutzfolie für Gasherd', 'Windschutz für Gaskocher', 'Topfring für Gasherd', 'Silikonform für Epoxidharz', 'Pigmente für Epoxidharz', 'Aroma-Diffuser für ätherische Öle', 'Halskette aus UV-Harz', 'Untersetzer aus Epoxidharz', 'Spirituskocher aus Edelstahl', 'Hobo-Kocher für Holz', 'Elektrischer Tischgrill 450 W', 'Duftlampe aus Keramik', 'UV-Lampe für Epoxidharz-Schmuck');
ja('kontaktlinsen', 'Mini Series Tageskontaktlinsen – Gold-Powder', 'Farbige Kontaktlinsen');
ja('fett', 'Kavitations- und Ultraschall-Körperpflegegerät', 'Ultraschall-Fett-weg-Armband aus Silikon');
ja('nadelgeraet', 'Microneedling-Gerät DG04 mit zwei Akkus', 'Elektrisches Microneedling-Gerät für die Hautpflege');
ja('motorradhelm', 'Motorradhelm mit Doppelscheibe', 'Ganzjahres E-Motorradhelm für Paare');
ja('rauchmelder', 'Rauchmelder mit Funkübertragung · 9 V', 'CO-Melder digital', 'Kohlenmonoxidmelder für den Haushalt');
ja('biozid', 'Kakerlaken-Köder-Set', 'Insektenabwehr-Halsband', 'Mückenabwehr-Armband für Kinder', 'Ameisen-Gel');
ja('ozon', 'Ozon-Generator zur Sterilisation & Geruchsentfernung', 'Ozon-Desinfektionsgerät für den Haushalt');
ja('uvc', 'UV-Desinfektionslampe E27', 'UV-Desinfektionslampe mit Ozonsterilisation', 'UV-Desinfektionsstäbchen', 'Handlicher UV-Desinfektionsstab', 'QBA-05 UVC Sterilisationsstift', 'Ultraviolett Desinfektionsstift', 'Sterilisations Mini-Stick', 'Spot UV-Sterilisator – tragbar', 'UV-Desinfektionslampe mit kabellosem Laden');
ja('heilmittel', 'Gelenkpflege Salbe', 'Creme gegen Hämorrhoiden', 'Stift gegen Warzen', 'Nagelpilz-Lösung');
ja('tattoofarbe', 'Brow Line Tattoo-Farbe 7 g');
ja('hundehalsband', 'Anti-Bell-Halsband mit Vibration', 'Halsband gegen Miauen und Bellen', 'Automatisches Vibrations-Halsband für Tiere', 'Stachelhalsband für Hunde', 'Erziehungshalsband mit Fernbedienung');
ja('hundehalsband', 'Drahtloser Zaun', 'Unsichtbarer Hundezaun', 'Hunde-Bellentstörer', 'Wasserdichter Hunde-Trainer', 'Elektronische Hundezündung');
nein('UV-Desinfektionsbox für Smartphones · 12 W', 'UV-Desinfektionstasche für Babyflaschen', 'UV-Zahnbürsten-Sterilisator', '3-in-1 Zahnbürstenhalter mit UV-Sterilisator', 'Rucksack mit UV-Sterilisation', 'UV-Lampe für Nägel 48 W', 'UV-Trocknerlampe für Epoxidharz-Schmuck', 'Babyflaschen Sterilisator – kompakt & USB-betrieben', 'UV-Taschenlampe zum Prüfen von Geldscheinen');
ja('strassenverkehr', 'LED Tagfahrlicht für Autos (2 Stück)', 'LED-Tagfahrlicht und Blinker für Autos', 'Tönungsfolie für Tagfahrlicht und Blinker', 'D Series LED D2SD4S Autoscheinwerfer', 'LED-Nebelscheinwerfer H7 Gold/Weiss/Eisblau', 'Ultraheller Motorrad-Scheinwerfer mit Fern- und Abblendlicht', 'LED Laser Offroad-Scheinwerfer', 'LED-Leuchtsticker für Auto', 'Leuchtender Auto-Fensteraufkleber', 'LED Birne H4 weiss, 2 Stück');
nein('LED-Scheinwerfer für E-Bikes', 'Scheinwerfer-Zierring für Golf, Jetta, Tiguan', 'Scheinwerfer-Reparaturmittel', 'Zierblende Scheinwerfer-Steuerung', 'Ferngesteuertes Rennauto 1:16 mit LED', 'Tragbarer 12V Auto-Kompressor mit Licht', 'Auto-Ambientebeleuchtung RGB mit App-Steuerung', 'Geländewagen-Modellauto mit Licht und Sound', 'Reflektierende Autoaufkleber · 4 Grössen', 'LED-Stirnlampe H30 mit Akku', 'Smart Watch H7 mit LED-Anzeige für Kinder-Velo');
nein('Reflektierende Anti-Schock-Weste für Hunde', 'Hundepullover aus Acryl', 'Lederhalsband mit Zugstopp für kleine Hunde', 'Hundetrainerin-Tasche', 'Drahtloser Zaunwächter');
ja('zahnbleiche', 'Zahnaufhellungs-Gelstift (4er-Pack)');
ja('drohne', 'Faltbare Mini-Drohne mit Kamera', 'GPS-Drohne S20', 'Quadrocopter für Einsteiger');
ja('schlagring', 'Schlagring aus Metall', 'Selbstverteidigungs-Set mit Schlüsselanhänger', 'Kubotan aus Aluminium', 'Teleskop-Schlagstock', 'Elektroschocker mit Taschenlampe', 'Butterfly-Messer', 'Wurfstern-Set');
ja('imitationswaffe', 'Softair-Pistole', 'Airsoft Gewehr M4', 'Pistole Replika 1:1');
ja('kupierzange', 'Kupierzange für Ferkel', 'Schwanz-Schneidezange', 'Kastrationsgestell für Ferkel und Sauen');
ja('inhalator', 'Tragbarer Inhalator', 'Medizinischer Vernebler', 'Hand-Vernebler mit Ultraschall');
ja('gasumfuellen', 'Propan-Umfülladapter', 'Butan Nachfüllventil', 'Umfüllventil für Gasflaschen');
ja('lachgas', 'Sahnekapsel-Öffner', 'Cream Charger Cracker', 'N2O Druckregler');
ja('funkangriff', 'HackRF One SDR', 'PortaPack H2', 'RFID-Kopierer', 'WiFi Deauther Uhr');
ja('bleichcreme', 'Bleaching Cream 50 g', 'Hautaufheller Serum', 'Whitening Seife');
ja('tierpraeparat', 'Krokodilleder-Armband', 'Tierische Skelettmodelle', 'Echter Schädel vom Fuchs');
ja('helm', 'Velohelm für Erwachsene', 'Kinderhelm mit Kinnschutz für Laufrad und Mountainbike', 'Skihelm mit Visier', 'Leichter Reithelm', 'Integrierte Fahrradhelme', 'Aero Bike Helm – Unisex');
ja('absturz', 'Klettergurt für Bergsport und Training', 'Seilbremse für Kletterseil · Alu', 'Industrieller Abseil- und Rettungsschutz');
ja('rettungsweste', 'Schwimmweste mit hohem Auftrieb'); ja('kindersitz', 'Faltbarer Kindersitz für Auto', 'Kindersitz für Velos, mit Armlehne und Schutzbügel');
ja('autogurt', 'Sicherheitsgurt für Schwangere im Auto', 'Verstellbarer 3-Punkt-Sicherheitsgurt für Fahrzeuge'); ja('drohnenabwurf', 'Universal-Abwurfmodul für Drohnen');
ja('bleichcreme', 'Kojic Acid Toner & Lotion Set für Hautaufhellung');
nein('Velohelm nach EN 1078, 56 bis 62 cm', 'Bluetooth Headset für Motorradhelme', 'Magnetische Sportbrille für Helm', 'Wasserdichter Motorrad-Rucksack mit Helm-Fach', 'Wikingerhelm mit Haaren', 'Helm Astronaut', 'Helm-Rucksack aus Nylon, wasserdicht', 'Plüsch-Überzug für den Skihelm, lustige Tiere', 'BRUDER Bauset JCB 4CX Baggerlader mit Spielhelm', 'Poster Wilhelm Tell', 'Hunde-Schwimmweste für den Alltag', 'Nackenkissen für Kindersitz', 'Sicherheitsgurt für Hunde im Auto', 'Resin-Gartenfigur Zwerg mit Kletterseil', 'Autositz-Schutzunterlage für Kindersitze', 'Tragbarer Baby-Essstuhl mit Sicherheitsgurt', 'Rutsche mit Kletterwand');
ja('fremdstecker', 'Ladegerät mit US-Stecker', 'Lampe US Plug');
ja('spielesammlung', 'Retro-Konsole mit 10000 Spielen'.replace('Spielen', 'Spiele'), 'Handheld mit 500 Spiele-Klassikern');
// Vormittag 27.12.2026: Geräte am Netz, Sonnenschutz, Tritium, Babynester, Uhrenkopien
ja('warmwasserhahn', 'Elektrischer Warmwasserhahn mit Sofortheizung', 'Kompakter Durchlauferhitzer für Küche', 'Elektrischer Wasserhahn mit Digitalanzeige', 'Elektrischer Warm- und Kaltwasserhahn', 'Instant Electric Water Heater Faucet');
ja('sonnenschutzmittel', 'Ganzkörper Sonnencreme SPF50 mit Lichtschutz', 'BB Cream 3-in-1 mit LSF 30', 'Sonnenschutzöl für Weizenbräune', 'Gesichtssonnenschutz SPF 50 PA+++ 60 ml', 'Leichtes Sonnenschutz-Lotion');
ja('tritium', 'Tritium Herrenuhr', 'Tritium Sportuhr'); ja('autoladestation', 'EV Ladebox mit Fahrzeug- und Haushaltsanschluss', 'Wallbox 11 kW');
ja('babynest', 'Baby-Nestchen mit Anti-Druck-Matratze', 'Baby Schlafpositionierer', 'Keilkissen für Babys', 'Babynest mit Decke');
ja('uhrenkopie', 'Uhr mit Aufdruck Seamaster', 'Herrenuhr Royal Oak Stil', 'Datejust Automatikuhr');
n++; assert.equal(rechtSperre({ title: 'Business-Uhr', description: '<p>Superlative Chronometer, officially certified</p>' })[0]?.kennung, 'uhrenkopie');
nein('Wasserhahn aus Kupfer für die Wand', 'Elektrische Munddusche mit 300-ml-Tank', 'Tragbare elektrische Dusche für Outdoor & Haushalt', 'Wasserhahn-Aufsatz mit Sensor', 'Angelschirm als Sonnenschutz für Camping und Strand', 'Sonnenschutzjacke', 'Sonnenhut mit breiter Krempe', 'Kühlende Sonnenschutzhandschuhe, touchscreenfähig',
  'Stadium-Lampe', 'Halter für EV-Ladekabel', 'Vogelnest aus Rattan', 'Osternest aus Filz', 'Keilkissen aus Memory-Schaum', 'Uhrenarmband aus Stahl, 20 mm', 'Automatikuhr mit offenem Zifferblatt', 'Selbstbräunungstropfen für Gesicht und Körper', 'Sonnencreme-Spender zum Umhängen');
// Beschreibung zählt nur bei eindeutigen Wörtern
n++; assert.equal(rechtSperre({ title: 'Anzeige fürs Auto', description: '<p>Funktioniert als Radarwarner.</p>' })[0]?.kennung, 'radarwarner');
n++; assert.deepEqual(rechtSperre({ title: 'Rucksack', description: '<p>Mit Fach für Funkgerät und Motorradhelm.</p>' }), []);
// Verwechslungen: diese Titel stehen zu Recht im Shop
nein('Kostüm Polizistin mit Schlagstock', 'Airsoft-Maske aus Stahlgitter', 'Boxsack für Selbstverteidigung und Kampfsport', 'Wasserpistole für Kinder', 'Sahnespender aus Edelstahl', 'Aroma-Vernebler aus Holz', 'Tasche in Krokodilleder-Optik', 'Totenkopf-Schädel aus Kunstharz', 'Reiseadapter US-Stecker auf EU', 'Zahnpasta Whitening Creme für die Zähne', 'Gurtmesser für den Notfall', 'Rosenschere mit Teleskopstange', 'Trekkingstock Teleskop', 'Aufhellende Augencreme');
nein('Schwarze Lederstiefel mit weichem Sohlenabsatz', '24er Set Schwarze Schmetterling Press-On Nägel', 'Motorradhelm-Rucksack mit Carbon-Muster', 'Bluetooth Headset für Motorradhelme', 'Motorradhelm-Wandhalter',
  'Behälter für Kontaktlinsen', 'Walkie-Talkie Batteriebox', 'Grünlicht 12-Linien Laser-Nivelliergerät', 'Laser-Entfernungsmessgerät', 'WLAN-Signalverstärker mit zwei Netzwerkanschlüssen', 'Autoradio Signalverstärker', 'Verstärker für Kabel-TV und Antenne, 20 dB',
  'Ultraschall Mückenarmband für Outdoor', 'Elektrische Mückenfalle für Innenräume', 'Magnetischer Insektenschutz für Türen', 'Köder-Set für Süss- und Salzwasser', 'Nylon-Fischköder-Tasche – 39×23×15 cm', 'Ozon-Luftreiniger für Kühlschrank', 'UV-Desinfektionsbox', 'Microneedling Derma Roller 0.25 mm', 'Microneedling Anti-Falten Serum',
  'Handgelenk-Ventilator mit Spiegel', 'Pestizid-Entferner für Obst und Gemüse', 'Drohnen-Rucksack', 'Ersatz-Propeller für Drohne', 'Hundehalsband aus Leder', 'Kabelloser Milbensauger mit UV-Licht für Matratze und Sofa', 'Detektor für versteckte Kameras & Wanzen', 'Wasserfester Abdeckstift für Tattoos und Muttermale',
  'Tätowier-Mustercreme – temporär, wasserfest', 'Zahnbürsten-Desinfektor', 'Weisse Zahnpasta mit Minze', 'Lasercut-Bausatz aus Holz', 'Brettspiele für 4 Personen', 'Regenjacke in Radarblau', 'Clip für Führerschein', 'Babyphone mit Fernzugriff und Gegensprechfunktion', 'BT56 FM Transmitter mit Bluetooth-Freisprechfunktion', 'Lehrmodell rheumatischer Handflächenläsionen', 'Laser-Zeiger für Nivelliergerät', 'Insekten-Köder zum Angeln', 'Tattoo-Farbe temporär, abwaschbar', 'UV-Ozon-Desinfektionsbox für Unterwäsche');
n++; assert.equal(new Set(REGELN.map(r => r[0])).size, REGELN.length);
console.log(`recht_sperre: ${n} Prüfungen ok`);
