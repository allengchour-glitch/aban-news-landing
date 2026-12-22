"""Neue Texte der Spur «nahe». Jede Angabe stammt aus der bisherigen Beschreibung (Lieferantendaten), den Produktbildern
oder den Variantennamen; CJ-Punkte waren am 22.12. leer, ein frisches Datenblatt gab es nicht."""

MARKE = "<!-- lx-seite1-2212 -->"
TRUST = '<div style="background:#f7faf7'
VERSAND = "Versand in die Schweiz CHF 4.90, ab CHF 50 nach Rabatt gratis."

# ---------------- Produkte: (SEO-Titel, Meta, neuer Kopfteil, Ende des Kopfteils) ----------------
PRODUKTE = {
    "glatteisen-fur-trockenes-und-nasses-haar-281472": dict(
        titel="Glätteisen für nasses und trockenes Haar, mit Glättkamm",
        meta="Glätteisen mit Kamm-Zinken für trockenes und nasses Haar, mit Kabel: 160 °C nach 3 Minuten, bis 190 °C. EU-Stecker wählbar, 30 Tage Rückgabe.",
        schnitt=TRUST,
        kopf=(
            "<!-- ls-var-v1 -->" + MARKE +
            "<p><strong>Glätteisen mit Glättkamm, laut Lieferant für trockenes und nasses Haar.</strong> An einem Arm sitzt ein goldfarbener Heizkamm, "
            "der schwarze Gegenarm klappt dagegen und hält die Strähne. Kein Akku: Das Gerät läuft mit Kabel an der Steckdose.</p>"
            "<h3>Angaben des Herstellers</h3><ul>"
            "<li>Aufheizen auf 160 °C in 3 Minuten, höchstens 190 °C</li>"
            "<li>50 W, 110–220 V</li>"
            "<li>Legierung und ABS-Kunststoff, Gold und Schwarz</li></ul>"
            "<h3>Häufige Fragen</h3>"
            "<p><strong>Welchen Stecker soll ich wählen?</strong> Für die Schweiz «EU-Stecker» (ist vorausgewählt).</p>"
            "<p><strong>Gibt es das auch ohne Kabel?</strong> Dieses Modell nicht. Mit Akku gibt es zum Beispiel das "
            "<a href=\"/products/kabelloser-mini-glatteisen-267c26\">kabellose Mini-Glätteisen</a>; weitere Geräte findest du unter "
            "<a href=\"/collections/glaetteisen-glaettkaemme\">Glätteisen und Glättkämme</a>.</p>"
            "<p><strong>Wirklich auf nassem Haar?</strong> So nennt es der Lieferant. Probiere es zuerst an einer einzelnen Strähne.</p>\n"),
        alt=["Glätteisen mit Kamm-Zinken in Gold und Schwarz, geöffnet", "Glätteisen mit Glättkamm neben der Verpackung",
             "Glätteisen mit Kamm-Zinken beim Glätten einer Strähne", "Glätteisen mit Kamm-Zinken, geschlossen",
             "Verpackung des Glätteisens auf einer Waage"],
        option=[("European regulations", "EU-Stecker"), ("U.S. regulations", "US-Stecker"),
                ("British regulatory", "UK-Stecker"), ("Australian regulations", "AU-Stecker")],
        optname="Stecker",
    ),
    "ambiente-luftbefeuchter-005440": dict(
        titel="Luftbefeuchter kaufen: Ambiente Raumbefeuchter | LuxeStyle",
        meta="Kleiner Luftbefeuchter mit Licht: 220 ml, 11 cm, USB, bis 8 Stunden im Intervall. Für Nachttisch und Schreibtisch. Versand CH 4.90, ab CHF 50 gratis.",
        schnitt=TRUST,
        kopf=(
            MARKE +
            "<p><strong>Kleiner Luftbefeuchter in Kugelform mit Licht und Schneemann-Figur.</strong> 220 ml Tank, 11 × 11 × 11 cm: Er ist für den "
            "Platz direkt neben dir gedacht, etwa auf dem Nachttisch oder Schreibtisch, nicht für ein ganzes Zimmer.</p>"
            "<h3>Angaben des Herstellers</h3><ul>"
            "<li>Sprühmenge 30–40 ml pro Stunde</li>"
            "<li>Bis 4 Stunden dauernd oder 8 Stunden im Intervall</li>"
            "<li>Strom über USB, 5 V / 1 A, 2.5 W</li>"
            "<li>Gehäuse aus ABS-Kunststoff</li>"
            "<li>Dabei: Befeuchter mit Licht, Datenkabel und Anleitung. Ein Netzteil ist nicht aufgeführt.</li></ul>"
            "<h3>Häufige Fragen</h3>"
            "<p><strong>Welche Farbe bekomme ich?</strong> Die Fotos zeigen Weiss und Rot. Eine Farbe wählen kannst du derzeit nicht.</p>"
            "<p><strong>Darf Duftöl hinein?</strong> Das nennt der Lieferant nicht, nimm also nur Wasser. Geräte für Öl findest du unter "
            "<a href=\"/collections/sub-aroma-diffuser\">Aroma-Diffuser und Duftlampen</a>.</p>"
            "<p><strong>Und für ein ganzes Zimmer?</strong> Dann nimm ein grösseres Gerät. Welche Grösse zu welchem Raum passt, steht im "
            "<a href=\"/blogs/ratgeber/luftbefeuchter-groesse-raum-ratgeber\">Ratgeber zur Luftbefeuchter-Grösse</a>.</p>\n"),
        alt=["Ambiente Luftbefeuchter in Weiss mit Schneemann-Figur", "Weisser Luftbefeuchter mit Licht, sprüht Nebel",
             "Ambiente Luftbefeuchter in Rot", "Roter Luftbefeuchter in zwei Händen, sprüht Nebel",
             "Luftbefeuchter in Weiss und Rot mit eingeschaltetem Licht"],
    ),
    "schmuck-organizer-box-aus-samt-632300": dict(
        titel="Schmuckbox aus Samt mit 2 Ebenen, 25 × 17 × 8.5 cm",
        meta="Schmuckbox aus Samt mit Ringrollen, kleinen Fächern und Haken für Halsketten, 25 × 17 × 8.5 cm, drei Farben. Versand CH 4.90, ab CHF 50 gratis.",
        schnitt='<div class="ls-produktdetails">',
        kopf=(
            MARKE +
            "<p><strong>Schmuckbox aus Samt mit zwei Ebenen, 25 × 17 × 8.5 cm.</strong> Oben liegt ein herausnehmbarer Einsatz mit Ringrollen "
            "und kleinen Fächern, darunter ist Platz für Armbänder und grössere Stücke.</p>"
            "<h3>So ist sie eingeteilt</h3><ul>"
            "<li>Deckel: Halter mit Druckknopf für Halsketten, darunter eine Stofftasche</li>"
            "<li>Oberer Einsatz: Rillen für Ringe und Ohrstecker, kleine Fächer</li>"
            "<li>Unten: grössere Fächer mit versetzbaren Trennwänden</li>"
            "<li>Schliesse vorne, Farben Milchkaffee-Aprikose, Jadegrün (auf den Fotos ein Olivton) und Dunkelrot</li></ul>"
            "<p>Der Schmuck auf den Fotos ist nicht dabei. Suchst du eine schlichte Schatulle ohne Fächer, passt die "
            "<a href=\"/products/samt-schmuckbox-fur-armbander-halsketten-613700\">Samt-Schmuckbox in sechs Farben</a>.</p>\n"),
        alt=["Schmuckbox aus Samt in Jadegrün mit zwei Ebenen", "Ringrillen und kleine Fächer im oberen Einsatz",
             "Schmuckbox aus Samt in Milchkaffee-Aprikose, geöffnet", "Schmuckbox in Jadegrün, Einsatz wird herausgehoben",
             "Halter für Halsketten im Deckel", "Masse der Schmuckbox: 25 × 17 × 8.5 cm",
             "Aufteilung der Schmuckbox mit Deckeltasche und unteren Fächern", "Schmuckbox aus Samt in Dunkelrot, geöffnet"],
        option=[("Milchkaffee-Aprikose", "Milchkaffee-Aprikose"), ("Smaragdgrün", "Jadegrün"), ("Dunkelnachtrot", "Dunkelrot")],
    ),
    "samt-schmuckbox-fur-armbander-halsketten-613700": dict(
        titel="Schmuckbox aus Samt mit Schliesse, 6 Farben",
        meta="Schlichte Schmuckschatulle aus Samt mit offenem Innenraum und Metallschliesse, in sechs Farben. Versand CH 4.90, ab CHF 50 gratis, 30 Tage Rückgabe.",
        schnitt='<div class="ls-produktdetails">',
        kopf=(
            "<!-- ls-var-v1 -->" + MARKE +
            "<p><strong>Schlichte Schmuckschatulle aus Samt mit einem offenen Innenraum.</strong> Der Deckel ist innen glatt bezogen, ein "
            "Stoffband hält ihn offen, vorne schliesst eine Metallschliesse.</p>"
            "<h3>Gut zu wissen</h3><ul>"
            "<li>Ohne Trennwände und Ringrillen: ein Fach für Armbänder, Halsketten oder alles, was zusammen liegen darf</li>"
            "<li>Sechs Farben: Hellblau, Altrosa, Beige, Grün, Rosa und Dunkelblau</li>"
            "<li>Die Masse nennt der Lieferant nicht</li></ul>"
            "<p>Brauchst du Fächer, passt die <a href=\"/products/schmuck-organizer-box-aus-samt-632300\">Schmuckbox mit zwei Ebenen</a>.</p>\n"),
        alt=["Samt-Schmuckbox in Dunkelblau, geöffnet", "Samt-Schmuckbox in Hellblau, geöffnet", "Samt-Schmuckbox in Rosa, geöffnet",
             "Samt-Schmuckboxen in mehreren Farben, geschlossen", "Samt-Schmuckbox in Beige, geöffnet", "Samt-Schmuckbox in Grün, geöffnet",
             "Samt-Schmuckbox in Altrosa, geöffnet"],
        option=[("G80", "Hellblau"), ("G86", "Altrosa"), ("G96", "Beige"), ("G116", "Grün"), ("G118", "Rosa"), ("G119", "Dunkelblau")],
    ),
    "notfallradio-mit-solar-und-handkurbel-610700": dict(
        titel="Kurbelradio mit Solar, Taschenlampe & SOS-Alarm",
        meta="Notfallradio mit Handkurbel, Solar und USB-C: UKW und Mittelwelle, Taschenlampe, SOS-Alarm, lädt dein Handy. Kein DAB+. Versand CH CHF 4.90.",
        schnitt='<div class="ls-produktdetails">',
        kopf=(
            MARKE +
            "<p><strong>Kurbelradio mit Solarpanel, Taschenlampe und SOS-Alarm.</strong> Du lädst es per USB-C, mit der Handkurbel oder über das "
            "Solarpanel, es läuft auch mit AAA-Batterien. Über den USB-Anschluss gibt es Strom an dein Handy ab.</p>"
            "<h3>Das ist dran</h3><ul>"
            "<li>Empfang: UKW (FM 87–108 MHz) und Mittelwelle (AM 520–1710 kHz)</li>"
            "<li>Taschenlampe und LED-Leselampe</li>"
            "<li>SOS-Taste mit Alarmton</li>"
            "<li>Akku 4000 mAh, Lautsprecher mit 3 W</li>"
            "<li>156 × 80 × 63 mm, Kunststoff, in Armeegrün, Grün, Orange oder Rot</li></ul>"
            "<h3>Häufige Fragen</h3>"
            "<p><strong>Empfängt es DAB+?</strong> Nein. Sender, die nur über DAB+ senden, hörst du damit nicht. Prüfe vor dem Kauf, ob dein "
            "Sender auf UKW läuft.</p>"
            "<p><strong>Was bedeutet «WB» auf der Skala?</strong> Auf den meisten Fotos steht dort «WB». Das ist der Wetterfunk in Nordamerika, in der Schweiz empfängst du dort nichts.</p>"
            "<p><strong>Welche Version soll ich wählen?</strong> Für die Schweiz die «Europäische Version» (ist vorausgewählt). Worin sie sich "
            "von der amerikanischen unterscheidet, gibt der Lieferant nicht an.</p>"
            "<p><strong>Reichen Kurbel und Solar?</strong> Sie sind zum Überbrücken gedacht. Lade das Radio vorher per USB voll.</p>\n"),
        option=[("Armeegrün, Europäische Version, 4000 mah", "Armeegrün, Europäische Version, 4000 mAh"),
                ("Grün, Europäische Version, 4000 mah", "Grün, Europäische Version, 4000 mAh"),
                ("Orange, Europäische Version, 4000 mah", "Orange, Europäische Version, 4000 mAh"),
                ("Rot, Europäische Version, 4000 mah", "Rot, Europäische Version, 4000 mAh"),
                ("Armeegrün, Amerikanische Version, 4000 mah", "Armeegrün, Amerikanische Version, 4000 mAh"),
                ("Grün, Amerikanische Version, 4000 mah", "Grün, Amerikanische Version, 4000 mAh"),
                ("Orange, Amerikanische Version, 4000 mah", "Orange, Amerikanische Version, 4000 mAh"),
                ("Rot, Amerikanische Version, 4000 mah", "Rot, Amerikanische Version, 4000 mAh")],
    ),
}

# ---------------- Kollektion Glätteisen: ganzer Kopftext ----------------
GLAETT = dict(
    handle="glaetteisen-glaettkaemme",
    titel="Glätteisen, Haarglätter & Glättkämme, auch kabellos",
    meta="Glätteisen, Haarglätter und Glättkämme, auch kabellos mit Akku. Versand in die Schweiz CHF 4.90, ab CHF 50 nach Rabatt gratis, 30 Tage Rückgabe.",
    html=(
        "<p><strong>Glätteisen, Haarglätter und Glättkämme.</strong> Hier findest du klassische Glätteisen, beheizte Glättbürsten und Glättkämme, "
        "2-in-1-Geräte mit Lockenstab und Modelle ohne Kabel. " + VERSAND + " Im Direktversand rechnest du mit 10–20 Werktagen.</p>" + MARKE +
        "\n<h2>Welches Gerät passt zu dir?</h2><ul>"
        "<li><strong>Glätteisen:</strong> zwei beheizte Platten, Strähne für Strähne.</li>"
        "<li><strong>Glättbürste oder Glättkamm:</strong> beheizte Borsten oder Zinken, du ziehst sie wie eine Bürste durchs Haar.</li>"
        "<li><strong>Ohne Kabel:</strong> Modelle mit «kabellos» im Namen, zum Beispiel das "
        "<a href=\"/products/kabelloser-mini-glatteisen-267c26\">kabellose Mini-Glätteisen</a>.</li>"
        "<li><strong>Für nasses Haar:</strong> nur Geräte verwenden, die ausdrücklich dafür genannt sind, zum Beispiel das "
        "<a href=\"/products/glatteisen-fur-trockenes-und-nasses-haar-281472\">Glätteisen für trockenes und nasses Haar</a>.</li>"
        "<li><strong>Stecker:</strong> Gibt es eine Stecker-Auswahl, nimm für die Schweiz den EU-Stecker.</li></ul>"
        "<p>Lockenstäbe und Föhne findest du unter <a href=\"/collections/glaetteisen-locken-foehn\">Glätteisen, Lockenstäbe und Föhne</a>.</p>"),
    fr=dict(
        meta_title="Lisseurs, brosses et peignes lissants, aussi sans fil",
        meta_description="Lisseurs, brosses et peignes lissants, aussi sans fil avec batterie. Livraison en Suisse CHF 4.90, offerte dès CHF 50 après rabais, retours 30 jours.",
        body_html=(
            "<p><strong>Lisseurs, brosses et peignes lissants.</strong> Vous trouvez ici des lisseurs classiques, des brosses et peignes chauffants, "
            "des appareils 2 en 1 avec fer à boucler et des modèles sans fil. Livraison en Suisse CHF 4.90, offerte dès CHF 50 après rabais. "
            "En envoi direct, comptez 10 à 20 jours ouvrables.</p>\n<h2>Quel appareil vous convient?</h2><ul>"
            "<li><strong>Lisseur:</strong> deux plaques chauffantes, mèche après mèche.</li>"
            "<li><strong>Brosse ou peigne lissant:</strong> poils ou dents chauffants, à passer comme une brosse.</li>"
            "<li><strong>Sans fil:</strong> les modèles «kabellos», par exemple le "
            "<a href=\"/fr/products/kabelloser-mini-glatteisen-267c26\">mini lisseur sans fil</a>.</li>"
            "<li><strong>Cheveux mouillés:</strong> uniquement les appareils prévus pour cela, par exemple le "
            "<a href=\"/fr/products/glatteisen-fur-trockenes-und-nasses-haar-281472\">lisseur pour cheveux secs et mouillés</a>.</li>"
            "<li><strong>Prise:</strong> s'il y a un choix, prenez la prise UE pour la Suisse.</li></ul>"
            "<p>Les fers à boucler et sèche-cheveux sont sous <a href=\"/fr/collections/glaetteisen-locken-foehn\">lisseurs, boucleurs et sèche-cheveux</a>.</p>")),
)

# ---------------- Kollektion Aroma: nur der erste Absatz wird ersetzt, Rest bleibt ----------------
AROMA = dict(
    handle="sub-aroma-diffuser",
    kopf=(
        "<p><strong>Duftlampen, Aroma-Diffuser und Luftbefeuchter.</strong> Ob Ultraschall-Diffuser mit Licht, Flammeneffekt oder eine Lampe, "
        "die eine Duftkerze wärmt: Hier wählst du, wie der Duft in den Raum kommt. " + VERSAND + "</p>" + MARKE +
        "\n<h2>Welche Duftlampe passt zu dir?</h2><ul>"
        "<li><strong>Kerzenwärmer-Lampe:</strong> Eine Glühbirne wärmt die Duftkerze, ohne offene Flamme, etwa die "
        "<a href=\"/products/duftlampe-mit-dimmbarer-kerzenlicht-base-827584\">Duftlampe mit dimmbarer Kerzenlicht-Base</a>.</li>"
        "<li><strong>Ultraschall-Diffuser mit Flammeneffekt:</strong> vernebelt Wasser mit Duftöl, die «Flamme» ist Licht, etwa der "
        "<a href=\"/products/flammen-aroma-diffusor-fur-zuhause-910208\">Flammen-Aroma-Diffusor</a> mit 300 ml und Timer.</li>"
        "<li><strong>Kleiner Diffuser:</strong> der <a href=\"/products/kerzenlicht-aromadiffuser-412288\">Kerzenlicht-Aromadiffuser</a> mit 120 ml, "
        "schaltet ab, wenn das Wasser leer ist.</li>"
        "<li><strong>Räuchergefässe:</strong> zum Beispiel aus Keramik, für Räucherwerk statt Öl.</li></ul>"),
    kopf_fr=(
        "<p><strong>Lampes à parfum, diffuseurs d'arômes et humidificateurs.</strong> Diffuseur à ultrasons avec lumière, effet flamme ou lampe "
        "qui chauffe une bougie parfumée: choisissez comment le parfum se diffuse. Livraison en Suisse CHF 4.90, offerte dès CHF 50 après rabais.</p>"
        "\n<h2>Quelle lampe à parfum choisir?</h2><ul>"
        "<li><strong>Lampe chauffe-bougie:</strong> une ampoule chauffe la bougie parfumée, sans flamme nue, par exemple la "
        "<a href=\"/fr/products/duftlampe-mit-dimmbarer-kerzenlicht-base-827584\">lampe à parfum avec socle et lumière réglable</a>.</li>"
        "<li><strong>Diffuseur à ultrasons à effet flamme:</strong> il nébulise de l'eau avec de l'huile parfumée, la «flamme» est une lumière, par exemple ce "
        "<a href=\"/fr/products/flammen-aroma-diffusor-fur-zuhause-910208\">diffuseur à flamme</a> de 300 ml avec minuterie.</li>"
        "<li><strong>Petit diffuseur:</strong> le <a href=\"/fr/products/kerzenlicht-aromadiffuser-412288\">diffuseur façon bougie</a> de 120 ml, "
        "il s'arrête quand le réservoir est vide.</li>"
        "<li><strong>Brûle-encens:</strong> par exemple en céramique, pour l'encens au lieu de l'huile.</li></ul>"),
    vorne=["duftlampe-mit-dimmbarer-kerzenlicht-base-827584", "flammen-aroma-diffusor-fur-zuhause-910208",
           "kerzenlicht-aromadiffuser-412288", "ultraschall-luftbefeuchter-mit-aromatherapie-327744",
           "vulkan-flammen-aroma-diffusor-luftbefeuchter-860288",
           "wolken-luftbefeuchter-mit-aromatherapie-nachtl-974784", "holzoptik-ultraschall-luftbefeuchter-34fb55"],
)

# ---------------- Ratgeber: ein Absatz je Artikel; Einfügemarke = davor einsetzen (None = am Ende) ----------------
RATGEBER = {
    "haarstyling-tools-fohn-glatteisen-lockenstab-richtig-einsetzen": (None,
        "<p><strong>Passend dazu:</strong> <a href=\"/collections/glaetteisen-glaettkaemme\">Glätteisen, Haarglätter und Glättkämme</a>, "
        "auch Modelle ohne Kabel.</p>"),
    "luftbefeuchter-groesse-raum-ratgeber": (None,
        "<p><strong>Nur für den Platz neben dir:</strong> der <a href=\"/products/ambiente-luftbefeuchter-005440\">kleine Ambiente Luftbefeuchter</a> "
        "mit 220 ml für Nachttisch oder Schreibtisch.</p>"),
    "schmuck-verschenken-2026-geschenkideen": ("<!-- lx-produkte -->",
        "<p>Zum Schmuck passt eine Aufbewahrung, etwa die <a href=\"/products/schmuck-organizer-box-aus-samt-632300\">Schmuckbox aus Samt mit zwei "
        "Ebenen</a> oder die <a href=\"/products/samt-schmuckbox-fur-armbander-halsketten-613700\">schlichte Samt-Schmuckbox</a>.</p>\n"),
    "powerstation-solargenerator-strom-fur-camping-notfall": ("<!-- lx-faq",
        "<p><strong>Eine Nummer kleiner:</strong> Wenn es nur um Radio, Licht und etwas Handy-Strom geht, reicht ein "
        "<a href=\"/products/notfallradio-mit-solar-und-handkurbel-610700\">Kurbelradio mit Solarpanel</a>.</p>\n"),
    "rucksack-fur-alltag-uni-reise-der-grosse-rucksack-guide": ("<!-- lx-produkte -->",
        "<p>Für Training und Sport findest du eigene Modelle unter "
        "<a href=\"/collections/freizeit-sportrucksaecke\">Sportrucksäcke und Freizeitrucksäcke</a>.</p>\n"),
}
