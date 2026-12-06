#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""elektronik_seo_0512.py — Kaufberatung + SEO-Titel/-Meta für 47 dünne Elektronik- und Geräte-Kollektionen (05.12.2026, 27 + 20).

ANLASS: Betreiber «mach alles besser, seo inhalte schwach bei elektro geräte etc». GEMESSEN 05.12.: von 123 Elektronik-/Geräte-Kollektionen im
Hauptmenü tragen die meisten 10–40 Wörter Text (Smartwatches 12, Küchengeräte 19, Ladegeräte 18, Bluetooth-Lautsprecher 19 …), die SEO-Titel
sind «X online kaufen | LuxeStyle CH». Die Produktseiten sind in Ordnung (Stichprobe 200 Bestseller: 58–220 Wörter, SEO-Titel und -Meta bei 200/200).
Auf der Seite steht die Beschreibung UNTER dem Produktraster («Details zu …»), ein längerer Text verdrängt also keine Ware.

WAS ES TUT: je Kollektion EIN Abschnitt Kaufberatung (H2, Stichpunkte, 1–3 H3-Fragen) wird hinter den vorhandenen Einleitungssatz gesetzt;
SEO-Titel (≤ 60 Zeichen) und -Meta (≤ 155) werden neu geschrieben (beide Felder, SEOInput ersetzt).
NICHT ANGEFASST (Byte für Byte): alles ab dem ersten Schutzblock — Vertrauenszeile «🚚 Lieferzeit …» + <!--gd2--> (kollektion_versprechen_s3.py),
«<h2>Häufige Fragen</h2>» (ChatGPT-Antwortseiten, faq_preis_wache.py/faq_preise_nachziehen.py), «<!-- ls-verwandt -->» (interne_links.py).
Ausnahme: `staubsauger-zubehoer` — dort ersetzt der Kopf «Staubsauger & Zubehör aus unserem Sortiment.» durch einen echten Einleitungssatz.
Texte: Sitzung (kein Groq), du-Form, kein ß, kein «!», keine Preise/Lieferzeiten/Mengen (die gehören den Wächtern), keine Heilsversprechen,
keine Fremdmarken; technische Aussagen sind allgemeines Wissen oder stehen mit «soweit der Lieferant sie nennt» unter Vorbehalt (nichts erfunden).
Ledger: dropship/elektronik-seo-0512/vorher.json (Altwerte, wird nie überschrieben); Rückweg `--zurueck`.

  python3 automation/elektronik_seo_0512.py --selbsttest      # Textprüfung ohne Netz
  python3 automation/elektronik_seo_0512.py                   # Trockenlauf (liest live, schreibt nichts)
  SCHARF=1 python3 automation/elektronik_seo_0512.py          # schreibt + liest zurück
  SCHARF=1 python3 automation/elektronik_seo_0512.py --zurueck
  python3 automation/elektronik_seo_0512.py --wache            # nur lesend, täglich im Aufseher: Abschnitte/Schutzblöcke da? + noch dünne Kollektionen
Letzte Zeile: «ELEKTRONIK-SEO: …».
"""
import json
import os
import re
import sys
import time
from html.parser import HTMLParser

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "elektronik-seo-0512", "vorher.json")
# 06.12.2026: «Gratis-Versand ab CHF 50» braucht ein Land in der Nähe (Regel R6, kollektion_versprechen_s3.py): Liechtenstein zahlt immer CHF 14.90.
# Vorher «Gratis-Versand ab CHF 50 nach Rabatt.» → 83 Kollektionen rot in der Ampel KOLL-VERSPRECHEN. «Versandfrei CH …» ist genauso lang (37 Zeichen) und
# sprengt die 155 Zeichen der SEO-Beschreibung nicht (mit «Gratis-Versand CH …» waren es 12 Seiten zu lang) — dieselbe Kurzform wählt S3 selbst bei engem Platz.
GRATIS = "Versandfrei CH ab CHF 50 nach Rabatt."
MARKE = " | LuxeStyle"

# Schutzblöcke: ab hier gehört der Text anderen Schreibern.
TAIL_RE = re.compile(r"<p>[^<]*🚚 Lieferzeit auf jeder Produktseite|<!--gd2-->|<h2[^>]*>\s*Häufige Fragen|<!--\s*ls-verwandt\s*-->")

PLAN = []


def eintrag(handle, titel, meta, html, kopf_alt=None, kopf_neu=None):
    PLAN.append({"handle": handle, "titel": titel, "meta": meta, "html": html.strip(), "kopf_alt": kopf_alt, "kopf_neu": kopf_neu})


# ───────────────────────── Batch 1: Handy & Laden ─────────────────────────
eintrag("powerbanks", "Powerbanks kaufen: Mini, magnetisch & Solar" + MARKE,
        "Powerbanks kaufen: Mini, magnetisch, mit Kabel oder Solar. Kapazität in mAh und Anschlüsse im Vergleich. " + GRATIS, """
<h2>Powerbank kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Kapazität:</strong> Die Angabe in mAh sagt, wie viel Strom die Zellen speichern. Beim Laden gehen Verluste an, nutzbar sind meist etwa 60 bis 70 Prozent. Eine Powerbank mit 10'000 mAh lädt ein durchschnittliches Smartphone ungefähr ein- bis zweimal, eine mit 20'000 mAh entsprechend öfter.</li>
<li><strong>Anschlüsse:</strong> USB-C ist der gängige Anschluss und lädt oft auch die Powerbank selbst schneller auf. Modelle mit mehreren Ausgängen versorgen zwei oder mehr Geräte gleichzeitig; die Leistung je Anschluss steht auf der Produktseite, soweit der Lieferant sie nennt.</li>
<li><strong>Ladeleistung:</strong> Für schnelles Laden müssen Powerbank, Kabel und Gerät dasselbe Verfahren unterstützen, zum Beispiel USB Power Delivery. Fehlt eines davon, lädt das Gerät langsamer.</li>
<li><strong>Bauform:</strong> Mini-Modelle passen in die Jackentasche, Modelle mit 20'000 mAh und mehr sind grösser und schwerer. Magnetische Powerbanks haften an Handys mit Magnetring oder passender Hülle, Modelle mit eingebautem Kabel ersparen dir das lose Kabel.</li>
<li><strong>Solar-Modelle:</strong> Die kleine Solarzelle liefert nur wenig Strom und taugt als Notreserve im Freien, aber nicht als Hauptlademethode.</li>
</ul>
<h3>Darf eine Powerbank ins Flugzeug?</h3>
<p>Powerbanks gehören ins Handgepäck, nicht in den aufgegebenen Koffer. Bis 100 Wh sind sie bei den meisten Fluggesellschaften ohne Sondergenehmigung erlaubt; bei 3,7 V entsprechen rund 27'000 mAh etwa 100 Wh. Einzelne Airlines begrenzen die Anzahl oder die Nutzung an Bord, lies deshalb vor dem Flug die Regeln deiner Fluggesellschaft nach.</p>
<h3>Wie gehe ich sicher mit einer Powerbank um?</h3>
<p>Schütze sie vor Hitze und Nässe, benutze keine Powerbank mit sichtbaren Schäden oder aufgeblähtem Gehäuse und lass sie beim Laden nicht auf weichen Unterlagen wie Bett oder Sofa liegen. Dazu passen <a href="/collections/ladekabel-datenkabel">Ladekabel</a>, <a href="/collections/ladegeraete-netzteile">Netzteile</a> und <a href="/collections/kabellos-laden">kabellose Ladegeräte</a>.</p>
""")

eintrag("kabellos-laden", "Kabelloses Laden: Qi-Lader & Ladestationen" + MARKE,
        "Kabellose Ladegeräte mit und ohne Magnet, Ladepads und 2-in-1- oder 3-in-1-Stationen für Handy, Ohrhörer und Uhr. " + GRATIS, """
<h2>Kabellos laden: worauf es ankommt</h2>
<ul>
<li><strong>Standard:</strong> Die meisten kabellosen Ladegeräte arbeiten nach dem Qi-Standard. Dein Handy muss kabelloses Laden unterstützen; ob es das tut, steht in den technischen Angaben des Geräts.</li>
<li><strong>Magnetisch oder Pad:</strong> Magnetische Lader halten das Handy genau auf der Spule, wenn es einen Magnetring oder eine passende Hülle hat. Ladepads ohne Magnet funktionieren mit jedem kompatiblen Handy, das Handy muss aber mittig aufliegen.</li>
<li><strong>Leistung:</strong> Kabellos lädt ein Handy meist langsamer als per Kabel. Höhere Wattzahlen laden schneller, wenn Handy und Netzteil sie unterstützen; die Angabe steht beim Artikel.</li>
<li><strong>Mehrfach-Stationen:</strong> 2-in-1- und 3-in-1-Stationen laden zum Beispiel Handy, Ohrhörer und Uhr gleichzeitig. Die Ladefläche für die Uhr ist oft nur für bestimmte Modelle gedacht, prüfe sie vor dem Kauf.</li>
<li><strong>Netzteil:</strong> Viele Lader brauchen ein separates USB-Netzteil. Was zum Lieferumfang gehört, steht auf der Produktseite.</li>
</ul>
<h3>Warum lädt mein Handy nicht?</h3>
<p>Meist liegt es an der Ausrichtung oder an der Hülle. Dicke Hüllen, Metallplatten, Kartenfächer und Ringhalter auf der Handyrückseite stören die Übertragung. Lege das Handy mittig auf und nimm im Zweifel die Hülle ab. Magnetkarten und Schlüsselkarten gehören nicht zwischen Handy und Ladefläche.</p>
<h3>Wird das Handy beim kabellosen Laden warm?</h3>
<p>Etwas Wärme entsteht bei jedem Laden, beim kabellosen etwas mehr, weil ein Teil der Energie als Wärme verloren geht. Wird das Handy ungewöhnlich heiss, unterbrich das Laden und prüfe die Ausrichtung. Weitere Möglichkeiten: <a href="/collections/powerbanks">Powerbanks</a>, <a href="/collections/ladegeraete-netzteile">Netzteile</a> und <a href="/collections/auto-ladegeraete">Auto-Ladegeräte</a>.</p>
""")

eintrag("ladegeraete-netzteile", "Ladegeräte & Netzteile: USB-C, GaN, Mehrfach" + MARKE,
        "USB-C-Ladegeräte, Schnelllader, GaN-Netzteile und Mehrfach-Lader für Handy, Tablet und andere USB-Geräte. " + GRATIS, """
<h2>Ladegerät kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Leistung in Watt:</strong> Ein Gerät zieht in der Regel nur so viel Strom, wie es verträgt. Ein stärkeres Netzteil ist deshalb meist unbedenklich, ein zu schwaches lädt langsam. Laptops brauchen oft deutlich mehr Leistung als Handys.</li>
<li><strong>Schnellladeverfahren:</strong> Über USB-C ist USB Power Delivery (PD) verbreitet. Daneben gibt es herstellerspezifische Verfahren, die nur passende Geräte nutzen. Schnell lädt dein Gerät, wenn Netzteil, Kabel und Gerät dasselbe Verfahren beherrschen.</li>
<li><strong>Anschlüsse:</strong> Mehrfach-Lader mit USB-C und USB-A versorgen mehrere Geräte. Die Gesamtleistung verteilt sich dabei auf die Anschlüsse; Angaben zur Leistung je Port stehen beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>GaN-Technik:</strong> Ladegeräte mit Galliumnitrid (GaN) sind bei gleicher Leistung oft kleiner und erwärmen sich weniger.</li>
<li><strong>Stecker:</strong> Schweizer Steckdosen (Typ J) nehmen den Euro-Flachstecker (Typ C), aber keine Schuko-, UK-, US- oder AU-Stecker. Die Steckerform steht auf der Produktseite des Artikels.</li>
</ul>
<h3>Reicht mein altes Netzteil?</h3>
<p>Für ein Handy meist ja, es lädt dann nur langsamer als mit einem Schnelllader. Auch das Kabel zählt: Kabel, die mehr als 60 Watt übertragen, brauchen einen entsprechenden Chip, und ein einfaches Datenkabel bremst das Laden. Passende <a href="/collections/ladekabel-datenkabel">Ladekabel</a> findest du hier, ohne Steckdose helfen <a href="/collections/powerbanks">Powerbanks</a>.</p>
""")

eintrag("auto-ladegeraete", "Auto-Ladegeräte: USB, USB-C & kabellos" + MARKE,
        "Auto-Ladegeräte für den Zigarettenanzünder und kabellose Auto-Lader mit Halterung oder Magnet. " + GRATIS, """
<h2>Auto-Ladegerät: worauf es ankommt</h2>
<ul>
<li><strong>Bordspannung:</strong> Personenwagen haben ein 12-Volt-Bordnetz, Lastwagen oft 24 Volt. Lader mit der Angabe «12–24 V» passen in beide; prüfe die Angabe, bevor du einen Lader in einem Lastwagen einsteckst.</li>
<li><strong>Ports und Leistung:</strong> Zwei oder mehr Anschlüsse laden die Handys von Fahrer und Beifahrer gleichzeitig. Für schnelles Laden braucht es einen USB-C-Anschluss mit passendem Verfahren, zum Beispiel USB Power Delivery, und ein passendes Kabel.</li>
<li><strong>Kabellose Auto-Lader:</strong> Diese Modelle laden das Handy während der Fahrt und halten es mit Magnet oder Halterung. Prüfe, ob sie zur Grösse deines Handys und zum Platz im Auto (Lüftungsgitter, Armaturenbrett, Scheibe) passen. Dicke Hüllen oder Metallteile hinten am Handy können das Laden stören.</li>
<li><strong>Sitz in der Buchse:</strong> Ein fester Sitz vermeidet Wackelkontakte. Decke den Lader nicht ab, er wird im Betrieb warm.</li>
<li><strong>Stillstand:</strong> Bleibt die Buchse nach dem Abstellen des Motors unter Strom, belastet ein dauerhaft steckender Lader bei längerem Stillstand die Autobatterie. Im Zweifel ziehst du ihn nach der Fahrt ab.</li>
</ul>
<h3>Wie lade ich im Auto am schnellsten?</h3>
<p>Kombiniere einen Lader mit USB-C-Schnellladeanschluss mit einem passenden USB-C-Kabel. Ob dein Handy schnell lädt und welches Verfahren es nutzt, steht in dessen Datenblatt. Zum Nachladen unterwegs eignen sich ausserdem <a href="/collections/powerbanks">Powerbanks</a>, für den festen Platz im Auto <a href="/collections/handyhalter-staender">Handyhalter</a>.</p>
""")

eintrag("handy-zubehoer", None, None, """
<h2>Handy-Zubehör im Überblick</h2>
<ul>
<li><a href="/collections/powerbanks">Powerbanks</a>: Reserve-Akkus für unterwegs, vergleiche Kapazität in mAh und Anschlüsse.</li>
<li><a href="/collections/ladegeraete-netzteile">Ladegeräte &amp; Netzteile</a>: achte auf die Leistung in Watt und das Schnellladeverfahren.</li>
<li><a href="/collections/kabellos-laden">Kabelloses Laden</a>: Qi-Lader mit und ohne Magnet, auch als Mehrfach-Station.</li>
<li><a href="/collections/auto-ladegeraete">Auto-Ladegeräte</a>: für den Zigarettenanzünder oder kabellos mit Halterung.</li>
<li><a href="/collections/ladekabel-datenkabel">Ladekabel &amp; Datenkabel</a>: USB-C, Micro-USB und Mehrfachkabel.</li>
<li><a href="/collections/handyhalter-staender">Handyhalter &amp; Ständer</a>: zum Aufstellen oder Befestigen.</li>
<li><a href="/collections/handyhuellen-displayschutz">Hüllen &amp; Displayschutz</a>: nur passend zum genauen Handymodell.</li>
<li><a href="/collections/selfie-stative-foto">Selfie, Stative &amp; Foto-Zubehör</a>: für Fotos und Videos mit dem Handy.</li>
</ul>
<h3>So findest du das passende Zubehör</h3>
<p>Entscheidend ist der genaue Modellname deines Handys, nicht nur die Marke: Hüllen, Displayschutz und Halterungen passen nur zu bestimmten Modellen. Bei Ladegeräten und Kabeln zählt der Anschluss am Handy, zum Beispiel USB-C, Lightning oder Micro-USB. Elektrische Artikel nennen auf der Produktseite die Steckerform; Schweizer Steckdosen nehmen den Euro-Flachstecker (Typ C).</p>
""")

eintrag("ladekabel-datenkabel", "Ladekabel & Datenkabel: USB-C, Micro-USB" + MARKE,
        "USB-C-, Micro-USB- und Mehrfachkabel zum Laden und für Daten, auch zum Schnellladen. " + GRATIS, """
<h2>Ladekabel kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Anschlüsse:</strong> Am Handy-Ende sitzt je nach Modell USB-C, Lightning oder Micro-USB, das andere Ende steckt meist in USB-A oder USB-C. Der Anschluss muss zu deinem Gerät passen.</li>
<li><strong>Leistung:</strong> Für schnelles Laden muss das Kabel die Leistung tragen. Kabel, die mehr als 60 Watt übertragen, brauchen einen entsprechenden Chip; die Wattangabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Laden oder Daten:</strong> Nicht jedes Kabel überträgt Daten. Viele magnetische und sehr dünne Kabel laden nur oder übertragen langsam; wer Fotos kopieren will, achtet auf eine ausdrücklich genannte Datenübertragung.</li>
<li><strong>Länge und Material:</strong> Längere Kabel sind bequemer, bei sehr langen Kabeln sinkt unter Umständen die Ladeleistung. Geflochtene oder verstärkte Kabel halten Knicken oft länger stand.</li>
<li><strong>Mehrfachkabel:</strong> 3-in-1- und 4-in-1-Kabel haben mehrere Stecker für verschiedene Geräte; geladen wird meist nur ein Gerät gleichzeitig.</li>
</ul>
<h3>Warum lädt mein Gerät mit diesem Kabel langsam?</h3>
<p>Meist bremst ein Glied der Kette: ein schwaches Netzteil, ein Kabel ohne Schnellladeunterstützung oder ein Gerät, das die Leistung nicht annimmt. Prüfe alle drei. Passende <a href="/collections/ladegeraete-netzteile">Netzteile</a> und <a href="/collections/powerbanks">Powerbanks</a> findest du ebenfalls hier.</p>
""")

# ───────────────────────── Audio ─────────────────────────
eintrag("bluetooth-lautsprecher-boxen", "Bluetooth-Lautsprecher: wasserdicht & Outdoor" + MARKE,
        "Bluetooth-Lautsprecher und Boxen für unterwegs, Outdoor und Badezimmer. Akku, Schutzart und Anschlüsse vergleichen. " + GRATIS, """
<h2>Bluetooth-Lautsprecher kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Akku und Laufzeit:</strong> Die Laufzeitangabe gilt meist bei mittlerer Lautstärke; bei voller Lautstärke und eingeschaltetem Licht ist der Akku früher leer. Geladen wird meist per USB.</li>
<li><strong>Schutzart:</strong> IPX4 schützt vor Spritzwasser, IPX5 und IPX6 vor Strahlwasser, IPX7 hält kurzes Untertauchen aus. Für Dusche, Garten oder Strand reicht je nach Einsatz eine dieser Stufen; die Angabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Klang:</strong> Die Watt-Angabe sagt wenig über die tatsächliche Lautstärke aus. Mehr Aussagekraft haben Gehäusegrösse, Anzahl der Treiber und eine Passivmembran für mehr Bass. Kleine Boxen klingen bei hoher Lautstärke schneller verzerrt.</li>
<li><strong>Anschlüsse:</strong> Neben Bluetooth haben viele Modelle einen AUX-Eingang, einen USB-Anschluss oder einen Speicherkartenleser. Einzelne Boxen lassen sich zu einem Stereo-Paar koppeln.</li>
<li><strong>Zusatzfunktionen:</strong> Freisprecheinrichtung mit Mikrofon, Lichteffekte, Radio, Trageschlaufe für unterwegs oder ein Mikrofon-Eingang fürs Karaoke.</li>
</ul>
<h3>Wie weit reicht die Bluetooth-Verbindung?</h3>
<p>Meist rund zehn Meter ohne Hindernisse; Wände und Türen verkürzen die Reichweite. Bricht die Verbindung ab, hilft oft ein kürzerer Abstand oder das erneute Koppeln. Dazu passen <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörer</a>, <a href="/collections/mikrofone-zubehoer">Mikrofone</a> und <a href="/collections/powerbanks">Powerbanks</a> für Strom unterwegs.</p>
""")

eintrag("kopfhoerer-ohrhoerer", "Kopfhörer & Ohrhörer: In-Ear, Bluetooth, Sport" + MARKE,
        "Kopfhörer und Ohrhörer mit Bluetooth: In-Ear, Over-Ear, Open-Ear und Sport-Modelle, teils mit Geräuschunterdrückung. " + GRATIS, """
<h2>Kopfhörer und Ohrhörer: worauf es ankommt</h2>
<ul>
<li><strong>Bauform:</strong> In-Ear-Ohrhörer sitzen im Gehörgang, Over-Ear-Kopfhörer umschliessen die Ohren. Open-Ear- und Knochenschall-Modelle lassen die Ohren frei, damit du Umgebungsgeräusche weiter hörst.</li>
<li><strong>Passform:</strong> Bei In-Ear-Modellen entscheidet der Sitz über Klang und Halt. Ohrstöpsel in mehreren Grössen helfen, Ohrhaken und Bügel halten Sportmodelle beim Laufen.</li>
<li><strong>Geräuschunterdrückung:</strong> Aktive Geräuschunterdrückung (ANC) dämpft gleichmässige Geräusche wie Motorenlärm und verbraucht dafür Akku. Stimmen und plötzliche Geräusche dämpft sie weniger.</li>
<li><strong>Akku:</strong> Achte auf die Laufzeit pro Ladung und mit Ladebox, die Angaben gelten meist bei mittlerer Lautstärke.</li>
<li><strong>Telefonieren und Steuerung:</strong> Ein eingebautes Mikrofon ermöglicht Gespräche, Touch- oder Tastensteuerung regelt Musik und Anrufe. Für Videos und Spiele lohnt sich ein Modell mit geringer Verzögerung.</li>
<li><strong>Schweiss und Wasser:</strong> Für Sport ist ein Wasserschutz wie IPX4 sinnvoll, er schützt vor Schweiss und Spritzwasser.</li>
</ul>
<h3>Was bedeutet «True Wireless»?</h3>
<p>True-Wireless-Ohrhörer haben kein Kabel zwischen den beiden Hörern und werden in einer Ladebox aufbewahrt und geladen. Das macht sie klein und bequem, doch sie gehen leichter verloren als Modelle mit Nackenbügel oder Kabel.</p>
<h3>Wie laut darf ich hören?</h3>
<p>Dauerhaft sehr laute Wiedergabe belastet das Gehör. Stelle die Lautstärke so ein, dass du Gespräche in deiner Nähe noch verstehst, und mache Pausen. Dazu passen <a href="/collections/bluetooth-lautsprecher-boxen">Bluetooth-Lautsprecher</a> und <a href="/collections/gaming-kopfhoerer-headsets">Gaming-Headsets</a>.</p>
""")

eintrag("mikrofone-zubehoer", "Mikrofone: USB, Funk & Karaoke kaufen" + MARKE,
        "USB-Kondensatormikrofone, Funkmikrofone und Karaoke-Sets, dazu Ständer. USB oder Funk, Kondensator oder dynamisch? " + GRATIS, """
<h2>Mikrofon kaufen: worauf es ankommt</h2>
<ul>
<li><strong>USB oder Funk:</strong> USB-Mikrofone schliesst du direkt an Computer oder Handy an, zusätzliche Technik brauchst du nicht. Funkmikrofone sind für Bewegung und Bühne gedacht und brauchen einen Empfänger oder ein Anschlussstück am Gerät.</li>
<li><strong>Kondensator oder dynamisch:</strong> Kondensatormikrofone nehmen feine Details auf, auch Raumgeräusche; sie eignen sich für Gesang, Podcast und Streaming in ruhiger Umgebung. Dynamische Mikrofone sind robuster und nehmen weniger Nebengeräusche auf, deshalb sind sie auf Bühne und beim Karaoke verbreitet.</li>
<li><strong>Richtcharakteristik:</strong> Eine Nierencharakteristik nimmt vor allem von vorn auf, das passt für eine einzelne Stimme am Schreibtisch.</li>
<li><strong>Anschluss am Handy:</strong> Je nach Handy ist es USB-C, Lightning oder die 3,5-mm-Klinke. Der Anschluss muss zum Gerät passen, manche Handys brauchen einen Adapter.</li>
<li><strong>Zubehör:</strong> Ständer, Pop-Schutz und Halterungen verbessern Klang und Halt; prüfe auch die Kabellänge.</li>
</ul>
<h3>Welches Mikrofon passt zum Karaoke?</h3>
<p>Kabellose Karaoke-Mikrofone und Sets sind am einfachsten, weil sie ohne Mischpult laufen; ob ein Lautsprecher eingebaut ist, steht beim Artikel. Passende <a href="/collections/bluetooth-lautsprecher-boxen">Lautsprecher</a> und <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörer</a> zum Abhören findest du bei den Nachbarkategorien.</p>
""")

# ───────────────────────── Uhren & Wearables ─────────────────────────
eintrag("smartwatches", "Smartwatches: Bluetooth-Anrufe, GPS & Puls" + MARKE,
        "Smartwatches für Damen und Herren mit Bluetooth-Anrufen, Herzfrequenz und Schlafanalyse, teils mit GPS. " + GRATIS, """
<h2>Smartwatch kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Kompatibilität:</strong> Die Uhr koppelt sich per Bluetooth mit einer App auf dem Handy. Prüfe, ob sie Android, iOS oder beides unterstützt; die Angabe steht auf der Produktseite, soweit der Lieferant sie nennt.</li>
<li><strong>Bluetooth-Anrufe:</strong> Bei Modellen mit Telefonfunktion nimmst du Anrufe über Lautsprecher und Mikrofon der Uhr an. Die Verbindung zum Handy bleibt dafür nötig, sofern keine eigene SIM-Karte vorgesehen ist.</li>
<li><strong>GPS:</strong> Manche Uhren haben ein eigenes GPS-Modul, andere nutzen das GPS des gekoppelten Handys. Wer ohne Handy laufen will, braucht ein Modell mit eigenem GPS.</li>
<li><strong>Display und Armband:</strong> Im Freien zählt die Helligkeit des Displays. Wechselbare Armbänder gibt es bei vielen Modellen; wichtig ist die Breite des Armbands am Gehäuse in Millimetern.</li>
<li><strong>Akku und Laden:</strong> Die Laufzeit hängt stark davon ab, wie oft das Display aktiv ist und ob GPS und Anrufe laufen. Geladen wird meist über ein magnetisches Ladekabel, das zur Uhr passt.</li>
<li><strong>Wasserschutz:</strong> Angaben wie IP67 oder IP68 bedeuten Schutz vor Spritzwasser und kurzem Untertauchen, nicht automatisch Schwimmen oder Duschen.</li>
</ul>
<h3>Wie genau sind Herzfrequenz, Blutsauerstoff und Schlafwerte?</h3>
<p>Smartwatches messen mit optischen Sensoren am Handgelenk. Die Werte eignen sich zur groben Orientierung im Alltag und beim Sport, sie ersetzen kein medizinisches Messgerät und keine ärztliche Untersuchung. Bei Beschwerden wende dich an eine Ärztin oder einen Arzt.</p>
<h3>Was passt dazu?</h3>
<p>Ersatzarmbänder findest du bei den <a href="/collections/uhrenarmbaender-smartwatch">Smartwatch-Armbändern</a>, Ladekabel und Schutzhüllen im <a href="/collections/smartwatch-zubehoer">Smartwatch-Zubehör</a>. Wer es schlanker mag, vergleicht <a href="/collections/fitness-tracker-smartbands">Fitness-Tracker und Smartbands</a>.</p>
""")

eintrag("fitness-tracker-smartbands", "Fitness-Tracker, Smartbands & Smart Rings" + MARKE,
        "Fitness-Tracker, Smartbands und Smart Rings mit Herzfrequenz, Schrittzähler und Schlaf-Tracking. " + GRATIS, """
<h2>Fitness-Tracker, Smartband oder Smart Ring: was passt?</h2>
<ul>
<li><strong>Smartband:</strong> Ein schlankes Armband mit kleinem Display, das Schritte, Puls und Benachrichtigungen zeigt. Es läuft oft länger mit einer Ladung als eine Smartwatch, weil Funktionen und Display schlichter sind.</li>
<li><strong>Smart Ring:</strong> Der Ring sitzt am Finger und misst zum Beispiel Puls und Schlaf. Die richtige Ringgrösse ist wichtig: Miss den Fingerumfang am besten am Abend und vergleiche mit der Grössentabelle auf der Produktseite.</li>
<li><strong>Funktionen:</strong> Schrittzähler, Herzfrequenz, Schlaf-Tracking und Sportmodi sind üblich; manche Modelle zeigen Anrufe an oder steuern Musik. Ein eigenes GPS haben nur einzelne Modelle.</li>
<li><strong>App und Kompatibilität:</strong> Die Daten laufen über eine App auf dem Handy. Prüfe, ob sie für Android, iOS oder beides gedacht ist.</li>
<li><strong>Tragekomfort:</strong> Für die Nacht zählen ein weiches Band und ein flaches Gehäuse, für den Sport ein festes, atmungsaktives Band. Ein Wasserschutz wie IP67 schützt vor Spritzwasser, nicht automatisch beim Schwimmen.</li>
</ul>
<h3>Was sagen die Messwerte aus?</h3>
<p>Die Sensoren liefern Richtwerte für Alltag und Training, ein medizinisches Messgerät sind sie nicht; bei gesundheitlichen Fragen wende dich an eine Ärztin oder einen Arzt. Wer mehr Funktionen will, schaut bei den <a href="/collections/smartwatches">Smartwatches</a> vorbei, passende Bänder gibt es bei den <a href="/collections/uhrenarmbaender-smartwatch">Smartwatch-Armbändern</a>.</p>
""")

eintrag("uhrenarmbaender-smartwatch", "Uhrenarmbänder & Smartwatch-Armbänder" + MARKE,
        "Ersatzarmbänder aus Silikon, Leder, Metall und Nylon für Uhren und Smartwatches. Bandbreite messen, passend wählen. " + GRATIS, """
<h2>Uhrenarmband kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Bandbreite:</strong> Gemessen wird der Abstand zwischen den Bügeln am Uhrengehäuse in Millimetern, üblich sind zum Beispiel 18, 20 und 22 mm. Stimmt die Breite nicht, sitzt das Band nicht sauber.</li>
<li><strong>Befestigung:</strong> Die meisten Armbänder haben Federstege, die du mit einem Federstegwerkzeug wechselst. Manche Smartwatches haben eigene Anschlüsse oder einen Schnellwechsel; dann passen nur Bänder für genau dieses Modell.</li>
<li><strong>Material:</strong> Silikon ist weich und wasserfest, Leder fühlt sich angenehm an und braucht mehr Pflege, Metall und Edelstahl sind robust, aber schwerer, Nylon ist leicht und atmungsaktiv.</li>
<li><strong>Länge:</strong> Miss den Umfang deines Handgelenks und vergleiche ihn mit der Längenangabe des Artikels.</li>
<li><strong>Hautverträglichkeit:</strong> Wer auf Metalle empfindlich reagiert, wählt Silikon oder Textil. Angaben zu Nickelfreiheit stehen nur dort, wo der Lieferant sie macht.</li>
</ul>
<h3>Wie messe ich die Bandbreite?</h3>
<p>Lege ein Lineal zwischen die beiden Bügel, an denen das Band befestigt ist, und lies den Abstand in Millimetern ab. Die passenden Uhren findest du bei den <a href="/collections/smartwatches">Smartwatches</a>, Ladekabel und Hüllen im <a href="/collections/smartwatch-zubehoer">Smartwatch-Zubehör</a>.</p>
""")

# ───────────────────────── Bild, Ton, Raum ─────────────────────────
eintrag("beamer-heimprojektoren", "Mini-Beamer & Heimprojektoren kaufen" + MARKE,
        "Mini-Beamer und Heimprojektoren mit WLAN, HDMI oder Handy-Anschluss. Worauf du bei Helligkeit und Auflösung achtest. " + GRATIS, """
<h2>Mini-Beamer kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Helligkeit:</strong> Die Helligkeit wird in Lumen angegeben. Achte darauf, ob der Wert in ANSI-Lumen genannt ist: Bei einfachen Geräten sind Werte ohne diesen Zusatz nicht vergleichbar und fallen oft höher aus. Im abgedunkelten Raum reichen kleine Werte, bei Tageslicht braucht es deutlich mehr Helligkeit.</li>
<li><strong>Auflösung:</strong> Entscheidend ist die native Auflösung des Geräts. «Unterstützt 1080p» heisst nur, dass das Gerät ein solches Signal annimmt; die Bildschärfe hängt von der tatsächlichen Auflösung ab.</li>
<li><strong>Bildgrösse und Abstand:</strong> Je weiter der Beamer von der Wand steht, desto grösser wird das Bild. Angaben zu Bilddiagonale und Abstand stehen beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Bild einrichten:</strong> Mit Fokus und Trapezkorrektur stellst du das Bild scharf und gleichst eine schräge Ausrichtung aus; ob das automatisch oder von Hand geschieht, unterscheidet sich je nach Modell.</li>
<li><strong>Anschlüsse:</strong> HDMI und USB für Zuspieler, WLAN oder Bildschirmspiegelung fürs Handy. Die Spiegelung funktioniert je nach Handy und Beamer unterschiedlich gut, per Kabel ist die Verbindung meist zuverlässiger.</li>
<li><strong>Ton und Lüfter:</strong> Mini-Beamer haben kleine Lautsprecher und einen hörbaren Lüfter. Für Filmabende lohnen sich externe <a href="/collections/bluetooth-lautsprecher-boxen">Lautsprecher</a>.</li>
</ul>
<h3>Brauche ich eine Leinwand?</h3>
<p>Eine helle, glatte Wand genügt für den Anfang. Eine Leinwand bringt mehr Kontrast und ein gleichmässigeres Bild, besonders bei Tageslicht. Mehr zur Auswahl findest du bei den <a href="/collections/beamer-heimkino">Beamern und Heimkino</a> und bei <a href="/collections/streaming-hdmi-adapter">TV-Boxen und HDMI-Adaptern</a>.</p>
""")

eintrag("luftbefeuchter-raumbefeuchter", "Luftbefeuchter: Ultraschall, USB & Nachtlicht" + MARKE,
        "Luftbefeuchter für Schreibtisch und Zimmer: Ultraschall-Vernebler mit Nachtlicht oder USB. Tank und Pflege. " + GRATIS, """
<h2>Luftbefeuchter kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Funktionsweise:</strong> Die meisten Modelle sind Ultraschall-Vernebler: Eine schwingende Membran macht aus Wasser kühlen Nebel. Solche Geräte arbeiten leise und brauchen wenig Strom.</li>
<li><strong>Tankgrösse:</strong> Kleine Geräte mit rund 300 ml eignen sich für Schreibtisch und Nachttisch, Geräte mit mehreren Litern für grössere Zimmer. Die Laufzeit hängt von Tankinhalt und Nebelstufe ab.</li>
<li><strong>Raumgrösse:</strong> Die Herstellerangabe zur Fläche ist ein Richtwert. Ein kleiner USB-Vernebler befeuchtet nicht ein ganzes Wohnzimmer.</li>
<li><strong>Lautstärke und Licht:</strong> Fürs Schlafzimmer zählen niedrige Geräuschwerte und ein Nachtlicht, das sich ausschalten lässt.</li>
<li><strong>Sicherheit:</strong> Eine Abschaltautomatik bei leerem Tank schützt das Gerät.</li>
<li><strong>Wasser:</strong> Hartes Leitungswasser kann bei Ultraschallgeräten weissen Kalkstaub in die Raumluft bringen. Entkalktes oder gefiltertes Wasser mindert das.</li>
<li><strong>Zubehör:</strong> Ersatzfilter und Ersatzteile passen nur zu dem Gerät, das in der Artikelbezeichnung genannt ist.</li>
</ul>
<h3>Wie pflege ich einen Luftbefeuchter?</h3>
<p>Wechsle das Wasser täglich und leere und trockne den Tank, wenn du das Gerät nicht benutzt. In stehendem Wasser vermehren sich Keime und Kalk setzt sich ab. Reinige Tank und Vernebler regelmässig nach der Anleitung des Geräts.</p>
<h3>Welche Luftfeuchtigkeit ist angenehm?</h3>
<p>Als angenehm gelten meist 40 bis 60 Prozent relative Luftfeuchtigkeit. Ein kleines Hygrometer zeigt dir den Wert; zu feuchte Luft kann Schimmel fördern, deshalb lässt du das Gerät nicht dauerhaft auf hoher Stufe laufen. Duftöle gehören nur in Geräte mit Aroma-Funktion, siehe <a href="/collections/aroma-diffuser-duftlampen">Aroma-Diffusoren</a>.</p>
""")

eintrag("aroma-diffuser-duftlampen", "Aroma-Diffusor & Duftlampen kaufen" + MARKE,
        "Aroma-Diffusoren, Ultraschall-Vernebler und Duftlampen mit Licht und Timer. Tank, Öle und Pflege im Überblick. " + GRATIS, """
<h2>Aroma-Diffusor kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Bauart:</strong> Ultraschall-Diffusoren vernebeln Wasser mit einigen Tropfen Duftöl, Duftlampen erwärmen das Öl. Welche Bauart ein Artikel hat, steht in der Beschreibung.</li>
<li><strong>Tank, Timer, Abschaltung:</strong> Ein grösserer Tank und eine wählbare Laufzeit erleichtern den Alltag, eine Abschaltautomatik bei leerem Tank schützt das Gerät.</li>
<li><strong>Licht und Lautstärke:</strong> Viele Modelle haben ein Stimmungslicht, das sich dimmen oder ausschalten lässt. Fürs Schlafzimmer ist ein leiser Betrieb wichtig.</li>
<li><strong>Öle:</strong> Verwende nur Öle und Mengen, die laut Anleitung für dein Gerät gedacht sind. Zu viel Öl oder ungeeignete Öle können Kunststoff und Membran angreifen.</li>
<li><strong>Kinder und Tiere:</strong> Ätherische Öle sind für Kleinkinder und Haustiere, besonders Katzen, nicht unbedenklich. Stelle den Diffusor ausser Reichweite, lüfte regelmässig und frage im Zweifel bei der Tierärztin oder beim Kinderarzt nach.</li>
<li><strong>Pflege:</strong> Leere den Tank nach dem Gebrauch, wische ihn trocken und entkalke ihn nach der Anleitung.</li>
</ul>
<h3>Ist ein Aroma-Diffusor dasselbe wie ein Luftbefeuchter?</h3>
<p>Nicht ganz. Beide vernebeln Wasser, ein Diffusor ist aber für Duftöle gedacht und hat meist einen kleinen Tank. Ein <a href="/collections/luftbefeuchter-raumbefeuchter">Luftbefeuchter</a> bringt mehr Wasser in die Raumluft und hat keine Aroma-Funktion, wenn sie nicht ausdrücklich genannt ist. Mischgeräte «mit Befeuchter» gibt es ebenfalls; die Beschreibung des Artikels nennt, was sie können.</p>
""")

# ───────────────────────── Küche ─────────────────────────
eintrag("kuechengeraete-alle", "Küchengeräte: Mixer, Fritteuse, Toaster & mehr" + MARKE,
        "Küchengeräte im Überblick: Mixer, Entsafter, Heissluftfritteusen, Reiskocher, Toaster und Waffeleisen. " + GRATIS, """
<h2>Küchengeräte im Überblick</h2>
<ul>
<li><a href="/collections/mixer-entsafter-zerkleinerer">Mixer, Entsafter &amp; Zerkleinerer</a>: für Smoothies, Saft, Teig und Hackfleisch.</li>
<li><a href="/collections/wasserkocher-kaffeemaschinen">Wasserkocher &amp; Kaffeemaschinen</a>: Heisswasser, Filterkaffee und Mühlen.</li>
<li><a href="/collections/fritteusen-kochfelder-oefen">Fritteusen, Kochfelder &amp; Öfen</a>: Heissluftfritteusen, Induktionskochfelder und Tischherde.</li>
<li><a href="/collections/reiskocher-dampfgarer">Reiskocher &amp; Dampfgarer</a>: dazu Eierkocher und elektrische Kochtöpfe.</li>
<li><a href="/collections/waffeleisen-sandwichmaker-toaster">Waffeleisen, Sandwichmaker &amp; Toaster</a>: fürs Frühstück und für Snacks.</li>
<li><a href="/collections/nudel-eis-snackmaschinen">Nudel-, Eis- &amp; Snackmaschinen</a>: Pasta, Eis, Popcorn und Zuckerwatte.</li>
<li><a href="/collections/kuechengeraete-weitere">Weitere Küchengeräte</a> und <a href="/collections/kuechengeraete-zubehoer">Zubehör für Küchengeräte</a>.</li>
</ul>
<h3>Worauf du bei Küchengeräten achten kannst</h3>
<ul>
<li><strong>Leistung und Fassungsvermögen:</strong> Watt und Liter stehen beim Artikel, soweit der Lieferant sie nennt. Davon hängt ab, für wie viele Personen ein Gerät reicht.</li>
<li><strong>Material:</strong> Teile mit Lebensmittelkontakt bestehen häufig aus Edelstahl, Glas oder Kunststoff. Es zählt die Materialangabe der Produktseite.</li>
<li><strong>Reinigung:</strong> Abnehmbare Teile sind einfacher zu putzen. Ob sie spülmaschinenfest sind, steht nur dort, wo der Lieferant es angibt.</li>
<li><strong>Strom und Stecker:</strong> Die Steckerform nennt die Produktseite; Schweizer Steckdosen nehmen den Euro-Flachstecker (Typ C).</li>
<li><strong>Sicherheit:</strong> Lies vor dem ersten Einsatz die Anleitung und stelle Geräte mit Heizelement auf eine ebene, hitzefeste Fläche.</li>
</ul>
""")

eintrag("mixer-entsafter-zerkleinerer", "Mixer, Entsafter & Zerkleinerer kaufen" + MARKE,
        "Standmixer, Stabmixer, tragbare Entsafter, Zerkleinerer und Fleischwölfe. Netz oder Akku, Leistung und Pflege. " + GRATIS, """
<h2>Mixer, Entsafter und Zerkleinerer: worauf es ankommt</h2>
<ul>
<li><strong>Netz oder Akku:</strong> Tragbare Mixer und Entsafter mit USB-Ladefunktion sind klein und für unterwegs gedacht. Mit weniger Leistung als Geräte mit Netzstecker eignen sie sich vor allem für weiche Zutaten und kleine Mengen.</li>
<li><strong>Leistung und Fassung:</strong> Mehr Watt bedeuten mehr Kraft für Eis oder harte Zutaten. Die Becher- oder Behältergrösse bestimmt, wie viel du auf einmal zubereitest.</li>
<li><strong>Klingen und Sicherheit:</strong> Schalte das Gerät nur mit aufgesetztem Deckel oder Aufsatz ein und fasse die Klingen beim Reinigen vorsichtig an. Ziehe vorher den Stecker oder schalte das Gerät aus.</li>
<li><strong>Entsafter und Aufsätze:</strong> Zitruspressen-Aufsätze passen nur zu bestimmten Küchenmaschinen; die Beschreibung des Artikels nennt, zu welchen.</li>
<li><strong>Fleischwolf:</strong> Teile aus Edelstahl lassen sich gut reinigen. Zerlege den Wolf nach dem Gebrauch sofort und wasche alle Teile, die mit rohem Fleisch in Berührung kamen.</li>
</ul>
<h3>Kann ich heisse Flüssigkeiten in einen tragbaren Mixer füllen?</h3>
<p>Davon raten Hersteller bei tragbaren, geschlossenen Mixbechern in der Regel ab: Heisse Flüssigkeiten erzeugen Druck, der den Deckel lösen kann. Verwende kalte oder lauwarme Zutaten und lies die Anleitung. Mehr zum Thema findest du bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a>.</p>
""")

eintrag("fritteusen-kochfelder-oefen", "Fritteusen, Heissluftfritteusen & Kochfelder" + MARKE,
        "Heissluftfritteusen, Fritteusen, Induktionskochfelder und Tischherde für Küche und Arbeitsplatte. " + GRATIS, """
<h2>Fritteuse, Heissluftfritteuse und Kochfeld: worauf es ankommt</h2>
<ul>
<li><strong>Fassungsvermögen:</strong> Heissluftfritteusen werden in Litern angegeben. Kleine Modelle bis etwa 3 Liter passen für ein bis zwei Personen, für Familien sind Geräte ab etwa 5 Liter praktischer.</li>
<li><strong>Heissluft oder Öl:</strong> Heissluftfritteusen garen mit heisser, bewegter Luft und brauchen wenig oder kein Öl. Fritteusen mit Öl brauchen mehr Öl und mehr Aufsicht.</li>
<li><strong>Leistung und Temperatur:</strong> Mehr Watt heizen schneller auf. Eine einstellbare Temperatur und ein Timer erleichtern das Garen; bei Ölfritteusen ist eine Temperaturkontrolle wichtig.</li>
<li><strong>Reinigung:</strong> Abnehmbare Körbe und eine Antihaftbeschichtung erleichtern das Putzen. Scharfe Reiniger und harte Schwämme schaden der Beschichtung.</li>
<li><strong>Induktionskochfeld:</strong> Es funktioniert nur mit Töpfen und Pfannen mit magnetischem Boden. Halte einen Magneten an den Boden, um dein Geschirr zu testen.</li>
<li><strong>Sicherheit:</strong> Stelle das Gerät auf eine ebene, hitzefeste Fläche, lass Abstand zur Wand und lass heisses Öl nie unbeaufsichtigt. Giesse kein Wasser in heisses Öl.</li>
</ul>
<h3>Was kann ich in einer Heissluftfritteuse zubereiten?</h3>
<p>Pommes, Gemüse, Poulet, aufgewärmte Reste und vieles mehr; die Zeiten und Temperaturen stehen in der Anleitung des Geräts. Weitere Geräte für die Küche findest du bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a>.</p>
""")

eintrag("reiskocher-dampfgarer", "Reiskocher, Dampfgarer & Eierkocher" + MARKE,
        "Reiskocher, Dampfgarer, Eierkocher und elektrische Kochtöpfe für Reis, Eintöpfe, Eier und Dampfgaren. " + GRATIS, """
<h2>Reiskocher, Dampfgarer und Eierkocher: worauf es ankommt</h2>
<ul>
<li><strong>Fassungsvermögen:</strong> Reiskocher geben das Volumen in Litern oder in Tassen an. Für ein bis zwei Personen genügen kleine Modelle, für Familien lohnt sich ein grösserer Topf. Bei Eierkochern zählt die Zahl der Eier, die gleichzeitig Platz haben.</li>
<li><strong>Funktionen:</strong> Warmhalten, Timer und Abschaltautomatik machen den Alltag einfacher. Multifunktionstöpfe schmoren oder dämpfen; welche Programme ein Gerät hat, steht beim Artikel.</li>
<li><strong>Topf und Einsatz:</strong> Antihaftbeschichtete Töpfe sind leicht zu reinigen, vertragen aber keine Metalllöffel. Dämpfeinsätze nehmen Gemüse oder Fisch auf.</li>
<li><strong>Mikrowellen-Eierkocher:</strong> Diese Modelle brauchen keinen eigenen Strom, sondern laufen in der Mikrowelle. Stelle Leistung und Zeit nach der Anleitung ein, damit die Eier nicht platzen.</li>
<li><strong>Sicherheit:</strong> Heisser Dampf kann verbrühen. Öffne den Deckel vorsichtig, stelle das Gerät auf eine ebene, hitzefeste Fläche und beachte die Füllmarkierung.</li>
</ul>
<h3>Was kann ich sonst noch kochen?</h3>
<p>Je nach Modell auch Suppe, Eintopf oder Porridge; die Programme nennt die Beschreibung des Artikels. Mehr Auswahl bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a>.</p>
""")

eintrag("waffeleisen-sandwichmaker-toaster", "Waffeleisen, Sandwichmaker & Toaster" + MARKE,
        "Waffeleisen, Sandwichmaker, Toaster und Pancake-Maker fürs Frühstück und für Snacks. Platten, Leistung und Pflege. " + GRATIS, """
<h2>Waffeleisen, Sandwichmaker und Toaster: worauf es ankommt</h2>
<ul>
<li><strong>Platten:</strong> Antihaftbeschichtete Platten lösen Teig und Käse leichter. Manche Geräte haben Wechselplatten für Waffeln, Sandwiches oder Pancakes; ob sie dabei sind, steht beim Artikel.</li>
<li><strong>Leistung und Temperatur:</strong> Mehr Watt heizen schneller auf, eine Kontrollleuchte zeigt, wann das Gerät bereit ist. Eine Temperaturregelung hilft, Waffeln gleichmässig zu bräunen.</li>
<li><strong>Gusseisen:</strong> Gusseisen-Waffeleisen speichern Wärme gut, sind aber schwer. Pflege sie nach der Anleitung, meist nicht in der Spülmaschine und nach dem Waschen sofort getrocknet, damit nichts rostet.</li>
<li><strong>Platzbedarf:</strong> Prüfe Masse und Gewicht; ein Gerät, das sich aufrecht verstauen lässt, spart Platz im Schrank.</li>
<li><strong>Sicherheit:</strong> Die Platten werden sehr heiss. Lass das Gerät nach dem Gebrauch abkühlen, bevor du es reinigst, und nimm nur Holz- oder Silikonwerkzeug, damit die Beschichtung heil bleibt.</li>
</ul>
<h3>Wie reinige ich ein Waffeleisen?</h3>
<p>Ziehe den Stecker, lass die Platten abkühlen und wische sie mit einem feuchten Tuch ab. Verwende keine Metallbürsten und keine scharfen Reiniger, damit die Antihaftbeschichtung bleibt. Mehr Auswahl bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a>.</p>
""")

eintrag("nudel-eis-snackmaschinen", "Nudel-, Eis- & Snackmaschinen kaufen" + MARKE,
        "Nudelmaschinen, Eismaschinen, Brotbackautomaten, Popcorn- und Zuckerwattemaschinen für zu Hause. " + GRATIS, """
<h2>Nudel-, Eis- und Snackmaschinen: worauf es ankommt</h2>
<ul>
<li><strong>Nudelmaschinen:</strong> Manuelle Maschinen rollen den Teig aus und schneiden ihn in Streifen, elektrische Nudelbereiter übernehmen auch das Kneten. Teigdicke und Aufsätze nennt der Artikel. Reinige manuelle Maschinen trocken mit einer Bürste, nicht unter Wasser.</li>
<li><strong>Eismaschinen:</strong> Viele einfache Modelle brauchen einen Behälter, der vorher mehrere Stunden im Gefrierfach kühlen muss; das gilt auch für Platten bei Eisrollen. Plane die Zeit ein. Handkurbel-Modelle laufen ohne Strom.</li>
<li><strong>Brotbackautomat und Pizzamaschine:</strong> Programme, Gärfunktion und Füllmenge bestimmen, was du backen kannst.</li>
<li><strong>Popcorn und Zuckerwatte:</strong> Für Popcorn brauchst du Mais zum Poppen, für Zuckerwatte feinen Zucker. Verwende nur, was die Anleitung des Geräts erlaubt.</li>
<li><strong>Lebensmittelkontakt:</strong> Achte auf die Materialangabe der Teile, die mit Lebensmitteln in Berührung kommen.</li>
</ul>
<h3>Wo finde ich weitere Geräte?</h3>
<p>Weitere Geräte für Küche und Frühstück findest du bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a> und bei den <a href="/collections/waffeleisen-sandwichmaker-toaster">Waffeleisen und Toastern</a>.</p>
""")

eintrag("staubsauger-zubehoer", "Staubsauger, Saugroboter & Zubehör" + MARKE,
        "Saugroboter mit und ohne Wischfunktion, Akku-Handstaubsauger, Fensterputzroboter und Aufsätze. " + GRATIS, """
<h2>Staubsauger und Saugroboter: worauf es ankommt</h2>
<ul>
<li><strong>Saugroboter oder Handstaubsauger:</strong> Saugroboter nehmen dir das tägliche Saugen auf glatten Böden und niedrigen Teppichen ab. Für Ecken, Treppen und Polster bleibt ein Handstaubsauger praktisch.</li>
<li><strong>Akku und Laufzeit:</strong> Die Laufzeit hängt von der Saugstufe ab. Viele Saugroboter fahren bei leerem Akku selbständig zur Ladestation zurück, Akku-Handstaubsauger schalten sich ab.</li>
<li><strong>Saugkraft:</strong> Die Angabe in Pascal (Pa) lässt sich zwischen Geräten nur bedingt vergleichen; Bürstenform, Filter und Bodenart zählen mit.</li>
<li><strong>Wischfunktion:</strong> Saug- und Wischroboter ziehen ein feuchtes Tuch mit. Das hält glatte Böden sauber, ersetzt bei starker Verschmutzung aber kein gründliches Wischen.</li>
<li><strong>Behälter und Filter:</strong> Ein grösserer Staubbehälter wird seltener geleert. Filter müssen je nach Nutzung gereinigt oder ersetzt werden.</li>
<li><strong>Zubehör:</strong> Aufsätze und Bürsten passen nur, wenn der Anschlussdurchmesser stimmt; häufig sind es 32 oder 35 mm.</li>
</ul>
<h3>Wie bereite ich den Boden für einen Saugroboter vor?</h3>
<p>Räume Kabel, Socken und lose Teile weg und schliesse Türen zu Bereichen, die der Roboter meiden soll. Hohe Schwellen und dicke Teppiche überwinden nicht alle Modelle. Setze einen Fensterputzroboter nur mit befestigter Sicherungsleine ein, sofern das Modell eine hat. Weitere Geräte findest du bei den <a href="/collections/haushaltsgeraete">Haushaltsgeräten</a>.</p>
""", kopf_alt="<p>Staubsauger &amp; Zubehör aus unserem Sortiment.</p>",
        kopf_neu="<p>Staubsauger, Saugroboter mit und ohne Wischfunktion, Akku-Handstaubsauger, Fensterputzroboter und Aufsätze für die Reinigung.</p>")

eintrag("waesche-buegeln-fusselentferner", "Wäschepflege: Dampfglätter, Wäschekörbe & mehr" + MARKE,
        "Dampfglätter, Reisebügeleisen, Fusselentferner, Wäschekörbe und Wäscheständer für die Wäschepflege. " + GRATIS, """
<h2>Wäschepflege: Dampfglätter, Reisebügeleisen und Co.</h2>
<ul>
<li><strong>Dampfglätter und Reisebügeleisen:</strong> Handliche Geräte glätten Hemden und Blusen schnell und brauchen weniger Platz als ein Bügelbrett. Beachte das Pflegeetikett im Kleidungsstück: Empfindliche Stoffe wie Seide oder Kunstfasern vertragen nicht jede Temperatur.</li>
<li><strong>Wassertank und Aufheizzeit:</strong> Ein grösserer Tank dampft länger, ein kleiner Tank ist leichter. Die Aufheizzeit steht beim Artikel, soweit der Lieferant sie nennt. Bei hartem Leitungswasser hilft entkalktes Wasser gegen Kalkflecken.</li>
<li><strong>Fusselentferner:</strong> Elektrische Modelle schneiden Knötchen vom Stoff. Prüfe Akku oder USB-Ladung, Auffangbehälter und Klingenschutz und gehe bei zarten Strickstoffen vorsichtig vor.</li>
<li><strong>Faltbare Waschmaschine und Wäschetrockner:</strong> Kleine, faltbare Geräte für wenig Wäsche, auf Reisen oder beim Camping. Prüfe Fassungsvermögen und Stromversorgung; sie ersetzen keine Haushaltsmaschine.</li>
<li><strong>Wäsche aufbewahren:</strong> Wäschekörbe, Wäschesäcke und Leinen gibt es in verschiedenen Materialien; Masse und Tragkraft stehen beim Artikel.</li>
</ul>
""")

# ───────────────────────── Sicherheit, Drohnen, Tracker ─────────────────────────
eintrag("kameradrohnen-quadrocopter", "Drohnen mit Kamera kaufen: Mini, faltbar, FPV" + MARKE,
        "Drohnen mit Kamera: faltbare Mini-Drohnen, Quadrocopter und FPV-Modelle. Worauf du bei Flugzeit und Kamera achtest. " + GRATIS, """
<h2>Drohne kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Einstieg:</strong> Mini-Drohnen sind leicht zu fliegen und verzeihen Fehler. Modelle mit Höhenhaltung und Rotorschutz eignen sich für Anfänger. Übe zuerst im Freien bei Windstille.</li>
<li><strong>Kamera:</strong> Die Auflösung ist nur ein Teil der Bildqualität, Bildstabilisierung, Sensor und Licht zählen mit. Prüfe, ob das Bild live aufs Handy oder auf den Bildschirm der Fernsteuerung kommt.</li>
<li><strong>Flugzeit:</strong> Ein Akku reicht bei kleinen Drohnen oft nur für wenige Minuten. Wer länger fliegen will, plant einen Ersatzakku ein.</li>
<li><strong>Steuerung:</strong> Mit Handy-App oder Fernsteuerung, teils mit Bildschirm. Die Reichweite im Datenblatt gilt unter besten Bedingungen.</li>
<li><strong>Faltbar und Hinderniserkennung:</strong> Faltbare Modelle passen in die Tasche. Hindernissensoren helfen, ersetzen aber nicht den Sichtkontakt zur Drohne.</li>
</ul>
<h3>Was gilt in der Schweiz?</h3>
<p>Für Drohnen mit Kamera gelten Registrierungs- und Betriebsregeln des Bundesamts für Zivilluftfahrt (BAZL). Dazu kommen Flugverbotszonen, zum Beispiel rund um Flughäfen, Abstände zu Menschen und der Schutz der Privatsphäre. Informiere dich vor dem ersten Flug auf der Webseite des BAZL über die aktuell gültigen Regeln. Ersatzakkus und Rotoren findest du bei <a href="/collections/drohnen-zubehoer-fpv">Drohnen-Zubehör und FPV</a>.</p>
""")

eintrag("ueberwachungskameras", "Überwachungskameras: WLAN, Nachtsicht, Akku" + MARKE,
        "Überwachungs- und Heimkameras für Innen und Aussen: WLAN, Nachtsicht, Bewegungserkennung, Solar- und Akkubetrieb. " + GRATIS, """
<h2>Überwachungskamera kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Strom:</strong> Kameras mit Netzteil laufen dauerhaft. Akku- und Solarmodelle lassen sich flexibel montieren, brauchen aber Aufladung oder genügend Sonne.</li>
<li><strong>WLAN:</strong> Viele WLAN-Kameras funken nur im 2,4-GHz-Band. Prüfe, ob dein Router dieses Band anbietet und ob die Kamera am vorgesehenen Ort noch guten Empfang hat.</li>
<li><strong>Bild und Nachtsicht:</strong> Auflösung, zum Beispiel 1080p oder 2K, und Nachtsicht bestimmen, was bei Dunkelheit erkennbar ist.</li>
<li><strong>Speicher:</strong> Aufnahmen werden je nach Modell auf einer microSD-Karte oder in einem Cloud-Konto gespeichert. Ob Cloud-Speicher kostet, entscheidet der Anbieter der Kamera-App; prüfe das vor dem Kauf in der App.</li>
<li><strong>Funktionen:</strong> Bewegungserkennung mit Benachrichtigung, Schwenk-Neige-Funktion, Gegensprechfunktion und Auto-Tracking.</li>
<li><strong>Attrappen:</strong> Kamera-Attrappen nehmen nichts auf und dienen nur der Abschreckung.</li>
</ul>
<h3>Was ist beim Datenschutz zu beachten?</h3>
<p>Richte die Kamera nur auf dein eigenes Grundstück oder deine Wohnung. Nachbarn, Passanten und den öffentlichen Raum solltest du nicht filmen, und Besucher sollten über die Kamera informiert sein, etwa mit einem Hinweisschild. Dazu passen <a href="/collections/tuerklingeln-tuerspione">Türklingeln und Türspione</a> sowie <a href="/collections/alarm-sensoren-melder">Alarm und Sensoren</a>.</p>
""")

eintrag("gps-tracker-ortung", "GPS-Tracker & Anti-Verlust-Tracker kaufen" + MARKE,
        "Bluetooth-Anti-Verlust-Tracker, Fahrzeug-Tracker und GPS-Ortungsgeräte für Schlüssel, Auto und Haustiere. " + GRATIS, """
<h2>GPS-Tracker oder Anti-Verlust-Tracker: was ist der Unterschied?</h2>
<ul>
<li><strong>Bluetooth-Tracker:</strong> Diese Tracker melden sich nur in Bluetooth-Reichweite beim Handy, meist einige Meter, und lassen einen Ton erklingen. Ausserhalb der Reichweite hilft nur ein Netz anderer Geräte, falls Gerät und App es unterstützen.</li>
<li><strong>GPS-Tracker mit SIM:</strong> Diese Modelle bestimmen den Standort per Satellit und senden ihn über Mobilfunk an die App. Dafür braucht es meist eine SIM-Karte mit Datentarif. Ob eine SIM nötig ist, steht beim Artikel, soweit der Lieferant es nennt.</li>
<li><strong>Mobilfunknetz:</strong> Prüfe, welche Mobilfunkstandards das Gerät nutzt. Ältere Netze wie 2G sind in der Schweiz weitgehend abgeschaltet.</li>
<li><strong>Akku:</strong> Je öfter ein Tracker den Standort meldet, desto früher ist der Akku leer.</li>
<li><strong>Einsatz:</strong> Für Fahrzeug, Haustier, Gepäck oder Schlüssel zählen Befestigung (Halsband, Magnet, Anhänger), Grösse und Wasserschutz.</li>
</ul>
<h3>Was ist beim Orten von Personen zu beachten?</h3>
<p>Orte nur Dinge, die dir gehören, und Personen nur mit deren Wissen und Einverständnis. Das heimliche Orten erwachsener Personen ist in der Regel unzulässig; Kinder sollten altersgerecht informiert werden. Weitere Sicherheitsartikel findest du bei <a href="/collections/ueberwachungskameras">Überwachungskameras</a> und <a href="/collections/alarm-sensoren-melder">Alarm und Sensoren</a>.</p>
""")

# ───────────────────────── Hub ─────────────────────────
eintrag("elektronik-technik", None,
        "Elektronik online kaufen: Powerbanks, Kopfhörer, Smartwatches, Drohnen, Beamer und mehr. Kompatibilität prüfen. " + GRATIS, """
<h2>Elektronik im Überblick</h2>
<ul>
<li><a href="/collections/handy-zubehoer">Handy &amp; Laden</a>: Powerbanks, Ladegeräte, kabelloses Laden, Kabel und Halter.</li>
<li><a href="/collections/kopfhoerer-audio">Kopfhörer &amp; Audio</a>: Kopfhörer, Ohrhörer, Bluetooth-Lautsprecher und Mikrofone.</li>
<li><a href="/collections/smartwatches-wearables">Smartwatches &amp; Wearables</a>: Smartwatches, Fitness-Tracker und Armbänder.</li>
<li><a href="/collections/drohnen-kameras">Kamera, Foto &amp; Drohnen</a>: Drohnen, Action-Kameras und Foto-Zubehör.</li>
<li><a href="/collections/beamer-heimkino">TV, Beamer &amp; Streaming</a>: Mini-Beamer, Heimkino und HDMI-Adapter.</li>
<li><a href="/collections/gaming">Gaming &amp; VR</a>: Gamepads, Konsolen-Zubehör und VR-Brillen.</li>
<li><a href="/collections/pc-homeoffice">PC &amp; Computer</a>: Tastaturen, Mäuse, USB-Sticks, SSD und USB-Hubs.</li>
<li><a href="/collections/ueberwachungskameras">Sicherheit &amp; Überwachung</a>: Kameras, Türklingeln, Alarm und GPS-Tracker.</li>
<li><a href="/collections/solar-energie">Strom, Batterien &amp; Solar</a>: Batterien, Akku-Ladegeräte und Solar-Ladegeräte.</li>
<li><a href="/collections/smart-home-gadgets">Smart Home &amp; smarte Gadgets</a>.</li>
<li><a href="/collections/elektronik-nach-anschluss">Elektronik nach Anschluss</a>: Bluetooth, WLAN, USB-C, HDMI und AUX.</li>
</ul>
<h3>Kompatibilität prüfen</h3>
<p>Elektronik ist nur dann praktisch, wenn Anschluss, Stecker und Gerät zusammenpassen. Prüfe vor dem Kauf den Anschluss am Gerät, zum Beispiel USB-C, HDMI oder die 3,5-mm-Klinke, die Steckerform und die genannten kompatiblen Geräte. Schweizer Steckdosen nehmen den Euro-Flachstecker (Typ C). Wo der Lieferant eine Angabe nicht macht, schreiben wir sie auch nicht dazu; auf der Produktseite steht, was bekannt ist.</p>
""")


# ───────────────────────── Batch 2 (PC, Speicher, Strom, Sicherheit, Kamera) ─────────────────────────
eintrag("tastaturen", "Tastaturen: mechanisch, Bluetooth & Sets" + MARKE,
        "Tastaturen für Computer, Laptop und Tablet: mechanisch, kabellos, mit Beleuchtung oder als Set mit Maus. " + GRATIS, """
<h2>Tastatur kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Mechanisch oder Membran:</strong> Mechanische Tastaturen haben pro Taste einen eigenen Schalter und fühlen sich präziser an, sie sind meist lauter und schwerer. Membran- und Silikon-Tastaturen sind leise und leicht.</li>
<li><strong>Schaltertyp:</strong> Bei mechanischen Modellen unterscheidet man lineare Schalter (gleichmässig, oft «rot» genannt), taktile Schalter (spürbarer Druckpunkt, oft «braun») und klickende Schalter (hörbarer Klick, oft «blau»). Hot-Swap-Modelle erlauben den Schalterwechsel ohne Löten.</li>
<li><strong>Grösse und Layout:</strong> Kompakte Tastaturen mit 87 oder weniger Tasten sparen Platz, lassen aber oft den Ziffernblock weg. Beschriftung und Layout, zum Beispiel QWERTZ oder QWERTY, nennt der Artikel, soweit der Lieferant sie angibt.</li>
<li><strong>Verbindung:</strong> Per Kabel gibt es keine Verzögerung und keinen Akku. Bluetooth verbindet sich ohne Empfänger mit Tablet und Laptop, 2,4-GHz-Funk braucht einen USB-Empfänger und ist meist stabil. Manche Modelle merken sich mehrere Geräte.</li>
<li><strong>Beleuchtung und Akku:</strong> Hintergrundbeleuchtung verkürzt die Akkulaufzeit, lässt sich aber bei vielen Modellen dimmen oder abschalten.</li>
</ul>
<h3>Tastatur-Maus-Set oder einzeln?</h3>
<p>Sets sind praktisch fürs Büro, weil beide Geräte über einen Empfänger laufen. Wer viel schreibt oder spielt, wählt Tastatur und <a href="/collections/computer-maeuse">Maus</a> besser einzeln. Für Tablets gibt es Bluetooth-Tastaturen mit Halterung. Mehr zum Arbeitsplatz bei <a href="/collections/pc-homeoffice">PC &amp; Homeoffice</a>.</p>
""")

eintrag("computer-maeuse", "Computer-Mäuse: kabellos, Gaming & Bluetooth" + MARKE,
        "Kabellose und kabelgebundene Mäuse für Büro, Laptop und Gaming: Bluetooth, Funk, Vertikalmäuse und Trackball. " + GRATIS, """
<h2>Computer-Maus kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Verbindung:</strong> Kabelmäuse brauchen keinen Akku und reagieren ohne Verzögerung. Funkmäuse nutzen einen USB-Empfänger, Bluetooth-Mäuse verbinden sich ohne Empfänger mit Laptop und Tablet. Manche Modelle bieten mehrere Verbindungsarten.</li>
<li><strong>DPI:</strong> Der DPI-Wert beschreibt die Empfindlichkeit des Sensors. Höher ist nicht automatisch besser; praktisch sind einstellbare Stufen, damit du die Geschwindigkeit an Bildschirm und Aufgabe anpasst.</li>
<li><strong>Form und Grösse:</strong> Die Maus muss gut in der Hand liegen. Vertikalmäuse halten die Hand in einer seitlichen Haltung, Trackball-Mäuse bleiben beim Bedienen an Ort und Stelle und brauchen weniger Platz.</li>
<li><strong>Tasten:</strong> Für das Büro reichen wenige Tasten, Gaming-Mäuse haben Zusatztasten zum Belegen. Leise Modelle verzichten auf lautes Klicken.</li>
<li><strong>Akku oder Batterie:</strong> Wiederaufladbare Mäuse laden per USB, andere laufen mit Batterien. Beleuchtung verkürzt die Laufzeit.</li>
</ul>
<h3>Welche Maus passt zu welchem Einsatz?</h3>
<p>Fürs Büro genügt eine leise Bluetooth- oder Funkmaus. Wer spielt, achtet auf einen präzisen Sensor und eine geringe Verzögerung, deshalb sind Kabelmodelle und Funkmodelle mit 2,4 GHz verbreitet. Passende Geräte findest du bei den <a href="/collections/tastaturen">Tastaturen</a> und bei <a href="/collections/pc-homeoffice">PC &amp; Homeoffice</a>.</p>
""")

eintrag("usb-flash-sticks", "USB-Sticks: Mini, Metall, USB 3.0 & Dual" + MARKE,
        "USB-Sticks für Smartphone und Computer: Mini-Sticks, Metall und Holz, USB 3.0 und Dual-Stecker. Worauf du achtest. " + GRATIS, """
<h2>USB-Stick kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Speicherplatz:</strong> Fotos und Dokumente brauchen wenig, Videos und grosse Sicherungen deutlich mehr. Die Angabe in Gigabyte (GB) steht beim Artikel; am Computer erscheint der Wert etwas tiefer als die Herstellerangabe.</li>
<li><strong>Geschwindigkeit:</strong> USB 3.0 und neuer überträgt deutlich schneller als USB 2.0, wenn auch der Anschluss am Gerät mitspielt. Die Geschwindigkeit steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Anschluss:</strong> USB-A passt an die meisten Computer. Sticks mit USB-C-, Micro-USB- oder zwei Steckern lassen sich auch am Smartphone nutzen, sofern das Handy OTG unterstützt.</li>
<li><strong>Dateisystem:</strong> FAT32 speichert nur Dateien bis 4 GB, für grössere Videos ist exFAT oder NTFS nötig. Formatiere den Stick bei Bedarf am Computer.</li>
<li><strong>Bauform und Extras:</strong> Mini-Sticks bleiben im Anschluss stecken, Gehäuse aus Metall sind robust, Holz und Motive dekorativ. Modelle mit Fingerabdrucksensor oder Verschlüsselung brauchen oft zusätzliche Software; die Anforderungen nennt die Produktseite.</li>
</ul>
<h3>Ist ein USB-Stick ein sicheres Backup?</h3>
<p>Nicht allein: Sticks gehen verloren oder fallen aus. Speichere wichtige Daten zusätzlich auf einer <a href="/collections/ssd-festplatten">externen Festplatte oder SSD</a>. Wirf den Stick am Computer über «Sicher entfernen» aus, sonst können Daten verloren gehen. Für Kameras und Handys gibt es <a href="/collections/speicherkarten-kartenleser">Speicherkarten und Kartenleser</a>.</p>
""")

eintrag("ssd-festplatten", "SSD & externe Festplatten: M.2, USB 3.0" + MARKE,
        "SSD und Festplatten für Notebook, PC und Smartphone: extern, mobil oder M.2. SATA oder NVMe? Kaufberatung. " + GRATIS, """
<h2>SSD und Festplatte kaufen: worauf es ankommt</h2>
<ul>
<li><strong>SSD oder HDD:</strong> SSDs haben keine beweglichen Teile, sind schneller und unempfindlicher gegen Stösse. Klassische Festplatten (HDD) bieten meist mehr Speicherplatz fürs gleiche Geld, reagieren aber empfindlich auf Erschütterungen.</li>
<li><strong>Intern oder extern:</strong> Externe SSDs und Festplatten schliesst du per USB an und nutzt sie an mehreren Geräten. Interne Laufwerke wie M.2-SSDs sitzen im Laptop oder PC.</li>
<li><strong>M.2 ist nur die Bauform:</strong> M.2-Laufwerke gibt es mit SATA- und mit NVMe-Schnittstelle. Der Steckplatz im Gerät muss zur Schnittstelle und zur Länge des Laufwerks passen; prüfe die Angaben deines Laptops oder Mainboards.</li>
<li><strong>Anschluss und Tempo:</strong> Bei externen Laufwerken bestimmen die USB-Version von Laufwerk, Kabel und Anschluss gemeinsam das Tempo. Ein schnelles Laufwerk an einem langsamen Anschluss bleibt langsam.</li>
<li><strong>Kapazität:</strong> Der angezeigte Speicherplatz liegt am Computer etwas unter der Herstellerangabe.</li>
</ul>
<h3>Wie sichere ich meine Daten richtig?</h3>
<p>Kein Laufwerk hält ewig, deshalb gehören wichtige Daten an mindestens zwei Orte. Für kleine Datenmengen und den Transport reichen <a href="/collections/usb-flash-sticks">USB-Sticks</a>, für Kameras und Handys <a href="/collections/speicherkarten-kartenleser">Speicherkarten</a>. Trenne externe Laufwerke immer über «Sicher entfernen».</p>
""")

eintrag("speicherkarten-kartenleser", "Speicherkarten & Kartenleser: microSD, USB-C" + MARKE,
        "microSD-Speicherkarten und Kartenleser mit USB-A, USB-C oder Micro-USB für Handy, Kamera und Recorder. " + GRATIS, """
<h2>Speicherkarte und Kartenleser: worauf es ankommt</h2>
<ul>
<li><strong>Kartentyp:</strong> Handys und viele Kameras nutzen microSD-Karten (auch TF-Karten genannt), andere Kameras und Recorder SD-Karten in Normalgrösse. Ein Adapter macht aus einer microSD-Karte eine SD-Karte.</li>
<li><strong>Kapazitätsklassen:</strong> SDHC-Karten fassen bis 32 GB, SDXC-Karten mehr. Dein Gerät muss die jeweilige Klasse unterstützen; das steht in dessen Anleitung.</li>
<li><strong>Geschwindigkeit:</strong> Für Videoaufnahmen zählt die Schreibgeschwindigkeit. Für 4K-Video nennen Hersteller meist Karten der Klasse U3 oder V30. Welche Klasse die Karte hat, steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Kartenleser:</strong> Es gibt Leser mit USB-A, USB-C oder Micro-USB. Fürs Handy brauchst du einen Leser mit passendem Anschluss, und das Handy muss OTG unterstützen. Der Leser begrenzt, wie schnell Daten fliessen.</li>
<li><strong>Aufbewahrung:</strong> Etuis schützen Karten vor Staub, Feuchtigkeit und Verlust.</li>
</ul>
<h3>Meine Karte wird nicht erkannt: was tun?</h3>
<p>Prüfe, ob das Gerät die Kartenklasse unterstützt und ob die Karte richtig sitzt. Formatiere die Karte im Gerät, in dem du sie nutzen willst, aber erst nachdem du wichtige Daten gesichert hast. Zum Sichern passen <a href="/collections/ssd-festplatten">SSD und Festplatten</a> oder <a href="/collections/usb-flash-sticks">USB-Sticks</a>.</p>
""")

eintrag("usb-hubs-docks", "USB-Hubs & Docking-Stationen: USB-C, HDMI" + MARKE,
        "USB-Hubs und Docking-Stationen für Laptop und Tablet: USB-C, HDMI, Ethernet und Kartenleser. Worauf du achtest. " + GRATIS, """
<h2>USB-Hub und Docking-Station: worauf es ankommt</h2>
<ul>
<li><strong>Anschlüsse:</strong> Ein Hub vervielfacht USB-Ports. Docking-Stationen bringen zusätzlich HDMI, VGA, Ethernet (RJ45), Kartenleser und einen Ladeanschluss. Zähle, was du gleichzeitig brauchst.</li>
<li><strong>Bildausgabe:</strong> Damit ein USB-C-Hub ein Bild auf einen Monitor bringt, muss der USB-C-Anschluss deines Geräts Bildausgabe unterstützen. Auflösung und Bildwiederholrate hängen von Hub und Gerät ab; die Angabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Stromversorgung:</strong> Stromhungrige Geräte wie Festplatten laufen an Hubs mit eigenem Netzteil zuverlässiger. Ein Power-Anschluss am Hub leitet Ladestrom an den Laptop weiter; ein Teil der Leistung bleibt dabei für den Hub selbst.</li>
<li><strong>Geschwindigkeit:</strong> USB 3.0 ist deutlich schneller als USB 2.0. Teilen sich mehrere Geräte einen Anschluss am Laptop, teilen sie sich auch die Bandbreite.</li>
<li><strong>Wärme:</strong> Hubs werden im Betrieb warm, besonders mit vielen Anschlüssen. Decke die Lüftungsschlitze nicht ab.</li>
</ul>
<h3>USB-C oder USB-A?</h3>
<p>Das hängt vom Gerät ab: Moderne Laptops und Tablets haben oft nur USB-C, ältere Geräte USB-A. Prüfe den Anschluss deines Geräts, bevor du bestellst. Mehr zum Thema bei den Geräten <a href="/collections/usb-c-anschluss">mit USB-C-Anschluss</a> und <a href="/collections/hdmi-anschluss">mit HDMI-Anschluss</a>.</p>
""")

eintrag("webcams-uebersetzer-rechner", "Webcams, Übersetzer & Taschenrechner" + MARKE,
        "USB-Webcams für Videokonferenzen, Sprachübersetzer, Übersetzungsstifte sowie Tisch- und Taschenrechner. " + GRATIS, """
<h2>Webcam, Übersetzer und Rechner: worauf es ankommt</h2>
<ul>
<li><strong>Webcam-Auflösung:</strong> Full HD (1080p) reicht für Videokonferenzen. Mehr Auflösung hilft nur, wenn auch Software und Verbindung sie nutzen.</li>
<li><strong>Fokus und Sichtfeld:</strong> Autofokus hält dich scharf, wenn du dich bewegst. Ein weites Sichtfeld zeigt mehr vom Raum, ein enges konzentriert sich auf dich.</li>
<li><strong>Ton und Licht:</strong> Das eingebaute Mikrofon einer Webcam ist meist einfach gehalten. Für klaren Ton lohnt sich ein separates <a href="/collections/mikrofone-zubehoer">Mikrofon</a>; Licht von vorn verbessert das Bild.</li>
<li><strong>Anschluss und Halterung:</strong> USB-Webcams laufen oft ohne Treiber (Plug and Play). Clip oder Stativgewinde erleichtern die Montage am Monitor.</li>
<li><strong>Datenschutz:</strong> Eine Abdeckung oder Blende verdeckt die Linse, wenn die Kamera nicht gebraucht wird.</li>
<li><strong>Übersetzer und Übersetzungsstifte:</strong> Prüfe, welche Sprachen unterstützt werden und ob die Übersetzung offline oder nur mit Internet läuft. Die Genauigkeit hängt von Sprache und Satz ab, bei wichtigen Texten lohnt sich ein Gegencheck.</li>
<li><strong>Taschenrechner:</strong> Für den Alltag genügen einfache Modelle, für Schule oder Statistik zählt der Funktionsumfang.</li>
</ul>
""")

eintrag("gaming-kopfhoerer-headsets", "Gaming-Headsets mit Mikrofon kaufen" + MARKE,
        "Gaming-Headsets mit Mikrofon, teils mit Beleuchtung, kabelgebunden oder kabellos für PC und Konsole. " + GRATIS, """
<h2>Gaming-Headset kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Anschluss:</strong> Viele Headsets verbinden sich über die 3,5-mm-Klinke mit Konsole oder Controller, andere über USB mit dem PC. Kabellose Modelle nutzen Bluetooth oder einen Funkempfänger. Prüfe, ob das Headset zu deinem Gerät passt, zum Beispiel PC, Konsole oder Handy.</li>
<li><strong>Mikrofon:</strong> Ein einklappbares oder abnehmbares Mikrofon ist praktisch. Achte darauf, dass es sich nah an den Mund bringen lässt.</li>
<li><strong>Surround-Klang:</strong> «7.1» bedeutet bei einfachen Headsets in der Regel virtuellen Surround-Klang, der per Software berechnet wird.</li>
<li><strong>Komfort:</strong> Weiche Ohrpolster und ein geringes Gewicht zählen bei langen Sitzungen. In-Ear-Modelle sind leichter, Over-Ear-Modelle schirmen Umgebungsgeräusche besser ab.</li>
<li><strong>Beleuchtung und Kabel:</strong> RGB-Beleuchtung ist Geschmackssache und braucht Strom. Prüfe die Kabellänge, wenn du weit vom Gerät sitzt.</li>
</ul>
<h3>Taugt ein Gaming-Headset auch fürs Telefonieren?</h3>
<p>Ja, wenn es sich mit dem Gerät verbinden lässt, an dem du telefonierst; fürs Handy passen Klinke oder Bluetooth. Weitere Auswahl bei <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörern und Ohrhörern</a>, <a href="/collections/gamepads-controller">Gamepads und Controllern</a> und im <a href="/collections/gaming">Gaming-Bereich</a>.</p>
""")

eintrag("vr-brillen-headsets", "VR-Brillen für Smartphone & Standalone" + MARKE,
        "VR-Brillen für das Smartphone, Standalone-VR-Headsets und Controller für Spiele, Filme und zum Ausprobieren. " + GRATIS, """
<h2>VR-Brille kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Smartphone-Brille oder Standalone:</strong> Brillen für das Smartphone nehmen dein Handy auf und nutzen dessen Bildschirm; die passende Bildschirmgrösse steht beim Artikel. Standalone-Headsets brauchen kein Handy, haben dafür eigene Bildschirme und einen eigenen Akku.</li>
<li><strong>Sitz und Einstellung:</strong> Ein einstellbarer Linsenabstand und ein bequemes Kopfband machen das Bild schärfer und den Sitz angenehmer. Brillenträger prüfen, ob sich der Abstand der Linsen zum Auge verstellen lässt.</li>
<li><strong>Inhalte:</strong> Smartphone-Brillen zeigen VR-Apps und 3D-Videos; die Auswahl hängt von Betriebssystem und Apps ab.</li>
<li><strong>Steuerung:</strong> Bluetooth-Controller oder Gamepads erleichtern Spiele. Manche Brillen haben Tasten oder eine Fernbedienung.</li>
<li><strong>Zubehör:</strong> Ladestationen für Controller, Schutzhüllen und Tragetaschen schützen die Brille unterwegs.</li>
</ul>
<h3>Worauf sollte ich bei der Nutzung achten?</h3>
<p>Mache regelmässig Pausen und höre bei Schwindel oder Unwohlsein sofort auf. Für Kinder gelten die Altersangaben der Hersteller. Sorge für genug freien Platz, damit du nichts umstösst. Mehr Auswahl bei <a href="/collections/vr-brillen-zubehoer">VR-Zubehör</a> und <a href="/collections/gamepads-controller">Gamepads und Controllern</a>.</p>
""")

eintrag("schreibtischlampen", "Schreibtischlampen & Leselampen: LED, Akku" + MARKE,
        "LED-Schreibtischlampen und Leselampen, dimmbar, mit Akku oder Klemme für Büro, Studium und Bett. " + GRATIS, """
<h2>Schreibtischlampe kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Lichtfarbe:</strong> Warmweisses Licht wirkt gemütlich und passt zum Lesen am Abend, neutral- bis kaltweisses Licht ist für konzentriertes Arbeiten verbreitet. Praktisch sind Lampen, bei denen du Lichtfarbe und Helligkeit stufenweise ändern kannst.</li>
<li><strong>Helligkeit und Blendung:</strong> Die Lampe soll die Arbeitsfläche gleichmässig ausleuchten, ohne dich zu blenden. Ein verstellbarer Arm oder Kopf hilft, das Licht von der Seite zu lenken.</li>
<li><strong>Akku oder Netz:</strong> Akku-Lampen lassen sich überall aufstellen, brauchen aber Aufladung. Netzbetriebene Lampen leuchten dauerhaft. Die Laufzeit hängt von der Helligkeitsstufe ab.</li>
<li><strong>Befestigung:</strong> Standfuss, Klemme oder Wandhalter: Prüfe, wie viel Platz du am Tisch hast und ob sich die Tischkante für eine Klemme eignet.</li>
<li><strong>Zusätze:</strong> USB-Ladeanschluss, Bewegungssensor, Timer oder Projektorfunktion sind Extras, die nicht jedes Modell hat.</li>
</ul>
<h3>Welche Lampe für welchen Platz?</h3>
<p>Fürs Büro eignet sich eine verstellbare Lampe mit mehreren Helligkeitsstufen, fürs Bett eine kleine Akku-Leselampe, für unterwegs eine faltbare Lampe. Mehr Ideen für den Arbeitsplatz findest du bei <a href="/collections/buro-home-office">Büro &amp; Home Office</a>.</p>
""")

eintrag("solar-panels-ladegeraete", "Solarpanels & Solar-Ladegeräte kaufen" + MARKE,
        "Faltbare Solarpanels, Solar-Ladegeräte fürs Handy, Laderegler und Halterungen. Leistung, Ausrichtung und Anschluss. " + GRATIS, """
<h2>Solarpanel und Solar-Ladegerät: worauf es ankommt</h2>
<ul>
<li><strong>Leistung:</strong> Die Wattangabe gilt bei voller Sonne und guter Ausrichtung. Bei Bewölkung, Schatten oder falschem Winkel liefert ein Panel deutlich weniger.</li>
<li><strong>Handy laden oder Batterie laden:</strong> Faltbare Solar-Ladegeräte mit USB-Ausgang laden Handy oder Powerbank direkt. Panels für 12-Volt-Batterien brauchen einen Laderegler, der das Laden steuert und die Batterie schützt.</li>
<li><strong>Zellentyp:</strong> Monokristalline Panels sind in der Regel effizienter als polykristalline und brauchen für dieselbe Leistung weniger Fläche.</li>
<li><strong>Ausrichtung:</strong> In der Schweiz zeigt ein Panel am besten nach Süden und steht schräg zur Sonne; der beste Winkel ändert sich mit der Jahreszeit.</li>
<li><strong>Wasser und Robustheit:</strong> Für den Einsatz im Freien zählt der Wasserschutz; die Angabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Halterungen:</strong> Halter für Wohnmobil oder Dach müssen zur Panelgrösse passen.</li>
</ul>
<h3>Reicht ein kleines Solar-Ladegerät für ein Handy?</h3>
<p>Je nach Sonne und Leistung lädt es ein Handy langsam, an trüben Tagen kaum. Als Reserve beim Wandern oder Campen passt es zusammen mit einer <a href="/collections/powerbanks">Powerbank</a>. Weitere Produkte bei <a href="/collections/solar-energie">Solar &amp; Outdoor-Energie</a>.</p>
""")

eintrag("batterien-akkus", "Batterien & Akkus: 18650, AA/AAA, Ersatzakkus" + MARKE,
        "Batterien und Akkus: Knopfzellen, 18650-Zellen, AA und AAA sowie Ersatzakkus. Passend zum Gerät wählen. " + GRATIS, """
<h2>Batterien und Akkus: worauf es ankommt</h2>
<ul>
<li><strong>Passend zum Gerät:</strong> Spannung (V), Kapazität und Bauform müssen stimmen. Ersatzakkus sind meist für ein bestimmtes Gerät oder eine Gerätereihe gebaut; die Artikelbezeichnung nennt, für welche.</li>
<li><strong>Kapazität:</strong> mAh und Ah geben die Ladungsmenge an, 1 Ah entspricht 1'000 mAh. Die gespeicherte Energie in Wattstunden (Wh) erhältst du, wenn du Spannung mal Amperestunden rechnest.</li>
<li><strong>Zellentyp:</strong> Knopfzellen, AA und AAA, 18650-Zellen und Akkupacks erfüllen unterschiedliche Aufgaben. Zellen vom Typ 18650 stecken zum Beispiel in Taschenlampen, Powerbanks und Akkupacks und brauchen ein passendes Ladegerät.</li>
<li><strong>Sicherheit:</strong> Lade Lithium-Akkus nur mit dem passenden Ladegerät, öffne und quetsche sie nicht und lagere sie nicht bei Hitze. Beschädigte oder aufgeblähte Akkus verwendest du nicht weiter.</li>
<li><strong>Transport:</strong> Ersatzakkus gehören im Flugzeug ins Handgepäck.</li>
<li><strong>Entsorgung:</strong> Altbatterien und Akkus gehören nicht in den Hausmüll. Verkaufsstellen und Sammelstellen in der Schweiz nehmen sie zurück.</li>
</ul>
<h3>Welches Ladegerät passt?</h3>
<p>Das Ladegerät muss zu Akkuart und Spannung passen. Passende Geräte findest du bei den <a href="/collections/akku-ladegeraete">Akku- und Batterieladegeräten</a>, für unterwegs bei den <a href="/collections/powerbanks">Powerbanks</a>.</p>
""")

eintrag("akku-ladegeraete", "Akku- & Batterieladegeräte kaufen" + MARKE,
        "Ladegeräte für 18650-Zellen, AA- und AAA-Akkus, Kamera-, Werkzeug- und Fahrzeugbatterien. " + GRATIS, """
<h2>Akku-Ladegerät kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Akkuart:</strong> Ladegeräte sind für bestimmte Akkuarten gebaut, zum Beispiel NiMH (AA, AAA), Lithium-Ionen (18650, Kamera- und Werkzeugakkus) oder Blei-Batterien in Fahrzeugen. Ein falsches Ladegerät kann den Akku beschädigen.</li>
<li><strong>Spannung und Strom:</strong> Die Ladespannung muss zum Akku passen, bei Fahrzeugbatterien sind 12 V und 24 V üblich. Ein höherer Ladestrom lädt schneller und belastet den Akku stärker.</li>
<li><strong>Einzelschächte:</strong> Bei AA- und AAA-Ladegeräten überwachen Modelle mit einzelnen Schächten jeden Akku getrennt, das ist schonender als das Laden in Paaren.</li>
<li><strong>Anzeige und Schutz:</strong> Eine Ladestandsanzeige (LED oder LCD) zeigt den Fortschritt. Schutzfunktionen wie Überladeschutz und Abschaltautomatik nennt der Artikel, soweit der Lieferant sie angibt.</li>
<li><strong>Anschluss:</strong> Kamera- und Werkzeugakkus brauchen ein Ladegerät für genau diesen Akkutyp; achte auf die Modellangaben.</li>
</ul>
<h3>Worauf muss ich beim Laden von Autobatterien achten?</h3>
<p>Schliesse die Klemmen mit richtiger Polarität an (Plus an Plus, Minus an Minus) und lade in einem gut gelüfteten Raum, weil beim Laden von Bleibatterien Gase entstehen können. Lies vorher die Anleitung von Ladegerät und Batterie. Passende Akkus findest du bei den <a href="/collections/batterien-akkus">Batterien und Akkus</a>, Starthilfe-Geräte bei <a href="/collections/starthilfe-batterie-wandler">Starthilfe und Spannungswandlern</a>.</p>
""")

eintrag("tuerklingeln-tuerspione", "Türklingeln & Türspione: Funk, Video, WLAN" + MARKE,
        "Funk- und Video-Türklingeln mit Kamera und Gegensprechfunktion sowie digitale Türspione. Strom, WLAN und Speicher. " + GRATIS, """
<h2>Türklingel und Türspion: worauf es ankommt</h2>
<ul>
<li><strong>Funk oder Video:</strong> Funk-Türklingeln brauchen keine Verkabelung, der Empfänger steht in der Wohnung. Video-Türklingeln zeigen und speichern, wer klingelt, und lassen sich meist per App bedienen.</li>
<li><strong>Strom:</strong> Es gibt Modelle mit Batterie oder Akku, mit Netzteil und solche für den Anschluss an eine bestehende Klingelleitung. Prüfe, was zu deiner Haustür passt.</li>
<li><strong>WLAN:</strong> Smarte Klingeln brauchen am Standort genug WLAN-Empfang; viele nutzen nur das 2,4-GHz-Band.</li>
<li><strong>Speicher und Gegensprechen:</strong> Aufnahmen landen je nach Modell auf einer Speicherkarte oder in einem Cloud-Konto. Ob Cloud-Speicher kostet, entscheidet der Anbieter der App. Mit Gegensprechfunktion sprichst du mit Besuchern, auch wenn du nicht zu Hause bist.</li>
<li><strong>Türspion:</strong> Digitale Türspione ersetzen den optischen Spion durch einen Bildschirm. Prüfe vor dem Kauf Türstärke und Bohrungsdurchmesser.</li>
</ul>
<h3>Was gilt für Mieterinnen und Mieter?</h3>
<p>Wer mietet, fragt vor Bohrungen an der Tür bei der Vermietung nach. Filme nur deinen eigenen Eingangsbereich, nicht Nachbartüren oder öffentliche Wege. Mehr Sicherheit bei den <a href="/collections/ueberwachungskameras">Überwachungskameras</a> und bei <a href="/collections/alarm-sensoren-melder">Alarm, Sensoren und Meldern</a>.</p>
""")

eintrag("alarm-sensoren-melder", "Alarm, Sensoren & Melder für Haus und Wohnung" + MARKE,
        "Alarmanlagen, Bewegungsmelder, Tür- und Fenstersensoren, Wassermelder und Kohlenmonoxidmelder. Worauf du achtest. " + GRATIS, """
<h2>Alarm, Sensoren und Melder: worauf es ankommt</h2>
<ul>
<li><strong>Tür- und Fenstersensoren:</strong> Diese Sensoren melden das Öffnen von Türen und Fenstern. Smarte Modelle benachrichtigen dich per App; ob dafür ein zusätzliches Gateway nötig ist, steht beim Artikel.</li>
<li><strong>Bewegungsmelder:</strong> Infrarot-Bewegungsmelder reagieren auf Wärme in Bewegung. Platziere sie so, dass Haustiere oder Heizkörper keine Fehlalarme auslösen.</li>
<li><strong>Wassermelder:</strong> Platziere sie auf dem Boden neben Waschmaschine, Spülmaschine oder Heizung; sie melden Wasser, bevor ein Schaden grösser wird.</li>
<li><strong>Kohlenmonoxidmelder:</strong> Ein CO-Melder warnt vor dem geruchlosen Gas bei defekten Heizungen oder Feuerstätten. Ob ein Melder eine Prüfnorm erfüllt, steht beim Artikel nur, wenn der Lieferant es angibt. Ein Melder ersetzt keine regelmässige Wartung der Heizung.</li>
<li><strong>Batterien:</strong> Die meisten Sensoren laufen mit Batterien. Teste sie regelmässig und wechsle die Batterien rechtzeitig.</li>
<li><strong>Alarmsysteme:</strong> Systeme mit WLAN und GSM können Meldungen über das Mobilfunknetz senden; welche Verbindung sie nutzen und ob eine SIM-Karte nötig ist, steht beim Artikel.</li>
</ul>
<h3>Wo finde ich Kameras und Türklingeln?</h3>
<p>Kameras gibt es bei den <a href="/collections/ueberwachungskameras">Überwachungskameras</a>, Klingeln bei den <a href="/collections/tuerklingeln-tuerspione">Türklingeln und Türspionen</a>, Ortungsgeräte bei den <a href="/collections/gps-tracker-ortung">GPS-Trackern</a>.</p>
""")

eintrag("action-sport-wildkameras", "Action-, Sport- & Wildkameras kaufen" + MARKE,
        "Action-Kameras, Sportkameras, Camcorder, Kinderkameras und Wildkameras. Auflösung, Wasserschutz, Akku und Speicher. " + GRATIS, """
<h2>Action-Kamera, Sportkamera und Wildkamera: worauf es ankommt</h2>
<ul>
<li><strong>Auflösung und Bildrate:</strong> Full HD (1080p) genügt für viele Aufnahmen, 4K bringt mehr Details und braucht mehr Speicher. Bei günstigen Modellen sagt die Auflösungsangabe allein wenig über die Bildqualität; achte auch auf Bildrate (Bilder pro Sekunde) und Stabilisierung, soweit angegeben.</li>
<li><strong>Wasserschutz:</strong> Viele Action-Kameras sind nur mit Schutzgehäuse wasserdicht. Prüfe Tiefe und ob das Gehäuse dabei ist.</li>
<li><strong>Akku und Speicher:</strong> Aufnahmen landen auf einer microSD-Karte; für 4K-Video wählst du eine schnelle Karte. Ein zweiter Akku verlängert den Tag.</li>
<li><strong>Halterungen:</strong> Helm-, Brust-, Velo- und Stativhalter machen eine Action-Kamera vielseitig; was im Lieferumfang ist, steht beim Artikel.</li>
<li><strong>Wildkameras:</strong> Diese Kameras lösen per Bewegungssensor aus und nehmen nachts oft mit Infrarot-Licht auf. Richte sie nur auf dein eigenes Gelände.</li>
<li><strong>Bodycams und Kinderkameras:</strong> Beim Filmen anderer Personen gelten Datenschutz und Persönlichkeitsrechte.</li>
</ul>
<h3>Wie hängen Kamera und Speicherkarte zusammen?</h3>
<p>Die Kamera schreibt das Video auf die Karte, und die Karte muss schnell genug sein, sonst bricht die Aufnahme ab. Passende Karten und Leser gibt es bei den <a href="/collections/speicherkarten-kartenleser">Speicherkarten und Kartenlesern</a>, Fotozubehör bei <a href="/collections/kamerataschen-foto-zubehoer">Kamerataschen und Foto-Zubehör</a>.</p>
""")

eintrag("drohnen-zubehoer-fpv", "Drohnen-Zubehör & FPV-Teile: Akkus, Taschen" + MARKE,
        "Akkus, Ladegeräte, Propeller, Taschen und Ersatzteile für Drohnen und FPV-Flugmodelle. " + GRATIS, """
<h2>Drohnen-Zubehör: worauf es ankommt</h2>
<ul>
<li><strong>Passend zum Modell:</strong> Akkus, Propeller, Ladegeräte und Ersatzteile sind fast immer für ein bestimmtes Drohnenmodell gebaut. Vergleiche die Modellbezeichnung im Artikelnamen genau mit deiner Drohne.</li>
<li><strong>Akkus:</strong> Drohnenakkus sind meist LiPo- oder Lithium-Ionen-Akkus. Lade sie mit dem passenden Ladegerät, nicht unbeaufsichtigt und nie, wenn sie aufgebläht sind. Ersatzakkus gehören im Flugzeug ins Handgepäck.</li>
<li><strong>Propeller:</strong> Propeller nutzen sich ab und gehen bei Landungen kaputt, ein Ersatzsatz gehört in die Tasche. Beachte bei der Montage die Drehrichtung nach den Markierungen.</li>
<li><strong>Taschen und Rucksäcke:</strong> Prüfe die Innenmasse für Drohne, Fernsteuerung und Akkus. Hartschalen schützen besser, Stofftaschen sind leichter.</li>
<li><strong>FPV-Teile:</strong> Flugcontroller, GPS-Chips und andere Bauteile für selbst gebaute Fluggeräte setzen Wissen zu Firmware, Verkabelung und Löten voraus. Prüfe die Kompatibilität mit deinen übrigen Bauteilen.</li>
</ul>
<h3>Wo finde ich die Drohne selbst?</h3>
<p>Mini-Drohnen, faltbare Kameradrohnen und FPV-Modelle findest du bei den <a href="/collections/kameradrohnen-quadrocopter">Drohnen mit Kamera</a>; dort stehen auch Hinweise zu den Regeln für den Flug in der Schweiz.</p>
""")

eintrag("fernbedienungen-universal", "Fernbedienungen: Universal & Ersatz" + MARKE,
        "Universal- und Ersatz-Fernbedienungen für Fernseher, Klimaanlagen, Garagentore und Smart-Home. " + GRATIS, """
<h2>Fernbedienung kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Ersatz oder Universal:</strong> Eine Ersatz-Fernbedienung ist für ein bestimmtes Gerät gebaut. Vergleiche Typ und Modellnummer mit dem Aufdruck auf deinem Gerät oder der alten Fernbedienung. Eine Universal-Fernbedienung unterstützt mehrere Geräte; je nach Modell richtest du sie über eine Codeliste oder die Lernfunktion ein.</li>
<li><strong>Infrarot oder Funk:</strong> Infrarot braucht Sichtverbindung zum Gerät. Funk-Fernbedienungen funktionieren auch durch Wände und um Ecken, brauchen aber einen passenden Empfänger.</li>
<li><strong>Smart-Fernbedienungen:</strong> WLAN-Modelle senden Infrarot-Befehle per App und lassen sich teils per Sprachassistent bedienen. Viele brauchen ein 2,4-GHz-WLAN; die Angabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Batterien:</strong> Die Batterieart, zum Beispiel AAA oder AA, und ob Batterien dabei sind, steht beim Artikel.</li>
</ul>
<h3>Wie finde ich die richtige Fernbedienung?</h3>
<p>Lies die Modellnummer deines Geräts ab und gleiche sie mit der Angabe im Artikel ab. Ist dein Modell nicht genannt, ist die Fernbedienung nicht sicher passend. Mehr für Wohnzimmer und Heimnetz bei den <a href="/collections/smart-home-gadgets">Smart-Home-Gadgets</a> und den <a href="/collections/streaming-hdmi-adapter">TV-Boxen und HDMI-Adaptern</a>.</p>
""")

eintrag("netzwerk-router", "Router, WLAN-Repeater & Netzwerk-Zubehör" + MARKE,
        "WLAN-Router, Repeater, 4G-Router und Netzwerk-Zubehör für stabiles Internet. Bänder und Reichweite im Überblick. " + GRATIS, """
<h2>Router, Repeater und Netzwerk-Zubehör: worauf es ankommt</h2>
<ul>
<li><strong>WLAN-Standard und Bänder:</strong> Dualband-Geräte funken im 2,4- und im 5-GHz-Band. 2,4 GHz reicht weiter, 5 GHz ist schneller. Der WLAN-Standard, zum Beispiel WLAN 5 oder 6, steht beim Artikel, soweit der Lieferant ihn nennt.</li>
<li><strong>Repeater:</strong> Ein Repeater erweitert die Reichweite, kann dabei aber die Geschwindigkeit verringern. Stelle ihn dorthin, wo noch gutes Signal ankommt, nicht dorthin, wo es schon schwach ist.</li>
<li><strong>4G-Router:</strong> Mobile Router mit SIM-Karte bringen Internet ohne Festnetzanschluss. Prüfe, ob das Gerät die in der Schweiz genutzten LTE-Bänder unterstützt und ob dein Mobilfunkabo für den Router geeignet ist.</li>
<li><strong>Kabel und Adapter:</strong> Ethernet-Kabel der Kategorie 5e oder 6 genügen für die meisten Heimnetze. USB-Ethernet-Adapter bringen einen Netzwerkanschluss an Geräte ohne.</li>
<li><strong>Sicherheit:</strong> Ändere nach dem Einrichten das Standardpasswort und installiere Firmware-Updates, wenn der Hersteller welche anbietet.</li>
</ul>
<h3>Mein WLAN ist langsam: was hilft?</h3>
<p>Ein zentraler Standort des Routers, wenig Wände dazwischen und das 5-GHz-Band für nahe Geräte bringen oft am meisten. Mehr zu Geräten mit WLAN bei den <a href="/collections/wlan-geraete">WLAN- und WiFi-Geräten</a>, Hubs und Adapter bei <a href="/collections/usb-hubs-docks">USB-Hubs und Docking-Stationen</a>.</p>
""")

eintrag("laptop-tablet-staender", "Laptop-Ständer, Kühler & Monitorständer" + MARKE,
        "Ständer, Halterungen und Kühler für Laptop, Tablet und Monitor: faltbar, verstellbar, teils mit USB-Ladeanschluss. " + GRATIS, """
<h2>Laptop-Ständer und Kühler: worauf es ankommt</h2>
<ul>
<li><strong>Höhe und Neigung:</strong> Ein verstellbarer Ständer bringt den Bildschirm näher auf Augenhöhe. Für längeres Arbeiten brauchst du dann eine externe <a href="/collections/tastaturen">Tastatur</a> und eine <a href="/collections/computer-maeuse">Maus</a>.</li>
<li><strong>Material und Stabilität:</strong> Aluminium-Ständer sind stabil und leiten Wärme ab. Prüfe Tragkraft und Grösse der Auflagefläche für dein Gerät.</li>
<li><strong>Faltbar für unterwegs:</strong> Faltbare Ständer passen in die Laptoptasche. Achte auf Gewicht und Packmass.</li>
<li><strong>Kühler:</strong> Notebook-Kühler haben Lüfter, die meist über USB laufen und Luft unter den Laptop bringen; Lautstärke und Lüftergrösse unterscheiden sich je nach Modell.</li>
<li><strong>Monitorständer:</strong> Modelle mit Ablagen schaffen Platz auf dem Tisch; einzelne haben einen USB-Ladeanschluss.</li>
</ul>
<h3>Passt der Ständer zu meinem Gerät?</h3>
<p>Vergleiche die Bildschirmgrösse in Zoll mit der Angabe im Artikel. Für Taschen und Hüllen findest du passende Modelle bei den <a href="/collections/laptop-taschen-huellen">Laptop-Taschen und Hüllen</a>.</p>
""")


# ───────────────────────── Batch 3 (05.12. mittags): die neuen Anschluss-Seiten und das Streetwear-Regal ─────────────────────────
# ANLASS: Von den 10 Seiten der Index-Runde 7 standen direkt nach dem Antrag 8 auf «Crawled - currently not indexed»; sieben davon tragen nur 170–390 Zeichen Text.
# Nur der Abschnitt wird ergänzt; SEO-Titel und -Meta bleiben (titel/meta = None).
eintrag("elektronik-nach-anschluss", None, None, """
<h2>Welcher Anschluss passt zu deinem Gerät?</h2>
<ul>
<li><a href="/collections/bluetooth-geraete">Bluetooth</a>: kabellose Verbindung für Lautsprecher, Kopfhörer, Smartwatches, Tastaturen und Controller. Wichtig sind Bluetooth-Version und Reichweite; ältere und neuere Geräte arbeiten zusammen, dann gilt die kleinere gemeinsame Funktion.</li>
<li><a href="/collections/wlan-geraete">WLAN</a>: Geräte, die sich ins Heimnetz einbuchen, etwa Überwachungskameras, Steckdosen, Beamer und Streaming-Boxen. Viele günstige Smart-Home-Geräte funken nur im 2,4-GHz-Band.</li>
<li><a href="/collections/usb-c-anschluss">USB-C</a>: der heutige Standardstecker für Laden und Daten, der sich in beide Richtungen einstecken lässt. Ob ein Anschluss auch Bild oder schnelles Laden überträgt, hängt vom Gerät und vom Kabel ab.</li>
<li><a href="/collections/hdmi-anschluss">HDMI</a>: überträgt Bild und Ton zum Fernseher, Monitor oder Beamer; Adapter und Hubs verbinden Laptop, Handy oder Konsole mit dem Bildschirm.</li>
<li><a href="/collections/aux-klinke-anschluss">AUX und Klinke (3,5 mm)</a>: der klassische Audio-Eingang für Kopfhörer, Lautsprecher und Autoradios.</li>
<li><a href="/collections/cinch-anschluss-rca">Cinch (RCA)</a>: rot-weisse Stecker für ältere Verstärker, Plattenspieler und Fernseher.</li>
</ul>
<h3>Was gilt, wenn ein Gerät mehrere Anschlüsse hat?</h3>
<p>Dann taucht es in mehreren Listen auf. Welche Anschlüsse ein Artikel wirklich bietet, steht auf seiner Produktseite, dort findest du auch die Angaben zu Handy, Laptop oder Fernseher, mit denen er zusammenarbeitet. Alle Rubriken ausserhalb dieser Liste erreichst du über die <a href="/collections/elektronik-technik">Elektronik-Übersicht</a>.</p>
""")

eintrag("bluetooth-geraete", None, None, """
<h2>Bluetooth-Geräte: worauf es ankommt</h2>
<ul>
<li><strong>Version:</strong> Neuere Bluetooth-Versionen verbinden stabiler und brauchen weniger Strom. Die Version steht auf der Produktseite, soweit der Lieferant sie nennt; mit einem älteren Handy funktioniert ein neueres Gerät trotzdem, nur eben mit dem kleineren Funktionsumfang.</li>
<li><strong>Reichweite:</strong> Im Freien sind es meist rund zehn Meter, Wände und andere Funkgeräte verkürzen das. Für Lautsprecher im Garten oder für Tracker lohnt ein Blick auf diese Angabe.</li>
<li><strong>Kopplung:</strong> Die meisten Geräte koppelst du über das Bluetooth-Menü deines Handys. Modelle mit Multipoint merken sich zwei Geräte gleichzeitig, etwa Handy und Laptop.</li>
<li><strong>Akku:</strong> Laufzeit und Ladeanschluss (meist USB-C oder Micro-USB) unterscheiden sich von Gerät zu Gerät; Kopfhörer und Smartwatches brauchen oft ihr eigenes Kabel.</li>
</ul>
<h3>Welche Bluetooth-Geräte gibt es hier?</h3>
<p>Stöbere nach Gerätetyp: <a href="/collections/bluetooth-lautsprecher-boxen">Bluetooth-Lautsprecher</a>, <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörer und Ohrhörer</a>, <a href="/collections/smartwatches">Smartwatches</a>, <a href="/collections/tastaturen">Tastaturen</a>, <a href="/collections/gamepads-controller">Gamepads und Controller</a>, <a href="/collections/gps-tracker-ortung">Tracker</a> und <a href="/collections/bluetooth-mp3-geraete">Bluetooth-Geräte mit MP3</a>. Diese Seite sammelt alles, was Bluetooth in Titel oder Beschreibung nennt.</p>
<h3>Mein Gerät verbindet sich nicht. Was kann ich tun?</h3>
<p>Schalte Bluetooth am Handy aus und wieder ein, lösche den alten Eintrag in der Geräteliste und starte die Kopplung neu. Achte darauf, dass das Gerät im Kopplungsmodus ist; das erkennst du meist an einer blinkenden Leuchte.</p>
""")

eintrag("wlan-geraete", None, None, """
<h2>WLAN-Geräte: worauf es ankommt</h2>
<ul>
<li><strong>Frequenzband:</strong> Viele Smart-Home-Geräte funken nur im 2,4-GHz-Band. Nutzt dein Router beide Bänder unter demselben Namen, kann die Einrichtung stocken; dann hilft es, für das 5-GHz-Band vorübergehend einen eigenen Netzwerknamen zu vergeben.</li>
<li><strong>App und Konto:</strong> Kameras, Steckdosen und Sensoren richtest du meist über eine App des Herstellers ein. Prüfe vorher, ob es sie für dein Handy-System gibt, iOS oder Android.</li>
<li><strong>Reichweite:</strong> Eine Kamera im Garten braucht ein stabiles Signal. Ein WLAN-Repeater trägt das Heimnetz dorthin, wenn der Router zu weit entfernt steht.</li>
<li><strong>Sicherheit:</strong> Ändere Standardpasswörter, spiele Updates ein, soweit der Hersteller sie anbietet, und richte Kameras nur auf dein eigenes Grundstück.</li>
<li><strong>Stromversorgung:</strong> Netzstecker, USB oder Akku: Akku-Kameras brauchen regelmässiges Aufladen, Steckdosen-Geräte sind dauerhaft online.</li>
</ul>
<h3>Was brauche ich für den Einstieg?</h3>
<p>Ein WLAN-Netz mit Internetzugang und ein Smartphone. Für mehr Sicherheit zu Hause schaust du bei den <a href="/collections/ueberwachungskameras">Überwachungskameras</a> und <a href="/collections/tuerklingeln-tuerspione">Türklingeln</a> vorbei, für ein schnelleres Heimnetz bei <a href="/collections/netzwerk-router">Routern und Repeatern</a>, für den Filmabend bei den <a href="/collections/beamer-heimprojektoren">Beamern</a>.</p>
""")

eintrag("usb-c-anschluss", None, None, """
<h2>USB-C: worauf es ankommt</h2>
<ul>
<li><strong>Gleicher Stecker, verschiedene Fähigkeiten:</strong> USB-C beschreibt nur die Steckerform. Ob ein Anschluss auch Bild ausgibt, schnell lädt oder Daten rasch überträgt, entscheidet das Gerät, beim Kabel das, was es unterstützt.</li>
<li><strong>Laden:</strong> Für schnelles Laden müssen Ladegerät, Kabel und Gerät dasselbe Verfahren beherrschen, etwa USB Power Delivery. Ein einfaches Kabel kann den Vorgang bremsen. Mehr dazu bei den <a href="/collections/ladegeraete-netzteile">Ladegeräten</a> und den <a href="/collections/ladekabel-datenkabel">Ladekabeln</a>.</li>
<li><strong>Bildausgabe:</strong> Hubs und Docks mit HDMI setzen voraus, dass der USB-C-Anschluss deines Laptops oder Handys Bild ausgeben kann. Ob er das tut, steht in den Angaben zu deinem Gerät.</li>
<li><strong>Datenübertragung:</strong> Bei Festplatten und Speicher zählt die Geschwindigkeit des Anschlusses; eine schnelle <a href="/collections/ssd-festplatten">SSD</a> wird an einem langsamen Port ausgebremst.</li>
</ul>
<h3>Passt USB-C auch zu meinen älteren Geräten?</h3>
<p>Geräte mit Micro-USB brauchen weiterhin ihr eigenes Kabel oder einen Adapter. Wenn du neu kaufst, lohnt USB-C, weil Ladegerät, Powerbank und Zubehör oft dasselbe Kabel nutzen. Passende <a href="/collections/powerbanks">Powerbanks</a> und <a href="/collections/usb-hubs-docks">USB-Hubs und Docks</a> findest du in den eigenen Rubriken.</p>
""")

eintrag("hdmi-anschluss", None, None, """
<h2>HDMI-Anschluss: worauf es ankommt</h2>
<ul>
<li><strong>Ein Kabel für Bild und Ton:</strong> HDMI überträgt beides gleichzeitig vom Zuspieler zum Fernseher, Monitor oder Beamer. Prüfe, ob dein Laptop, Handy, deine Konsole oder Streaming-Box einen passenden Ausgang hat.</li>
<li><strong>Adapter und Steckergrössen:</strong> HDMI gibt es in Standard-, Mini- und Micro-Grösse. Handys und Laptops mit USB-C brauchen einen Adapter oder einen Hub mit HDMI-Ausgang.</li>
<li><strong>Auflösung:</strong> Für 4K und hohe Bildraten müssen Zuspieler, Kabel und Bildschirm mitspielen; ein schwaches Glied bremst die ganze Kette. Die Auflösung steht auf der Produktseite, soweit der Lieferant sie nennt.</li>
<li><strong>Verteiler und Umschalter:</strong> Ein Splitter zeigt ein Bild auf mehreren Bildschirmen, ein Switch lässt mehrere Quellen an einem Fernseher zu.</li>
</ul>
<h3>Welche Geräte nutzen HDMI?</h3>
<p>Typisch sind <a href="/collections/beamer-heimprojektoren">Beamer</a>, <a href="/collections/streaming-hdmi-adapter">Streaming-Boxen und HDMI-Adapter</a> und <a href="/collections/usb-hubs-docks">Docking-Stationen</a>. Wer den Laptop an den Fernseher hängen will, braucht oft nur den passenden Adapter. Weitere Anschlussarten zeigt die <a href="/collections/elektronik-nach-anschluss">Übersicht nach Anschluss</a>.</p>
""")

eintrag("aux-klinke-anschluss", None, None, """
<h2>AUX und Klinke (3,5 mm): worauf es ankommt</h2>
<ul>
<li><strong>Stecker:</strong> Die 3,5-mm-Klinke hat zwei bis vier Kontaktringe. Stereo-Kopfhörer nutzen drei, Headsets mit Mikrofon vier; ein nicht passender Stecker kann das Mikrofon stumm lassen.</li>
<li><strong>Handy ohne Klinkenbuchse:</strong> Neuere Handys haben oft keinen Kopfhöreranschluss mehr. Mit einem Adapter von USB-C oder Lightning auf 3,5 mm steckst du kabelgebundene Kopfhörer trotzdem an.</li>
<li><strong>Auto und Anlage:</strong> Ein AUX-Kabel verbindet das Handy mit dem Autoradio oder einer Stereoanlage mit AUX-Eingang. Länge und gewinkelter Stecker stehen im jeweiligen Artikel.</li>
<li><strong>Störungen:</strong> Kabel mit guter Abschirmung brummen weniger. Stellst du die Lautstärke am Handy nicht zu niedrig ein, kann das Rauschen verringern.</li>
</ul>
<h3>Kabel oder Bluetooth?</h3>
<p>Ein Kabel liefert den Ton ohne Kopplung und ohne Akku, und es gibt keine Verzögerung, was bei Videos und Spielen hilft. Bluetooth ist bequemer, braucht aber einen Akku. Beides findest du bei den <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörern</a> und den <a href="/collections/bluetooth-lautsprecher-boxen">Lautsprechern</a>.</p>
""")

eintrag("bluetooth-mp3-geraete", None, None, """
<h2>Bluetooth und MP3: worauf es ankommt</h2>
<ul>
<li><strong>Quelle der Musik:</strong> MP3-Player und Lautsprecher mit Speicherkarten- oder USB-Anschluss spielen Dateien ohne Handy ab. Bluetooth kommt dazu, wenn du zusätzlich vom Handy streamen oder Kopfhörer koppeln willst.</li>
<li><strong>Speicher:</strong> Der interne Speicher oder die unterstützte Kartengrösse entscheidet, wie viel Musik hineinpasst. Welche Karten ein Gerät annimmt, steht im Artikel.</li>
<li><strong>Dateiformate:</strong> MP3 ist am weitesten verbreitet; Formate wie WAV oder FLAC spielt nicht jedes Gerät ab. Die unterstützten Formate nennt die Produktseite, soweit der Lieferant sie angibt.</li>
<li><strong>Auto-Transmitter:</strong> Modelle mit FM-Sender spielen die Musik über das Autoradio ab. Diese Modelle brauchen eine freie Radiofrequenz und einen Stromanschluss im Auto.</li>
</ul>
<h3>Wie kommt die Musik auf den MP3-Player?</h3>
<p>Meist kopierst du die Dateien per USB vom Computer auf den Speicher oder die Karte. Die genaue Anleitung liegt dem Gerät bei. Passende Karten findest du bei den <a href="/collections/speicherkarten-kartenleser">Speicherkarten und Kartenlesern</a>, Kopfhörer bei den <a href="/collections/kopfhoerer-ohrhoerer">Kopfhörern</a>.</p>
""")

eintrag("streetwear-grafik", None, None, """
<h2>Streetwear mit Print: worauf es ankommt</h2>
<ul>
<li><strong>Passform:</strong> Streetwear fällt oft weit aus. Vergleiche deine Masse mit der Grössentabelle auf der Produktseite, statt nur die gewohnte Grösse zu wählen; Schulterbreite und Länge verraten am meisten.</li>
<li><strong>Print und Stickerei:</strong> Gedruckte Motive liegen flach auf dem Stoff, Stickereien sind erhaben und griffiger. Beides hält länger, wenn du die Teile auf links und bei niedriger Temperatur wäschst.</li>
<li><strong>Material:</strong> Baumwolle fühlt sich weich an und nimmt Feuchtigkeit auf, Polyester trocknet schneller und knittert weniger, Mischgewebe verbinden beides. Die Zusammensetzung steht im Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Motive:</strong> Von Retro-Grafiken über Totenkopf und Tiermuster bis zu Blumen auf dem Hemd zeigt die Auswahl, wie unterschiedlich Streetwear aussehen kann.</li>
<li><strong>Kombinieren:</strong> Ein Print-Teil trägt das Outfit, der Rest darf ruhig bleiben, zum Beispiel eine einfarbige Hose und schlichte Schuhe.</li>
</ul>
<h3>Wo finde ich passende Basics?</h3>
<p>Zu den Print-Teilen passen <a href="/collections/herren-t-shirts-print">T-Shirts mit Print</a> und <a href="/collections/damen-hoodies-oversize">Oversize-Hoodies</a>. Was gerade gefragt ist, zeigt die Kollektion <a href="/collections/hype-jetzt">Gerade im Trend</a>.</p>
""")


# ───────────────────────── Batch 4 (05.12. nachmittags): Kollektionen in Reichweite (GSC 28 T: Position 22–45, ≥ 12 Impressionen, Kopf < 20 Wörter) ─────────────────────────
# ANLASS: Betreiber «ales besser machen»; GSC-Seitenabfrage (OpenSEO, 05.12.): 44 Kollektionsseiten stehen auf Position 22–45 ohne Klick; die zehn mit dünnem Kopftext
# bekommen einen Kaufberatungs-Abschnitt plus SEO-Titel/-Meta. Gemessen wird am 19.12. (Task #84, jetzt auch diese Seiten).
GRATIS_B4 = GRATIS
eintrag("herren-jacken-kapuze", "Herren-Kapuzenjacken: gefüttert, Fleece, Parka" + MARKE,
        "Kapuzenjacken für Herren: gefüttert, mit Fleece, als Parka oder sportlich. Futter, Taschen und Passform im Überblick. " + GRATIS, """
<h2>Kapuzenjacke für Herren: worauf es ankommt</h2>
<ul>
<li><strong>Futter und Wärme:</strong> Fleece-gefütterte Modelle halten bei kühlem Wetter warm, ungefütterte Jacken eignen sich für die Übergangszeit und für Sport. Die Angaben zu Futter und Material stehen auf der Produktseite, soweit der Lieferant sie nennt.</li>
<li><strong>Wasser und Wind:</strong> Eine wasserabweisende oder winddichte Oberfläche schützt vor Nieselregen und Zugluft, ersetzt aber keine Regenjacke mit verschweissten Nähten. Achte auf die genaue Beschreibung im Artikel.</li>
<li><strong>Kapuze und Verschluss:</strong> Die Kapuze kann fest angenäht oder verstellbar sein. Ein durchgehender Reissverschluss schliesst bis zum Kinn, doppelte Reissverschlüsse lassen sich von unten öffnen, was beim Sitzen hilft.</li>
<li><strong>Taschen:</strong> Seiten-, Brust- und Innentaschen entscheiden, ob Handy, Schlüssel und Geldbeutel sicher Platz finden. Arbeitsjacken haben oft mehrere Taschen.</li>
<li><strong>Passform:</strong> Vergleiche Brustumfang und Ärmellänge mit der Grössentabelle. Trägst du einen dicken Pullover darunter, wählst du eine Nummer grösser.</li>
</ul>
<h3>Welche Jacke für welchen Zweck?</h3>
<p>Sportliche Modelle aus Polyester trocknen schnell, gefütterte Parkas und Mäntel sind für den Alltag im Winter gedacht. Für kalte Tage schaust du bei den <a href="/collections/herren-jacken-winter">Winterjacken für Herren</a> vorbei, für Training und Laufen bei der <a href="/collections/herren-sportbekleidung">Sportbekleidung</a>.</p>
""")

eintrag("herren-sportbekleidung", "Sportbekleidung Herren: Laufshirts, Baselayer" + MARKE,
        "Sportbekleidung für Herren: Laufshirts, Baselayer, Trainingsanzüge und Radbekleidung. Schichtprinzip und Material. " + GRATIS, """
<h2>Sportbekleidung für Herren: worauf es ankommt</h2>
<ul>
<li><strong>Schichtprinzip:</strong> Ein Baselayer transportiert Schweiss von der Haut weg, darüber kommt je nach Wetter ein Fleece oder Langarmshirt, aussen eine winddichte Jacke. So passt du dich schnell an Temperatur und Belastung an.</li>
<li><strong>Material:</strong> Polyester und Elasthan trocknen schneller als Baumwolle, die Feuchtigkeit speichert und bei Kälte auskühlt. Fleece-gefütterte Laufshirts sind für kalte Tage gedacht.</li>
<li><strong>Passform:</strong> Enge Baselayer liegen an der Haut, Shorts und Trainingshosen dürfen lockerer sitzen. Beim Radfahren bieten Radanzüge mit passendem Schnitt weniger Luftwiderstand.</li>
<li><strong>Wetter:</strong> Softshell- und Laufjacken halten Wind ab; ob sie auch Regen abweisen, steht im Artikel.</li>
<li><strong>Pflege:</strong> Waschen bei niedriger Temperatur und ohne Weichspüler erhält die Elastizität von Funktionsstoffen.</li>
</ul>
<h3>Was brauche ich für den Einstieg?</h3>
<p>Für Lauf- und Fitnesstraining reichen ein atmungsaktives Shirt, eine Hose und bequeme <a href="/collections/allround-sportschuhe">Sportschuhe</a>. Wer im Freien trainiert, ergänzt eine <a href="/collections/herren-jacken-kapuze">Kapuzenjacke</a> und eine Tasche aus den <a href="/collections/rucksaecke-sport">Sportrucksäcken</a>.</p>
""")

eintrag("vorratsdosen", "Vorratsdosen: Keramik, Edelstahl, Silikon & mehr" + MARKE,
        "Vorratsdosen und Frischhaltedosen aus Keramik, Edelstahl und Silikon. Deckel, Dichtung und Grösse im Vergleich. " + GRATIS, """
<h2>Vorratsdosen und Frischhaltedosen: worauf es ankommt</h2>
<ul>
<li><strong>Material:</strong> Keramik hält den Inhalt lichtgeschützt und sieht auf der Arbeitsfläche gut aus, ist aber schwerer und bruchempfindlich. Edelstahl ist robust und leicht zu reinigen, Silikon faltet sich platzsparend zusammen, Kunststoffdosen sind leicht und günstig.</li>
<li><strong>Deckel und Dichtung:</strong> Silikondichtungen und Klickverschlüsse halten Gerüche und Feuchtigkeit besser ab als lose aufgelegte Deckel. Ob eine Dose luftdicht schliesst, nennt die Produktseite, soweit der Lieferant das angibt.</li>
<li><strong>Inhalt:</strong> Für Mehl, Zucker und Nudeln eignen sich Dosen mit grosser Öffnung und Löffel, für Gewürze kleine Gläser. Für Brot sind Brotkästen aus Bambus oder Holz verbreitet.</li>
<li><strong>Grösse und Stapeln:</strong> Miss Schrank und Regal aus, bevor du bestellst. Stapelbare Sets sparen Platz im Schrank.</li>
<li><strong>Reinigung:</strong> Ob eine Dose spülmaschinenfest oder mikrowellengeeignet ist, steht im Artikel. Fehlt die Angabe, spülst du von Hand und erhitzt nichts darin.</li>
</ul>
<h3>Welche Dose passt zu welchem Lebensmittel?</h3>
<p>Trockenes wie Reis und Mehl hält sich in dichten Behältern länger frisch, Gemüse und Reste gehören in Frischhaltedosen für den Kühlschrank. Ordnung im Schrank schaffst du mit <a href="/collections/schrank-organizer">Schrank-Organizern</a> und <a href="/collections/etageren">Etageren</a>, mehr Küchenzubehör findest du bei <a href="/collections/sub-kueche">Küche &amp; Kochen</a>.</p>
""")

eintrag("herren-hemden", "Herrenhemden: Kurzarm, Langarm, Leinen & Karo" + MARKE,
        "Herrenhemden in Kurz- und Langarm: Leinen, Karo, Cord und Business. Passform, Stoff und Kragen im Überblick. " + GRATIS, """
<h2>Herrenhemden: worauf es ankommt</h2>
<ul>
<li><strong>Passform:</strong> Slim-Fit-Hemden sind körpernah geschnitten, Regular-Fit lässt mehr Raum, Oversize-Modelle sind bewusst weit. Vergleiche Brustumfang, Schulterbreite und Ärmellänge mit der Grössentabelle des Artikels, denn die Schnitte weichen je nach Lieferant ab.</li>
<li><strong>Stoff:</strong> Baumwolle fühlt sich weich an, Leinen ist luftig und knittert, Cord ist wärmer und robuster. Polyester-Mischungen sind meist bügelleicht. Die Zusammensetzung steht auf der Produktseite, soweit der Lieferant sie nennt.</li>
<li><strong>Kragen:</strong> Klassische Kragen passen zu Krawatte und Sakko, ein Stehkragen (Mandarin) wirkt lässiger.</li>
<li><strong>Anlass:</strong> Business-Hemden sind meist einfarbig oder fein gestreift. Karo, Hawaii-Muster und Kurzarm passen zur Freizeit.</li>
<li><strong>Pflege:</strong> Wasche Leinen und Baumwolle bei der Temperatur auf dem Etikett und hänge sie feucht auf, das erspart viel Bügeln.</li>
</ul>
<h3>Welche Hemden passen zu welcher Jahreszeit?</h3>
<p>Kurzarm und Leinen im Sommer, Cord und dickere Stoffe im Herbst. Dazu passen <a href="/collections/herren-jacken-winter">Jacken für Herren</a>, <a href="/collections/herren-t-shirts-print">T-Shirts mit Print</a> und <a href="/collections/herren-uhren">Herrenuhren</a>.</p>
""")

eintrag("allround-sportschuhe", "Allround-Sportschuhe für Alltag & Freizeit" + MARKE,
        "Allround-Sportschuhe für Alltag und Freizeit, für Damen, Herren und Kinder. Grösse, Material und Sohle erklärt. " + GRATIS, """
<h2>Allround-Sportschuhe: worauf es ankommt</h2>
<ul>
<li><strong>Einsatz:</strong> Diese Schuhe sind für Spaziergang, Alltag und leichtes Training gedacht. Für lange Läufe oder Ballsportarten gibt es spezielle Laufschuhe und Hallenschuhe.</li>
<li><strong>Grösse:</strong> Miss die Fusslänge am Nachmittag in Zentimetern und vergleiche sie mit der Grössentabelle des Artikels. Bei Kinderschuhen rechnest du etwa eine Daumenbreite Platz vor den Zehen ein, damit der Fuss wachsen kann.</li>
<li><strong>Obermaterial:</strong> Mesh ist luftig und leicht, geschlossenes Material hält Wind und Spritzwasser besser ab. Atmungsaktiv bedeutet nicht wasserdicht.</li>
<li><strong>Verschluss:</strong> Schnürsenkel passen sich genau an, Klettverschlüsse erleichtern Kindern das Anziehen, Slip-on-Modelle schlüpfst du ohne Binden an.</li>
<li><strong>Sohle:</strong> Eine weiche, flexible Sohle dämpft Schritte auf hartem Boden. Auf nassem Untergrund hilft ein deutliches Profil.</li>
</ul>
<h3>Gibt es Modelle für Damen, Herren und Kinder?</h3>
<p>Ja, alle drei Gruppen sind vertreten. Für eine engere Auswahl gehst du zu den <a href="/collections/damen-sportschuhe">Damen-Sportschuhen</a> oder den <a href="/collections/kinder-sneaker">Kinder-Sneakern</a>; passende Kleidung gibt es bei der <a href="/collections/herren-sportbekleidung">Herren-Sportbekleidung</a>.</p>
""")

eintrag("kissen", "Sofakissen & Zierkissen: Chenille & Baumwolle" + MARKE,
        "Sofakissen und Zierkissen aus Chenille, Baumwolle und Seide. Hülle oder Kissen, Grösse und Pflege im Überblick. " + GRATIS, """
<h2>Kissen und Zierkissen: worauf es ankommt</h2>
<ul>
<li><strong>Bezug oder Kissen mit Füllung:</strong> Manche Artikel sind nur die Hülle, andere kommen als fertiges Kissen. Was geliefert wird, steht in Titel und Beschreibung; bei einer Hülle brauchst du ein passendes Innenkissen.</li>
<li><strong>Grösse:</strong> Übliche Sofakissen messen 40 × 40 oder 50 × 50 Zentimeter, grössere Formate wie 70 × 70 Zentimeter wirken grosszügig. Für Hüllen wählst du die Füllung gern eine Nummer grösser, dann sieht das Kissen praller aus.</li>
<li><strong>Stoff:</strong> Chenille fühlt sich weich und samtig an, Baumwolle ist pflegeleicht, Seidenkissenbezüge sind glatt und für das Bett beliebt. Prüfe, ob der Bezug abnehmbar und waschbar ist.</li>
<li><strong>Motiv und Farbe:</strong> Uni-Farben beruhigen, Muster und Tier-Prints setzen Akzente. Zwei bis drei Kissen in verwandten Farben wirken stimmig.</li>
<li><strong>Verschluss:</strong> Ein verdeckter Reissverschluss ist unauffällig und erleichtert das Waschen.</li>
</ul>
<h3>Wie kombiniere ich Kissen auf dem Sofa?</h3>
<p>Mische unterschiedliche Grössen und Strukturen, bleibe aber bei einer Farbfamilie. Für ruhigen Schlaf findest du <a href="/collections/kopfkissen-nackenkissen">Kopf- und Nackenkissen</a>, für den Stuhl <a href="/collections/sitz-rueckenkissen">Sitz- und Rückenkissen</a>, weitere Heimtextilien bei den <a href="/collections/kissen-wohntextilien">Wohntextilien</a>.</p>
""")

eintrag("personalisierte-armbaender", "Armbänder mit Namen, Buchstaben & Gravur" + MARKE,
        "Armbänder mit Namen, Buchstaben oder Gravur als persönliches Geschenk. Material, Grösse und Personalisierung. " + GRATIS, """
<h2>Personalisierte Armbänder: worauf es ankommt</h2>
<ul>
<li><strong>Art der Personalisierung:</strong> Bei einem Namensarmband besteht der Name aus Buchstaben-Perlen oder Anhängern, bei einer Gravur wird Text in eine Platte oder in den Armreif eingraviert. Wie die Personalisierung entsteht und was du angeben kannst, steht auf der jeweiligen Produktseite.</li>
<li><strong>Material:</strong> Edelstahl ist robust und rostbeständig, Kupfer kann sich mit der Zeit verfärben, Leder wird mit dem Tragen weicher. Wer empfindlich auf Nickel reagiert, prüft die Materialangabe im Artikel.</li>
<li><strong>Grösse:</strong> Miss das Handgelenk mit einem Massband und gib ein bis zwei Zentimeter dazu. Armreifen sind starr, Gliederarmbänder und Modelle mit Verlängerungskette lassen sich anpassen.</li>
<li><strong>Zeichenzahl:</strong> Länge und Schriftart begrenzen, wie viel Text auf das Armband passt.</li>
<li><strong>Tragen:</strong> Salzwasser, Parfüm und Cremes setzen Schmuck zu; nimm ihn zum Schwimmen und Duschen ab, wenn der Artikel nichts anderes sagt.</li>
</ul>
<h3>Als Geschenk verschenken</h3>
<p>Ein Armband mit Initialen oder Datum ist ein persönliches Geschenk für Geburtstag, Jahrestag oder Weihnachten. Mehr Ideen findest du bei den <a href="/collections/personalisierte-ketten">personalisierten Ketten</a> und den <a href="/collections/geschenke-unter-50-franken">Geschenkideen für kleines Budget</a>.</p>
""")

eintrag("sitz-rueckenkissen", "Sitzkissen & Rückenkissen: Stuhl, Sofa, Auto" + MARKE,
        "Sitzkissen, Stuhlauflagen und Rückenkissen für Stuhl, Sofa und Auto. Füllung, Halt und Grösse im Vergleich. " + GRATIS, """
<h2>Sitzkissen und Rückenkissen: worauf es ankommt</h2>
<ul>
<li><strong>Zweck:</strong> Sitzauflagen polstern harte Stühle, Lendenkissen stützen den unteren Rücken im Büro, im Auto oder auf dem Sofa. Dreieckige Kissen eignen sich zum Anlehnen im Bett.</li>
<li><strong>Füllung:</strong> Memory Foam passt sich der Körperform an und federt langsam zurück, Schaumstoff und Watte sind weicher und leichter. Beim Sitzen auf Dauer hält Schaum die Form meist länger als lose Watte.</li>
<li><strong>Halt:</strong> Rutschschutz-Noppen oder Haltebänder verhindern, dass die Auflage vom Stuhl rutscht. Für Auto und Bürostuhl sind Bänder zum Befestigen praktisch.</li>
<li><strong>Grösse:</strong> Miss die Sitzfläche oder Rückenlehne aus und vergleiche mit den Massen im Artikel.</li>
<li><strong>Bezug:</strong> Abnehmbare und waschbare Bezüge halten das Kissen sauber.</li>
</ul>
<h3>Welches Kissen für welchen Platz?</h3>
<p>Für Büro und Auto passt ein flaches Sitzkissen mit Rückenstütze. Für Schlafzimmer und Sofa schaust du bei den <a href="/collections/kissen">Zier- und Sofakissen</a> oder den <a href="/collections/kopfkissen-nackenkissen">Kopf- und Nackenkissen</a> nach.</p>
""")

eintrag("kinder-sneaker", "Kinder-Sneaker: leicht & atmungsaktiv" + MARKE,
        "Kinder-Sneaker und Turnschuhe: leicht, atmungsaktiv, mit Klett oder Schnürung. Grösse, Sohle und Material. " + GRATIS, """
<h2>Kinder-Sneaker: worauf es ankommt</h2>
<ul>
<li><strong>Grösse und Wachstum:</strong> Miss die Fusslänge in Zentimetern und lass vorne etwa eine Daumenbreite Platz. Kinderfüsse wachsen schnell, prüfe die Passform alle paar Monate.</li>
<li><strong>Material:</strong> Mesh ist luftig und leicht, Canvas ist pflegeleicht und robust, geschlossene Modelle sind für kühlere Tage gedacht. Atmungsaktiv heisst nicht wasserdicht.</li>
<li><strong>Verschluss:</strong> Klettverschlüsse können schon kleine Kinder selbst bedienen, Schnürsenkel sitzen genauer und passen für ältere Kinder und Jugendliche.</li>
<li><strong>Sohle:</strong> Eine flexible, rutschfeste Sohle erleichtert Rennen und Spielen. Bei hohen Modellen (High-Top) stützt der Schaft den Knöchel.</li>
<li><strong>LED-Schuhe:</strong> Modelle mit Leuchteffekt laufen über einen Akku oder Batterien; wie sie aufgeladen werden, steht im Artikel.</li>
</ul>
<h3>Welche Schuhe brauchen Kinder im Alltag?</h3>
<p>Für Schule und Freizeit passen leichte Sneaker, für nasse Tage <a href="/collections/kinder-stiefel">Kinderstiefel</a>, für festliche Anlässe <a href="/collections/kinder-ballerinas">Ballerinas</a>. Sportschuhe für die ganze Familie findest du bei den <a href="/collections/allround-sportschuhe">Allround-Sportschuhen</a>.</p>
""")

eintrag("glaetteisen-locken-foehn", "Haarglätter, Lockenstäbe & Föhn kaufen" + MARKE,
        "Haarglätter, Lockenstäbe, Curler und Föhne für zuhause und unterwegs. Temperatur, Beschichtung und Stecker erklärt. " + GRATIS, """
<h2>Haarglätter, Lockenstab und Föhn: worauf es ankommt</h2>
<ul>
<li><strong>Haartyp und Temperatur:</strong> Feines Haar verträgt weniger Hitze als dickes. Starte mit einer niedrigen Stufe und erhöhe nur, wenn das Haar nicht mitmacht. Modelle mit mehreren Temperaturstufen sind flexibler.</li>
<li><strong>Beschichtung:</strong> Keramik- und Turmalinplatten verteilen die Wärme gleichmässiger als einfaches Metall. Was der Lieferant zur Beschichtung nennt, steht im Artikel.</li>
<li><strong>Funktionen:</strong> Ionen-Technik soll statische Aufladung verringern, Dampf-Modelle befeuchten das Haar beim Glätten. Das sind Herstellerangaben, die sich je nach Modell unterscheiden.</li>
<li><strong>Formen:</strong> Glätteisen gibt es für gerades Haar und für Wellen, Lockenstäbe für grosse oder enge Locken, automatische Curler wickeln die Strähne selbst ein. Multistyler wechseln Aufsätze für mehrere Looks.</li>
<li><strong>Sicherheit und Stecker:</strong> Abschaltautomatik und ein Hitzeschutz-Stand schützen vor Verbrennungen. Prüfe den Stecker: Euro-Flachstecker passen in Schweizer Steckdosen, Schuko-Stecker nicht ohne Adapter.</li>
</ul>
<h3>Wie schütze ich mein Haar vor Hitzeschäden?</h3>
<p>Trockne das Haar vor dem Glätten oder Locken, nutze ein Hitzeschutzspray und gehe pro Strähne nur einmal durch. Mehr Geräte zum Stylen stehen bei den <a href="/collections/haarstyling-geraete">Haarstyling-Geräten</a>.</p>
""")


# ───────────────────────── Prüfung ─────────────────────────
SIE = re.compile(r"\b(Sie|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihres|Ihnen)\b")
VERBOTEN = re.compile(r"hochwertig|perfekt|ideal|optimal|einzigartig|Premium|sorgt für|garantiert|Bestseller|heilt|lindert|Therapie|Sterilis|Desinfek|Ozon", re.I)
ZUSAGEN = re.compile(r"\bCHF\b|Werktag|Rückgabe|Lieferzeit|kostenlos|gratis|\d+\s*(Artikel|Produkte|Modelle)\b", re.I)


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.fehler = [], []
        self.leer = {"br", "img", "hr"}

    def handle_starttag(self, tag, attrs):
        if tag not in self.leer:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.fehler.append(f"</{tag}> passt nicht zu {self.stack[-1:] }")
        else:
            self.stack.pop()


# ───────────────────────── Batch 5 (05.12. mittags): Uhren — die Kategorie, aus der 4 der letzten 7 bezahlten Bestellungen stammen ─────────────────────────
# ANLASS: Betreiber «weiter»; gemessen 05.12.: #1048/#1050/#1053/#1054 sind Herrenuhren (CHF 29–36, Google-Gratis-Einträge/direkt); die Uhren-Hubs tragen
# 9–54 Wörter Text und keinen H2-Abschnitt. Fakten aus dem Export vom 04.12. (aktive Uhren-Titel): Quarz ist die häufigste Bauart, danach Automatik/mechanisch.
# Nichts über Marken, «Swiss made», Preise oder Werte, die der Lieferant nicht nennt. Gemessen wird am 19.12. (Task #84, jetzt auch diese Seiten).
# ⚠️ Herkunftsbezeichnung: «Swiss/Schweiz/Schweizer» darf an Uhren NICHT im Text, Titel oder Meta stehen (Swissness-Recht für Uhren; die Ware kommt von Lieferanten
# ausserhalb der Schweiz). Der Selbsttest erzwingt das für diese Handles; GSC zeigt «schweizer …»-Suchen, die auf diesen Seiten landen — sie werden nicht bedient.
UHREN_HANDLES = {"uhren", "herren-uhren", "uhren-damen", "damen-uhren", "chronographen-automatik", "herrenuhren-schmuck"}
eintrag("uhren", "Uhren für Damen & Herren: Quarz, Automatik" + MARKE,
        "Armbanduhren für Damen und Herren: Quarz, Automatik, Digital. Werk, Glas, Armband und Wasserdichtigkeit im Überblick. " + GRATIS, """
<h2>Uhren kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Werk:</strong> Quarzuhren laufen mit Batterie, gehen genau und brauchen kaum Pflege. Automatikuhren ziehen sich über die Bewegung des Handgelenks auf, mechanische Uhren werden von Hand aufgezogen. Digitaluhren und Smartwatches zeigen die Zeit auf einem Display.</li>
<li><strong>Glas:</strong> Mineralglas ist weit verbreitet, Saphirglas ist deutlich kratzfester. Welches Glas verbaut ist, steht beim Artikel, soweit der Lieferant es angibt.</li>
<li><strong>Gehäuse und Armband:</strong> Edelstahl ist robust, Leder fühlt sich angenehm an, mag aber kein Wasser, Silikon ist sportlich und wasserfest. Mesh-Bänder lassen sich oft stufenlos einstellen.</li>
<li><strong>Wasserdichtigkeit:</strong> Die Angabe in ATM oder Metern ist ein Prüfwert unter Laborbedingungen, keine Tauchtiefe für den Alltag. Bei 3 ATM genügen Regen und Händewaschen, zum Schwimmen braucht es mindestens 5 ATM. Drücker und Krone nie unter Wasser betätigen.</li>
<li><strong>Grösse:</strong> Miss deinen Handgelenkumfang und vergleiche ihn mit Gehäusedurchmesser und Armbandlänge. Sehr grosse Gehäuse wirken an schmalen Handgelenken schnell wuchtig.</li>
</ul>
<h3>Quarz oder Automatik?</h3>
<p>Quarz ist die unkomplizierte Wahl für jeden Tag. Automatikuhren gefallen allen, die ein sichtbares mechanisches Werk mögen; sie bleiben stehen, wenn sie einige Tage nicht getragen werden. Eine Auswahl findest du bei den <a href="/collections/chronographen-automatik">Chronographen und Automatikuhren</a>.</p>
<h3>Wo finde ich die passende Uhr?</h3>
<p>Für ihn gibt es die <a href="/collections/uhren-herren">Herrenuhren</a>, für sie die <a href="/collections/uhren-damen">Damenuhren</a>, für Anrufe und Fitnessdaten die <a href="/collections/smartwatches">Smartwatches</a>. Neue Bänder stehen unter <a href="/collections/uhrenarmbaender">Uhrenarmbänder</a>, eine Alternative aus Naturmaterial sind <a href="/collections/holzuhren">Holzuhren</a>.</p>
""")

eintrag("herren-uhren", "Herrenuhren: Quarz, Automatik, Chronograph" + MARKE,
        "Herrenuhren mit Quarz- oder Automatikwerk, Chronograph, Skelett und Sportuhren. Gehäuse, Band und Funktionen. " + GRATIS, """
<h2>Herrenuhr kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Stil:</strong> Flache Business-Uhren mit schlichtem Zifferblatt passen unter die Hemdmanschette, Sportuhren mit Silikonband und Leuchtzeigern vertragen Alltag und Freizeit. Vintage- und Retro-Modelle greifen klassische Formen auf.</li>
<li><strong>Werk:</strong> Die meisten Herrenuhren laufen mit Quarzwerk. Manche Automatik- und mechanischen Modelle zeigen ein offenes Zifferblatt oder einen Glasboden, durch den das Werk zu sehen ist.</li>
<li><strong>Gehäusedurchmesser:</strong> Üblich sind etwa 38 bis 46 Millimeter. Ab ungefähr 44 Millimetern wirkt eine Uhr an schmalen Handgelenken gross, flache Gehäuse tragen sich unauffälliger.</li>
<li><strong>Armband:</strong> Edelstahl ist robust und pflegeleicht, Leder wirkt klassisch und braucht Schutz vor Nässe, Silikon steckt Wetter und Schweiss weg. Bei vielen Uhren lässt sich das Band mit Federstegen wechseln; die Bandbreite am Gehäuse muss dann passen.</li>
<li><strong>Funktionen:</strong> Datum und Wochentag, Leuchtzeiger, Stoppfunktion oder Mondphase: Überlege vor dem Kauf, welche Anzeigen du im Alltag wirklich liest.</li>
</ul>
<h3>Welche Herrenuhr passt zu welchem Anlass?</h3>
<p>Fürs Büro eignen sich flache Quarzuhren mit Stahl- oder Lederband, für Sport und Outdoor robuste Modelle mit Silikonband. Wer Mechanik mag, schaut bei den <a href="/collections/chronographen-automatik">Chronographen und Automatikuhren</a> vorbei, wer Naturmaterial bevorzugt, bei den <a href="/collections/holzuhren">Holzuhren</a>.</p>
<h3>Wie passt die Uhr zum Handgelenk?</h3>
<p>Miss den Umfang mit einem Massband und prüfe, ob die Armbandlänge etwas Spielraum lässt. Noch mehr Modelle zeigt die Gesamtübersicht der <a href="/collections/uhren-herren">Herrenuhren</a>, Ersatzbänder stehen unter <a href="/collections/uhrenarmbaender">Uhrenarmbänder</a>.</p>
""")

eintrag("uhren-damen", "Damenuhren: Quarz, Edelstahl, Vintage & Strass" + MARKE,
        "Damenuhren: schlicht, elegant oder verspielt, mit Edelstahl-, Leder- oder Mesh-Band. Grösse und Material. " + GRATIS, """
<h2>Damenuhr kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Stil:</strong> Schlichte Modelle mit dünnem Gehäuse und klarem Zifferblatt passen zu Büro und Alltag, Vintage-Uhren mit eckigem Gehäuse und kleinem Zifferblatt wirken verspielt, Modelle mit Strasssteinen setzen am Abend einen Akzent.</li>
<li><strong>Gehäusegrösse:</strong> Damenuhren liegen meist bei etwa 24 bis 36 Millimetern Durchmesser. Kleine Gehäuse wirken zierlich, grössere im Boyfriend-Stil lassen sich besser ablesen.</li>
<li><strong>Armband:</strong> Edelstahl- und Mesh-Bänder sind pflegeleicht, Leder braucht Schutz vor Wasser, Silikon passt zum Sport. Viele Mesh-Bänder haben eine Schiebeschliesse und lassen sich stufenlos an die Handgelenkweite anpassen.</li>
<li><strong>Gold- und Roségoldtöne:</strong> Diese Farbtöne entstehen bei Uhren dieser Art meist durch eine Beschichtung. Die Angabe zum Material steht beim Artikel, soweit der Lieferant sie macht.</li>
<li><strong>Wasser:</strong> Für Händewaschen und Regen genügt meist eine einfache Wasserdichtigkeit, zum Schwimmen brauchst du eine höhere Angabe als beim Alltagsmodell.</li>
</ul>
<h3>Quarzuhr oder Smartwatch?</h3>
<p>Quarzuhren sind leicht, brauchen kein Aufladen und laufen mit einer Batterie oft ein bis zwei Jahre. Smartwatches zeigen Nachrichten und Fitnessdaten an, müssen aber regelmässig geladen werden; eine Übersicht gibt es bei den <a href="/collections/smartwatches">Smartwatches</a>.</p>
<h3>Gibt es noch mehr Damenuhren?</h3>
<p>Weitere Modelle in anderem Zuschnitt zeigen die <a href="/collections/damen-uhren">Damen-Uhren</a>, passende Ersatzbänder stehen unter <a href="/collections/uhrenarmbaender">Uhrenarmbänder</a>.</p>
""")

eintrag("damen-uhren", "Damen-Uhren nach Stil: schlicht, retro, Strass" + MARKE,
        "Damen-Uhren in schlichtem, retro oder glamourösem Stil. Metallfarbe, Armband und Gehäusegrösse wählen. " + GRATIS, """
<h2>Damen-Uhren nach Stil auswählen</h2>
<ul>
<li><strong>Schlicht und minimalistisch:</strong> Ein dünnes Gehäuse, ein ruhiges Zifferblatt ohne viele Zusatzanzeigen und ein Band in neutraler Farbe lassen sich zu fast jedem Outfit tragen.</li>
<li><strong>Vintage und Retro:</strong> Quadratische oder rechteckige Gehäuse, kleine Zifferblätter und feine Zeiger erinnern an frühere Jahrzehnte; Lederbänder in Braun, Schwarz oder Creme unterstreichen den Look.</li>
<li><strong>Strass und Glanz:</strong> Steine am Gehäuse oder Zifferblatt fangen das Licht, dazu passen Bänder aus Edelstahl oder Mesh. Ob Kristalle oder Glassteine verwendet werden, nennt die Produktbeschreibung, soweit der Lieferant es angibt.</li>
<li><strong>Metallfarbe abstimmen:</strong> Trägst du meist Silberschmuck, passt eine silberfarbene Uhr, bei Goldschmuck eine goldfarbene. Mischen geht, wirkt aber ruhiger, wenn ein Farbton überwiegt.</li>
<li><strong>Sport und Alltag:</strong> Silikonbänder und eine höhere Wasserdichtigkeit machen eine Uhr fürs Training tauglich, digitale Anzeigen helfen beim Stoppen.</li>
</ul>
<h3>Worauf achte ich beim Verschenken einer Damenuhr?</h3>
<p>Schau dir an, welche Metallfarbe und welche Gehäusegrösse die beschenkte Person sonst trägt, und halte dich lieber an einen schlichten Stil. Weitere Ideen stehen unter <a href="/collections/geschenke-unter-50-franken">Geschenkideen</a>.</p>
<h3>Wo gibt es mehr Auswahl?</h3>
<p>Die Übersicht der <a href="/collections/uhren-damen">Damenuhren</a> zeigt weitere Stile und Bänder, für Anrufe und Fitnessdaten gibt es die <a href="/collections/smartwatches">Smartwatches</a>, Ersatzbänder stehen unter <a href="/collections/uhrenarmbaender-smartwatch">Uhrenarmbänder und Smartwatch-Armbänder</a>.</p>
""")

eintrag("chronographen-automatik", "Chronographen & Automatikuhren: Ratgeber" + MARKE,
        "Chronographen, Automatik-, Skelett- und Taucheruhren: Stoppfunktion, Aufzug, Gangreserve und Pflege erklärt. " + GRATIS, """
<h2>Chronographen und Automatikuhren: worauf es ankommt</h2>
<ul>
<li><strong>Chronograph:</strong> Die Stoppfunktion wird über Drücker am Gehäuse gestartet, gestoppt und zurückgesetzt, kleine Zusatzzifferblätter zeigen Sekunden, Minuten oder Stunden der Messung. Chronographen gibt es mit Quarz- und mit mechanischem Werk.</li>
<li><strong>Automatikwerk:</strong> Ein Rotor zieht die Feder durch die Bewegung deines Handgelenks auf. Wird die Uhr einige Tage nicht getragen, bleibt sie stehen; dann Zeit und Datum neu einstellen und die Krone ein paar Mal drehen.</li>
<li><strong>Gangreserve:</strong> So heisst die Zeit, die eine aufgezogene Uhr ohne Tragen weiterläuft. Bei vielen Automatikwerken liegt sie bei etwa ein bis zwei Tagen; steht eine Angabe beim Artikel, stammt sie vom Lieferanten.</li>
<li><strong>Skelett und Tourbillon:</strong> Skelettuhren zeigen das Werk durch ein offenes Zifferblatt, ein Tourbillon ist ein drehender Käfig um die Hemmung. Was ein Artikel tatsächlich verbaut hat, steht in seiner Beschreibung.</li>
<li><strong>Taucheruhren:</strong> Taucheruhren haben meist eine drehbare Lünette für die Zeitmessung und eine höhere Wasserdichtigkeit. Welcher Wert gilt, nennt die Produktseite.</li>
</ul>
<h3>Wie genau geht eine mechanische Uhr?</h3>
<p>Mechanische Uhren weichen im Alltag stärker vom exakten Gang ab als Quarzuhren. Das ist normal und kein Defekt, denn Lage, Temperatur und Tragedauer verändern den Gang.</p>
<h3>Wie pflege ich eine Automatikuhr?</h3>
<p>Trage sie regelmässig, halte sie von starken Magneten wie Lautsprechern fern, vermeide harte Stösse und wische das Gehäuse mit einem weichen Tuch ab. Wer lieber ohne Aufziehen auskommt, findet Quarzmodelle bei den <a href="/collections/uhren-herren">Herrenuhren</a>.</p>
""")

eintrag("herrenuhren-schmuck", "Herrenuhren & Schmuck: Quarz, Automatik, Sport" + MARKE,
        "Herrenuhren und Herrenschmuck: Quarz, Automatik, Sport, dazu Ringe. Tipps zu Stil, Metallfarbe und Anlass. " + GRATIS, """
<h2>Herrenuhren und Schmuck kombinieren</h2>
<ul>
<li><strong>Die Uhr zuerst:</strong> Wähle die Uhr als Hauptstück und stimme Ringe und Armbänder darauf ab. Eine auffällige Uhr verträgt dezenten Schmuck, eine schlichte Uhr einen markanteren Ring.</li>
<li><strong>Metallfarbe:</strong> Silberfarbene Gehäuse passen zu Edelstahlschmuck, goldfarbene zu Goldtönen, schwarze Gehäuse zu mattem Schwarz oder Stahl. Mehr als zwei Metallfarben gleichzeitig wirken schnell unruhig.</li>
<li><strong>Anlass:</strong> Fürs Büro eine flache Quarzuhr mit Stahl- oder Lederband, für Sport und Freizeit eine robuste Uhr mit Silikonband, für besondere Tage ein Modell mit sichtbarem Automatikwerk.</li>
<li><strong>Bänder:</strong> Ein Lederarmband am Handgelenk und ein Uhrenband sollten sich in Farbe und Oberfläche vertragen, etwa braunes Leder zu braunem Uhrenband.</li>
<li><strong>Gewicht:</strong> Uhr und Armband sitzen am selben Handgelenk; rechne Breite und Gewicht zusammen, damit nichts drückt oder verrutscht.</li>
</ul>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Quarz- und Sportmodelle stehen bei den <a href="/collections/uhren-herren">Herrenuhren</a>, Mechanik bei den <a href="/collections/chronographen-automatik">Chronographen und Automatikuhren</a>, Naturmaterial bei den <a href="/collections/holzuhren">Holzuhren</a>, dazu passen <a href="/collections/herrenringe">Herrenringe</a> und Ersatzbänder unter <a href="/collections/uhrenarmbaender">Uhrenarmbänder</a>.</p>
""")


# ───────────────────────── Batch 6 (05.12. nachmittags): Kategorien, in denen verkauft wurde und der Kopftext dünn ist ─────────────────────────
# ANLASS: Betreiber «weiter toller machen»; Abgleich der 38 bezahlten Bestellungen (03.07.–04.12.) mit den Kollektionstexten: Uhren 6, Rizinus 5, Damenmode 4,
# Schmuck 3, Haustier 2 … — die Hubs `schmuck` (15 Wörter), `sub-armbaender` (17), `damen-kleider` (10), `damen-jacken-maentel` (18), `damen-jacken-winter` (11),
# `katzenwelt` (22), `haustier-hunde` (22), `nachtlichter-ambiente` (9), `raeucherwerk-duftoele` (9) tragen fast keinen Text. Fakten aus Titelhäufigkeiten (250er-Stichprobe je Kollektion).
# Leitplanken (im Selbsttest erzwungen): kein 925/Sterling/Echtsilber/Karat und keine Wirkversprechen bei Schmuck; keine Angst-/Stress-/Krankheits-Aussagen bei Tierseiten;
# keine Wellness-Versprechen bei Duft und Licht. Gemessen wird am 19.12. (Task #84).
SCHMUCK_HANDLES = {"schmuck", "sub-armbaender"}
TIER_HANDLES = {"katzenwelt", "haustier-hunde", "raeucherwerk-duftoele"}
WELLNESS_HANDLES = {"raeucherwerk-duftoele", "nachtlichter-ambiente"}

eintrag("schmuck", "Schmuck: Armbänder, Ketten, Ringe & Ohrringe" + MARKE,
        "Schmuck für Damen und Herren: Armbänder, Ketten, Ringe, Ohrringe und Broschen. Material, Verschluss und Grösse. " + GRATIS, """
<h2>Schmuck kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Material:</strong> Edelstahl und Titanstahl sind robust und bleiben im Alltag formstabil, Kupfer und Messing laufen mit der Zeit an. Vergoldete Stücke tragen nur eine dünne Schicht über einem anderen Metall, Zirkonia und Strass sind künstlich hergestellte Steine.</li>
<li><strong>Empfindliche Haut:</strong> Wer auf Metalle reagiert, achtet auf die Materialangabe beim Artikel und trägt neuen Schmuck zunächst nur kurz.</li>
<li><strong>Grösse:</strong> Bei Ringen zählt der Innenumfang, bei Armbändern der Handgelenkumfang plus ein bis zwei Zentimeter Spiel, bei Ketten die Länge vom Verschluss bis zum Anhänger. Verstellbare Modelle verzeihen kleine Abweichungen.</li>
<li><strong>Verschluss:</strong> Karabiner halten sicher, Magnetverschlüsse lassen sich einhändig schliessen, Schiebeknoten und Gliederverschlüsse erlauben eine stufenlose oder abgestufte Weite.</li>
<li><strong>Pflege:</strong> Parfum, Creme und Haarspray kommen vor dem Schmuck an den Körper. Nach dem Tragen mit einem weichen Tuch abwischen und die Stücke getrennt aufbewahren, damit sich nichts verkratzt.</li>
</ul>
<h3>Wie kombiniere ich Schmuck?</h3>
<p>Eine auffällige Kette verträgt dezente Ohrringe, mehrere schmale Armbänder wirken gestapelt besonders gut. Bleibe bei einer Metallfarbe, wenn du unsicher bist. Beliebte Rubriken sind <a href="/collections/sub-armbaender">Armbänder</a>, <a href="/collections/sub-halsketten">Halsketten</a>, <a href="/collections/sub-ringe">Ringe</a> und <a href="/collections/sub-ohrringe">Ohrringe</a>.</p>
<h3>Was passt für Herren und als Geschenk?</h3>
<p>Für ihn gibt es <a href="/collections/schmuck-herren-gruppe">Schmuck für Herren</a>, Namen und Buchstaben stehen bei den <a href="/collections/schmuck-personalisiert-gruppe">personalisierten Stücken</a>, Zusammengehöriges bei den <a href="/collections/schmuck-sets">Schmuck-Sets</a>. Zum sicheren Verwahren dient die <a href="/collections/schmuckaufbewahrung">Schmuckaufbewahrung</a>.</p>
""")

eintrag("sub-armbaender", "Armbänder für Damen & Herren: Leder, Edelstahl" + MARKE,
        "Armbänder für Damen und Herren aus Leder, Edelstahl, Titanstahl und Perlen. Verschluss, Länge und Material. " + GRATIS, """
<h2>Armband kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Material:</strong> Lederarmbänder fühlen sich weich an, mögen aber kein Wasser. Edelstahl- und Titanstahlarmbänder sind robust und pflegeleicht, Perlenarmbänder wirken zierlich und brauchen sanfte Behandlung. Vergoldete Stücke tragen nur eine dünne Schicht.</li>
<li><strong>Bauform:</strong> Ein Armreif ist starr und wird übergestreift oder seitlich aufgebogen, ein Gliederarmband passt sich der Bewegung an, geflochtene Armbänder lassen sich über Schiebeknoten verstellen.</li>
<li><strong>Länge:</strong> Miss dein Handgelenk mit einem Massband und rechne ein bis zwei Zentimeter dazu, damit das Armband locker sitzt. Verstellbare Modelle gleichen kleine Abweichungen aus.</li>
<li><strong>Verschluss:</strong> Karabiner und Klappverschluss halten sicher, Magnetverschlüsse lassen sich mit einer Hand schliessen.</li>
<li><strong>Stapeln:</strong> Mehrere schmale Armbänder in einer Metallfarbe wirken ruhig, unterschiedliche Materialien setzen bewusst Kontraste.</li>
</ul>
<h3>Welches Armband passt zu welchem Anlass?</h3>
<p>Schlichte Edelstahl- oder Lederbänder passen zum Alltag, Modelle mit Zirkonia oder Strass zum Abend, Armband-Sets zum Verschenken. Personalisierte Varianten stehen bei den <a href="/collections/personalisierte-armbaender">Armbändern mit Namen</a>, Lederbänder bei den <a href="/collections/lederarmbaender">Lederarmbändern</a>, Perlen bei den <a href="/collections/perlen-edelsteinarmbaender">Perlen- und Edelsteinarmbändern</a>.</p>
<h3>Wo finde ich mehr Schmuck?</h3>
<p>Alle Rubriken stehen in der Übersicht <a href="/collections/schmuck">Schmuck</a>; für Herren gibt es zusätzlich <a href="/collections/schmuck-herren-gruppe">Schmuck für Herren</a>, Glieder- und Tennisarmbänder stehen bei den <a href="/collections/gliederarmbaender">Gliederarmbändern</a>.</p>
""")

eintrag("damen-kleider", "Damenkleider: Midi, Maxi, Strick, Spitze, Abend" + MARKE,
        "Damenkleider als Mini, Midi und Maxi, aus Strick, Samt oder Spitze, mit V-Ausschnitt oder Puffärmeln. " + GRATIS, """
<h2>Damenkleid kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Länge:</strong> Minikleider enden oberhalb des Knies, Midikleider zwischen Knie und Wade, Maxikleider reichen bis zum Knöchel. Midi passt zu Stiefeln und Sneakern, Maxi zu flachen Sandalen und Absätzen.</li>
<li><strong>Schnitt:</strong> A-Linien-Kleider fallen locker ab der Taille, enge Bodycon-Modelle zeigen die Figur, Modelle mit Taillenbetonung strecken die Silhouette. Rüschen, Puffärmel und Off-Shoulder-Ausschnitte setzen Akzente an Schultern und Ärmeln.</li>
<li><strong>Stoff:</strong> Strick und Samt sind warm und eignen sich für Herbst und Winter, Leinen und leichte Webstoffe für den Sommer, Spitze für festliche Anlässe. Ob ein Stoff dehnbar ist, steht beim Artikel.</li>
<li><strong>Ausschnitt und Ärmel:</strong> Ein V-Ausschnitt streckt den Oberkörper optisch, lange Ärmel halten warm, ärmellose Kleider lassen sich mit Jacke oder Strickjacke kombinieren.</li>
<li><strong>Grösse:</strong> Vergleiche Brust-, Taillen- und Hüftumfang mit der Grössentabelle des Artikels. Bei engen Schnitten oder wenig dehnbaren Stoffen lohnt eine Nummer mehr.</li>
</ul>
<h3>Welches Kleid für welchen Anlass?</h3>
<p>Fürs Büro eignen sich schlichte <a href="/collections/damen-kleider-business">Business-Kleider</a>, für Feste <a href="/collections/damen-kleider-abend">Abendkleider</a> und <a href="/collections/damen-kleider-spitze">Spitzenkleider</a>, für warme Tage <a href="/collections/damen-kleider-sommer">Sommerkleider</a> und <a href="/collections/damen-kleider-blumen">Blumenkleider</a>.</p>
<h3>Wie trage ich ein Kleid im Winter?</h3>
<p>Strickkleider tragen sich mit blickdichten Strumpfhosen und Stiefeln, darüber passen ein <a href="/collections/damen-jacken-maentel-maentel">Mantel</a> oder eine <a href="/collections/damen-jacken-winter">Winterjacke</a>. Wärme bringen auch <a href="/collections/damen-kleider-strick">Strickkleider</a> und <a href="/collections/damen-pullover">Pullover</a>.</p>
""")

eintrag("damen-jacken-maentel", "Damenjacken & Mäntel: Trench, Steppjacke, Puffer" + MARKE,
        "Damenjacken und Damenmäntel: Trenchcoat, Steppjacke, Pufferjacke und Baumwollmantel. Jahreszeit, Länge, Passform. " + GRATIS, """
<h2>Damenjacke und Damenmantel kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Jahreszeit:</strong> Leichte Baumwolljacken und Trenchcoats begleiten Frühling und Herbst, gefütterte Mäntel, Steppjacken und Pufferjacken sind für kalte Tage gedacht.</li>
<li><strong>Füllung:</strong> Daunen und Kunstfaser wärmen, indem sie Luft einschliessen. Welche Füllung verwendet wird und wie schwer sie ist, steht beim Artikel, soweit der Lieferant es angibt.</li>
<li><strong>Länge:</strong> Kurze Jacken lassen viel Bewegungsfreiheit, mittellange und lange Mäntel schützen Oberschenkel und Knie vor Wind. Wer viel mit Velo oder Bus unterwegs ist, wählt eher kurz.</li>
<li><strong>Kapuze und Kragen:</strong> Eine Kapuze schützt Kopf und Hals, ein Stehkragen hält den Nacken warm, ein Fellkragen wirkt winterlich. Ob der Kragen abnehmbar ist, nennt die Beschreibung.</li>
<li><strong>Passform:</strong> Trägst du dicke Pullover unter der Jacke, wähle eine Nummer grösser. Ärmellänge und Schulterbreite zeigt die Grössentabelle.</li>
</ul>
<h3>Welche Jacke für welchen Zweck?</h3>
<p>Für kalte Wintertage gibt es <a href="/collections/damen-jacken-winter">Winterjacken und Daunenjacken</a>, klassisch zum Kleid passen <a href="/collections/damen-jacken-maentel-maentel">Mäntel</a>, sportlich-lässig wirken <a href="/collections/damen-jacken-kapuze">Jacken mit Kapuze</a>, als Zwischenschicht dienen <a href="/collections/damen-jacken-westen">Westen</a>.</p>
""")

eintrag("damen-jacken-winter", "Winterjacken Damen: Daunenjacke, Steppjacke" + MARKE,
        "Winterjacken für Damen: gefütterte Steppjacken, Daunenjacken und Pufferjacken mit Kapuze oder Stehkragen. " + GRATIS, """
<h2>Winterjacke für Damen: worauf es ankommt</h2>
<ul>
<li><strong>Wärme:</strong> Gefütterte und gepolsterte Jacken halten bei Frost warm, Daunen- und Pufferjacken fallen durch ihre Steppnähte auf. Für kurze Wege genügt eine leichtere Füllung, für lange Aufenthalte im Freien eine dickere.</li>
<li><strong>Schnitt:</strong> Kurze Steppjacken lassen sich leicht tragen und passen zu Hosen, längere Modelle decken Hüfte und Oberschenkel ab.</li>
<li><strong>Kapuze, Kragen, Bündchen:</strong> Kapuze und Stehkragen halten Wind vom Hals fern, elastische Bündchen und ein Saum mit Kordelzug verhindern, dass Kälte eindringt.</li>
<li><strong>Wetter:</strong> Wasserabweisende Oberstoffe schützen vor leichtem Regen und Schnee, ersetzen aber keine Regenjacke mit verschweissten Nähten. Die Angabe steht beim Artikel.</li>
<li><strong>Pflege:</strong> Gefütterte Jacken wäschst du nach Etikett im Schonprogramm und ohne Weichspüler; Daunenfüllungen trocknen am besten flach und werden zwischendurch aufgeschüttelt.</li>
</ul>
<h3>Wie viele Schichten passen unter die Jacke?</h3>
<p>Plane Platz für Pullover oder Strickjacke ein und prüfe die Brustweite in der Grössentabelle. Passende Oberteile findest du unter <a href="/collections/damen-pullover">Pullover und Strick</a>, die ganze Auswahl unter <a href="/collections/damen-jacken-maentel">Jacken und Mäntel</a>.</p>
""")

eintrag("katzenwelt", "Katzenzubehör: Geschirr, Pullover, Spielzeug" + MARKE,
        "Katzenzubehör: Geschirre, Leinen, Näpfe, Futterspender, Spielzeug und Pullover. Passform und Material im Überblick. " + GRATIS, """
<h2>Katzenzubehör kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Geschirr und Leine:</strong> Ein Katzengeschirr sitzt über Brust und Rücken, nicht am Hals. Es soll so eng sein, dass die Katze nicht herausschlüpft, und trotzdem zwei Finger zwischen Gurt und Körper lassen. Gewöhne die Katze zuerst in der Wohnung an das Geschirr.</li>
<li><strong>Näpfe:</strong> Keramik und Edelstahl lassen sich gut reinigen und kippen weniger leicht um als leichte Kunststoffnäpfe. Flache, breite Formen sind für viele Katzen bequemer.</li>
<li><strong>Futterspender:</strong> Automatische Futterspender geben Portionen zu festen Zeiten aus. Menge und Plan stellst du selbst ein; Füllmenge und Stromversorgung stehen beim Artikel.</li>
<li><strong>Spielzeug:</strong> Federn, Bälle und Spielzeuge mit Bewegung sprechen den Jagdinstinkt an. Spiele gemeinsam mit der Katze und räume kleine Teile nach dem Spiel weg.</li>
<li><strong>Kleidung:</strong> Pullover und Mäntel sind vor allem für haarlose oder sehr kurzhaarige Katzen gedacht, die schnell auskühlen. Probiere zuerst kurz, ob deine Katze Kleidung duldet.</li>
</ul>
<h3>Woran erkenne ich die richtige Geschirrgrösse?</h3>
<p>Miss den Brustumfang hinter den Vorderbeinen und vergleiche ihn mit der Grössentabelle des Artikels. Weitere Ideen stehen unter <a href="/collections/haustier-katzen">Katzen</a>, <a href="/collections/haustier-futter-naepfe">Futter und Näpfe</a> und <a href="/collections/tier-leinen-kleidung">Leinen, Geschirre und Tierkleidung</a>.</p>
""")

eintrag("haustier-hunde", "Hundezubehör: Pullover, Geschirr, Leine" + MARKE,
        "Hundezubehör: Pullover, Mäntel, Geschirre, Halsbänder und Leinen für kleine und grosse Hunde. Grösse und Material. " + GRATIS, """
<h2>Hundezubehör kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Grösse messen:</strong> Für Pullover und Mäntel zählen Rückenlänge, Brustumfang und Halsumfang. Vergleiche die Werte mit der Tabelle des Artikels, denn Hundegrössen fallen von Modell zu Modell verschieden aus.</li>
<li><strong>Geschirr oder Halsband:</strong> Ein Brustgeschirr verteilt den Zug auf Brust und Schultern und schont den Hals, ein Halsband passt zu Hunden, die ruhig an der Leine gehen. Miss vor dem Kauf Hals- und Brustumfang.</li>
<li><strong>Leine:</strong> Kurze Leinen geben Kontrolle im Strassenverkehr, Zugseile und längere Leinen mehr Freiraum auf Wiesen. Reflektierende Nähte erhöhen die Sichtbarkeit in der Dämmerung.</li>
<li><strong>Kälteschutz:</strong> Kleine, kurzhaarige und ältere Hunde frieren schneller; Pullover aus Wolle oder Strick und wattierte Mäntel halten warm, wasserdichte Modelle schützen vor Regen.</li>
<li><strong>Pflege:</strong> Die meisten Pullover und Geschirre lassen sich bei niedriger Temperatur waschen; die genauen Hinweise stehen beim Artikel.</li>
</ul>
<h3>Wie gewöhne ich meinen Hund an Kleidung?</h3>
<p>Beginne mit kurzen Spaziergängen und belohne ruhiges Verhalten. Sitzt ein Kleidungsstück zu eng oder scheuert es, nimm es ab. Mehr Auswahl findest du beim <a href="/collections/haustier-hund">Hunde-Zubehör</a>, Leinen und Geschirre bei <a href="/collections/tier-leinen-kleidung">Leinen, Geschirren und Tierkleidung</a>, Näpfe bei <a href="/collections/haustier-futter-naepfe">Futter und Näpfe</a> und Katzenbedarf unter <a href="/collections/haustier-katzen">Katzen</a>.</p>
""")

eintrag("nachtlichter-ambiente", "Nachtlichter: Sternenprojektor, LED & Touch" + MARKE,
        "Nachtlichter, Sternenhimmel-Projektoren und LED-Stimmungslichter mit USB, Touch oder Bluetooth. Lichtfarbe und Strom. " + GRATIS, """
<h2>Nachtlicht und Projektor kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Lichtfarbe:</strong> Warmweisses Licht wirkt gemütlich und blendet im Dunkeln weniger als kühles Weiss. Modelle mit mehreren Farben und Dimmstufen lassen sich der Stimmung anpassen.</li>
<li><strong>Projektion:</strong> Sternenhimmel-, Galaxie- und Aurora-Projektoren werfen Muster an Decke und Wand. Wie gross der Bereich ist und wie scharf das Bild wird, hängt vom Abstand zur Wand ab.</li>
<li><strong>Stromversorgung:</strong> Viele Modelle laufen per USB-Kabel, andere mit Akku. Bei Akku-Modellen steht die Ladezeit beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Bedienung:</strong> Touch-Steuerung, Fernbedienung oder Schalter am Gerät; ein Timer schaltet das Licht nach einer eingestellten Zeit aus, wenn das Modell einen hat.</li>
<li><strong>Zusatzfunktionen:</strong> Manche Nachtlichter haben einen Bluetooth-Lautsprecher und spielen Musik; ob das zutrifft, steht in der Beschreibung.</li>
</ul>
<h3>Wo stelle ich ein Nachtlicht am besten auf?</h3>
<p>Auf ein stabiles Möbel in Steckdosennähe, nicht abgedeckt durch Stoff oder Papier. Im Kinderzimmer führst du Kabel ausser Reichweite. Mehr Licht für Tisch und Schlafzimmer zeigen <a href="/collections/nachttischlampen">Nachttischlampen</a> und <a href="/collections/licht-nachtlicht-projektor">Nachtlicht und Projektoren</a>, eine grössere Auswahl steht unter <a href="/collections/sub-beleuchtung">Beleuchtung</a>.</p>
""")

eintrag("raeucherwerk-duftoele", "Räucherwerk & Duftöle: Räucherofen, Halter" + MARKE,
        "Räucherwerk, Räucherofen, Halter und Duftöle für Räume. Sicherer Umgang mit Feuer und Ölen im Überblick. " + GRATIS, """
<h2>Räucherwerk und Duftöle: worauf es ankommt</h2>
<ul>
<li><strong>Räuchergefässe:</strong> Keramik- und Marmoröfen halten die Hitze aus, Räucherstäbchenhalter fangen die Asche auf. Stelle Ofen und Halter auf eine feuerfeste Unterlage und lass brennendes Räucherwerk nie unbeaufsichtigt.</li>
<li><strong>Duftöle:</strong> Ätherische Öle sind stark konzentriert. Verwende sie nicht pur auf der Haut und nie im Mund; Flaschen gehören ausser Reichweite von Kindern und Haustieren.</li>
<li><strong>Diffusor:</strong> Für Duftöle eignen sich Diffusoren und Duftlampen mit Wasserschale; wie viele Tropfen ins Wasser gehören, steht in der Anleitung des Geräts.</li>
<li><strong>Raum:</strong> Lüfte nach dem Räuchern kurz durch. Wer auf Düfte oder Rauch empfindlich reagiert, wählt schwache Düfte oder verzichtet darauf.</li>
<li><strong>Haustiere:</strong> Manche Tiere reagieren empfindlich auf Düfte, besonders Katzen; setze Duftöle nicht dort ein, wo das Tier sich nicht entfernen kann.</li>
</ul>
<h3>Welche Geräte gehören dazu?</h3>
<p>Diffusoren und Luftbefeuchter mit Aromafunktion stehen unter <a href="/collections/sub-aroma-diffuser">Aroma und Diffuser</a>, <a href="/collections/aroma-diffuser-duftlampen">Aroma-Diffuser und Duftlampen</a> und <a href="/collections/luftbefeuchter-aroma">Luftbefeuchter mit Aroma-Funktion</a>.</p>
""")


# ───────────────────────── Batch 7 (05.12. abends): der Rest der Uhren-Hubs und weitere Kategorien mit Verkäufen ─────────────────────────
# ANLASS: Betreiber «weiter verbessern und so»; Task #90 (uhren-herren ohne Kaufberatung) + Hubs mit Verkäufen und dünnem Kopf (kuechenhelfer-vorrat 12 Wörter,
# kueche-kochen 19, hautpflege-skincare 32). Leitplanken im Selbsttest: Uhren nie Swiss/Schweiz (auch uhren-herren, dessen alte Meta «Schweizer Online-Shop» + «−10% mit Code»
# trug), Küche ohne Messer/Klingen (Klingen-Regel), Hautpflege ohne Wirk-/Heilaussagen. Gemessen wird am 19.12. (Task #84).
UHREN_HANDLES = UHREN_HANDLES | {"uhren-herren"}
KOSMETIK_HANDLES = {"hautpflege-skincare"}
KUECHE_HANDLES = {"kueche-kochen", "kuechenhelfer-vorrat"}

eintrag("uhren-herren", "Herrenuhren: Sport, Datum, Holz, Skelett" + MARKE,
        "Alle Herrenuhren im Überblick: Sport, Datum, Holz und Skelett. Funktionen, Zifferblatt und Armband erklärt. " + GRATIS, """
<h2>Herrenuhr auswählen: Funktionen und Anzeigen im Überblick</h2>
<ul>
<li><strong>Datum und Wochentag:</strong> Eine Datumsanzeige zeigt den Tag des Monats, bei manchen Uhren kommt der Wochentag dazu. Nach dem Batteriewechsel und nach Monaten mit weniger als 31 Tagen muss das Datum meist von Hand nachgestellt werden.</li>
<li><strong>Leuchtzeiger:</strong> Zeiger und Stundenmarken mit Leuchtmasse bleiben im Dunkeln ablesbar. Wie lange sie nachleuchten, hängt von der Masse ab und steht nur bei manchen Artikeln dabei.</li>
<li><strong>Chronograph und zweite Zeitzone:</strong> Ein Chronograph stoppt Zeiten, eine zweite Zeitzone zeigt die Uhrzeit an einem anderen Ort. Das Einstellen braucht etwas Übung; die Bedienung erklärt, soweit vorhanden, die Anleitung des Artikels.</li>
<li><strong>Zifferblattfarbe:</strong> Schwarze und dunkelblaue Blätter wirken vielseitig, weisse und silberne klassisch, grüne und braune Töne setzen einen Akzent. Die Gehäusefarbe sollte zu deinem Schmuck und zur Gürtelschnalle passen.</li>
<li><strong>Skelett und Holz:</strong> Skelettuhren zeigen Räder und Feder durch ein offenes Zifferblatt, Holzuhren setzen auf Naturmaterial und sind meist leichter als Modelle aus Edelstahl.</li>
</ul>
<h3>Wie lange hält die Batterie einer Quarzuhr?</h3>
<p>Je nach Modell etwa ein bis drei Jahre. Lass den Wechsel möglichst von einem Uhrmacher machen, besonders bei wasserdichten Uhren, denn nach dem Öffnen muss die Dichtung geprüft werden.</p>
<h3>Welche Uhr für den Alltag, welche für den Sport?</h3>
<p>Im Alltag passen schlichte Quarzuhren mit Stahl- oder Lederband, beim Sport robuste Modelle mit Silikonband und gut ablesbaren Zeigern. Eine ausführliche Kaufberatung steht bei den <a href="/collections/herren-uhren">Herrenuhren</a>, Mechanik bei den <a href="/collections/chronographen-automatik">Chronographen und Automatikuhren</a>, Naturmaterial bei den <a href="/collections/holzuhren">Holzuhren</a> und Anrufe am Handgelenk bei den <a href="/collections/smartwatches">Smartwatches</a>.</p>
""")

eintrag("kuechenhelfer-vorrat", "Küchenhelfer: Schneidebrett, Reibe, Sieb, Waage" + MARKE,
        "Küchenhelfer: Schneidebretter, Gemüseschneider, Reiben, Siebe, Küchenwaagen und Gewürzmühlen. Material und Pflege. " + GRATIS, """
<h2>Küchenhelfer kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Material:</strong> Holz und Bambus sehen warm aus und brauchen Pflege mit etwas Öl, Edelstahl ist robust und rostfrei, Silikon hält Hitze aus und schont Pfannen. Die Temperaturangabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
<li><strong>Schneidebrett:</strong> Ein rutschfester Fuss und eine Saftrille am Rand halten die Arbeitsfläche sauber. Für rohes Fleisch und für Gemüse verwendest du am besten getrennte Bretter.</li>
<li><strong>Gemüseschneider und Reiben:</strong> Ein Halter oder Fingerschutz hält die Hand vom Schneideeinsatz fern. Reinige die Einsätze direkt nach dem Gebrauch, damit nichts antrocknet.</li>
<li><strong>Küchenwaage:</strong> Mit der Tara-Funktion stellst du das Gewicht der Schale auf null. Achte auf die Tragkraft und darauf, ob die Waage Batterien braucht.</li>
<li><strong>Siebe, Abtropfgestelle, Gewürzmühlen:</strong> Je feiner die Maschen, desto weniger rutscht durch. Gewürzmühlen haben ein Mahlwerk aus Keramik oder Stahl, bei vielen lässt sich der Mahlgrad einstellen.</li>
</ul>
<h3>Wie pflege ich Holz und Bambus?</h3>
<p>Wasche Holz- und Bambusbretter von Hand, trockne sie sofort ab und reibe sie ab und zu mit Speiseöl ein. Die Spülmaschine lässt Holz quellen und reissen.</p>
<h3>Wo finde ich passende Ergänzungen?</h3>
<p>Aufbewahrung bieten <a href="/collections/vorratsdosen">Vorratsdosen</a> und <a href="/collections/kuechen-organizer">Küchen-Organizer</a>, weitere Helfer stehen unter <a href="/collections/kuechenhelfer">Küchenhelfer und Gadgets</a>, Pfannen und Töpfe bei <a href="/collections/pfannen-toepfe">Pfannen und Töpfen</a>, Geräte bei den <a href="/collections/kuechengeraete-alle">Küchengeräten</a>.</p>
""")

eintrag("kueche-kochen", "Kochgeschirr: Pfannen, Töpfe & Backformen" + MARKE,
        "Kochgeschirr und Küchenbedarf: Pfannen, Töpfe, Backformen und Küchengeräte. Material, Herdart und Pflege. " + GRATIS, """
<h2>Kochgeschirr kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Herdart:</strong> Auf Induktionsherden funktionieren nur Pfannen und Töpfe mit magnetischem Boden. Ob ein Artikel für Induktion geeignet ist, steht in der Beschreibung, soweit der Lieferant es angibt.</li>
<li><strong>Antihaft:</strong> Antihaftpfannen braten mit wenig Fett. Verwende Holz- oder Silikonwerkzeug, erhitze sie nicht leer und reinige sie von Hand, damit die Beschichtung lange hält.</li>
<li><strong>Edelstahl:</strong> Edelstahltöpfe sind robust und vertragen auch kräftiges Reinigen. Ein dicker Boden verteilt die Wärme gleichmässiger und lässt Speisen weniger anbrennen.</li>
<li><strong>Backformen:</strong> Silikonformen sind flexibel und lassen das Backgut leicht lösen, Metallformen bräunen stärker. Fette Metallformen vor dem Backen ein und lege Silikonformen auf ein Blech.</li>
<li><strong>Elektrische Geräte:</strong> Prüfe Leistung, Fassungsvermögen und Steckertyp beim Artikel und lies vor dem ersten Einsatz die Anleitung. Teile, die mit Lebensmitteln in Berührung kommen, werden nach jedem Gebrauch gereinigt.</li>
</ul>
<h3>Welche Pfanne passt zu meiner Küche?</h3>
<p>Für den Alltag genügt meist eine Bratpfanne mit Antihaftboden in einer Grösse, die zu deinem Herd passt; Woks brauchen eine kräftige Hitzequelle. Eine Übersicht bieten <a href="/collections/pfannen-woks">Pfannen und Woks</a>, <a href="/collections/pfannen-woks-antihaft">Antihaftpfannen</a> und <a href="/collections/toepfe-pfannen-backen">Töpfe, Pfannen und Backen</a>.</p>
<h3>Was brauche ich zum Backen?</h3>
<p>Backformen und Bleche stehen unter <a href="/collections/backformen-backbleche">Backformen und Backblechen</a>, Formen für Torten und Dekoration bei den <a href="/collections/kuechenformen-tortendeko">Küchenformen</a>; praktische Helfer findest du bei den <a href="/collections/kuechenhelfer">Küchenhelfern</a> und Geräte bei den <a href="/collections/kuechenmaschinen-geraete">Küchenmaschinen und Geräten</a>.</p>
""")

eintrag("hautpflege-skincare", "Hautpflege: Cremes, Masken, Pflege-Sets" + MARKE,
        "Hautpflege für Gesicht und Körper: Cremes, Masken, Pflege-Sets und Geräte. Hauttyp, Reihenfolge, Haltbarkeit. " + GRATIS, """
<h2>Hautpflege kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Hauttyp:</strong> Trockene, fettige, gemischte und empfindliche Haut verlangen unterschiedliche Texturen: Lotionen und Gele sind leichter, Cremes und Balsame reichhaltiger. Orientiere dich daran, was deine Haut im Alltag braucht.</li>
<li><strong>Inhaltsstoffe:</strong> Die Liste der Inhaltsstoffe steht beim Artikel, soweit der Lieferant sie angibt. Lies sie, wenn du auf bestimmte Stoffe wie Duftstoffe empfindlich reagierst.</li>
<li><strong>Erster Test:</strong> Trage ein neues Produkt zuerst an einer kleinen Stelle auf, etwa an der Innenseite des Unterarms, und warte einen Tag, bevor du es im Gesicht verwendest.</li>
<li><strong>Reihenfolge:</strong> Üblich ist reinigen, dann Gesichtswasser oder Serum, dann Creme; tagsüber kommt Sonnenschutz dazu. Für den Anfang genügen wenige Schritte.</li>
<li><strong>Haltbarkeit und Lagerung:</strong> Das Symbol mit dem offenen Tiegel zeigt, wie viele Monate ein Produkt nach dem Öffnen verwendbar ist. Lagere es kühl und trocken und entnimm Creme aus dem Tiegel mit sauberen Händen oder einem Spatel.</li>
</ul>
<h3>Pflege-Set oder Einzelprodukte?</h3>
<p>Pflege-Sets sind praktisch zum Einstieg und als Geschenk, Einzelprodukte lassen sich besser auf die eigene Haut abstimmen. Bei Reinigungs- und Massagegeräten gilt die Anleitung des Artikels, auf verletzter oder gereizter Haut setzt du sie nicht ein.</p>
<h3>Wo finde ich weitere Rubriken?</h3>
<p>Geräte stehen bei den <a href="/collections/hautpflege-tools">Hautpflege-Tools</a>, Cremes bei <a href="/collections/gesichtscreme-serum">Gesichtscreme und Serum</a>, Masken bei <a href="/collections/gesichtsmasken-peelings">Masken und Peelings</a>, Zusammengehöriges bei den <a href="/collections/hautpflege-sets">Hautpflege-Sets</a>.</p>
""")


# ───────────────────────── Batch 8 (06.12.2026): Luftreiniger & Klimageräte (Task #85, zweite Hälfte) ─────────────────────────
# ANLASS: Die Kollektion trug einen Kopf aus dem Altbestand («Für ein gesundes Raumklima … sorgen für frische, saubere Luft … HEPA-Filter gegen Staub & Pollen») und den SEO-Titel «… Klimageräte kaufen»;
# GEMESSEN 06.12.: 55 aktive Produkte (Regel Tag sort-klima), davon rund die Hälfte Mini-Geräte (USB, Auto, Halskette, Ionisator), 9 Heizlüfter, 4 Entfeuchter, 3 Kühlschrank-Geräte,
# KEIN Klimagerät und kein belegter HEPA-Filter im Titel. Der Text beschreibt, was im Regal steht, und verspricht keine Wirkung. Die Sicherheitshinweise der UV-C-/Gas-Geräte stehen seit
# 06.12. auf den Produktseiten (automation/ozon_sicherheit_0612.py); die Wörter Ozon/Sterilisation/Desinfektion bleiben hier verboten (VERBOTEN), darum «Gasabgabe».
LUFT_HANDLES = {"luftreiniger-klimageraete"}
LUFT_VERBOTEN = re.compile(r"Allergi|Asthma|Pollen|Viren|Keim|Bakter|Schadstoff|Formaldehyd|Gesundheit|gesund|saubere Luft|frische Luft|reinigt die Luft|Wohlfühl|Raumklima", re.I)

eintrag("luftreiniger-klimageraete", "Luftreiniger, Heizlüfter & Entfeuchter kaufen" + MARKE,
        "Luftreiniger mit Filter oder Ionisator, Entfeuchter und Heizlüfter. Raumgrösse, Filter und Sicherheit im Überblick. " + GRATIS, """
<h2>Luftreiniger, Entfeuchter und Heizlüfter: worauf es ankommt</h2>
<ul>
<li><strong>Filter oder Ionisator:</strong> Ein Gerät mit Filter saugt Raumluft an und führt sie durch HEPA- oder Aktivkohle-Filter. Ionisatoren, auch die kleinen Modelle als Halskette oder fürs Auto, haben keinen Filter und geben negative Ionen ab. Welche Technik ein Gerät nutzt, steht auf der Produktseite.</li>
<li><strong>Raumgrösse:</strong> Die Flächenangabe des Herstellers ist ein Richtwert. Ein USB-Mini-Gerät wirkt nur in unmittelbarer Nähe und reinigt kein ganzes Wohnzimmer.</li>
<li><strong>Filterwechsel:</strong> Filter nehmen Staub auf und müssen regelmässig gereinigt oder ersetzt werden. Ersatzfilter sind nur für das Gerät gedacht, das in der Artikelbezeichnung steht.</li>
<li><strong>Lautstärke:</strong> Am Bett und am Schreibtisch zählen niedrige Geräuschwerte. Die Angabe in Dezibel steht auf der Produktseite, wenn der Hersteller sie nennt.</li>
<li><strong>Entfeuchter:</strong> Kleine Entfeuchter sammeln das Wasser in einem Behälter, den du leeren musst. Das passt für Schrank, Bad oder Abstellraum, nicht für ein ganzes Haus.</li>
<li><strong>Heizlüfter:</strong> Leistung in Watt und Flächenangabe zeigen, wie gross der Raum sein darf. Achte auf Überhitzungsschutz und Kippschutz und stecke Heizgeräte direkt in die Wandsteckdose, nicht in eine Mehrfachsteckdose.</li>
</ul>
<h3>Ersetzt ein Luftreiniger das Lüften?</h3>
<p>Nein. Stosslüften tauscht die Raumluft vollständig aus, ein kleines Gerät verändert sie nur begrenzt. Plane ein Gerät als Ergänzung zum Lüften, nicht als Ersatz.</p>
<h3>Was gilt bei Geräten mit UV-C-Licht oder Gasabgabe?</h3>
<p>UV-C-Licht schädigt Augen und Haut, und Geräte, die Gase abgeben, reizen Atemwege und Augen. Bei solchen Geräten steht auf der Produktseite ein Sicherheitshinweis, soweit der Lieferant die Funktion angibt. Lies ihn vor dem ersten Einschalten, betreibe diese Geräte nur, wenn sich keine Menschen und keine Tiere im Raum befinden, und halte sie von Kindern fern. Duft und Feuchtigkeit findest du bei <a href="/collections/aroma-diffuser-duftlampen">Aroma-Diffusor und Duftlampen</a> und bei den <a href="/collections/luftbefeuchter-raumbefeuchter">Luftbefeuchtern</a>.</p>
""", kopf_alt="<p>Für ein gesundes Raumklima: <strong>Luftreiniger, Luftbefeuchter, Luftentfeuchter</strong> und Klimageräte sorgen für frische, saubere Luft mit der richtigen Feuchtigkeit. HEPA-Filter gegen Staub &amp; Pollen, Aroma-Diffuser für Wohlfühl-Momente – leise und smart steuerbar.</p>",
        kopf_neu="<p>Luftreiniger mit Filter oder Ionisator, kleine Luftentfeuchter und Heizlüfter für Zimmer, Schreibtisch und Auto.</p>")


# ───────────────────────── Batch 9 (06.12.2026 abends): drei Verkaufs-Hubs mit dünnem Kopf + acht grosse Elektronik-/Geräte-Seiten (Inventar-Punkt «seo_texte_weitere_duenne_seiten») ─────────────────────────
# ANLASS: Betreiber «mach du alle aufgaben für mich»; GEMESSEN 06.12. 22:55 UTC (Admin-API): 1'762 Kollektionen, 743 mit ≥ 30 Produkten und Text < 300 Zeichen, 278 mit ≥ 100 Produkten; davon 48 Elektronik/Geräte
# (Handle-Muster). Die Seiten mit den meisten Produkten kommen zuerst. Texte nach dem tatsächlichen Sortiment, gemessen am Export vom 06.12. 20:00 UTC (aktive Mitglieder je Regel, Stichwörter im Titel):
#   hautpflege-tools  648 aktive, davon 641 Typ «Hautpflege» (Cremes 62, Masken 103, Sets 98, Augen 43, Reinigung 36, Haar 34, Serum 27, Massage 60, LED 20) — KEIN reines Geräte-Regal, obwohl der alte Kopf «Tools … effektiv … revitalisierend … perfekt» sagte.
#   trends-gadgets  2'696 aktive (Typ Gadget 1'305, Elektronik 357, Beauty 125, Haustier 89 …) · viral-hits 1'189 aktive (Tag video-hit ODER hype-jetzt) — GEMESSEN: nur 3 von 100 «video-hit»-Artikeln und 4 von 65 «hype-jetzt»-Artikeln
#   tragen heute ein Video auf der Produktseite; «täglich neu kuratiert» stimmt höchstens für die ~66 hype-jetzt-Artikel. Darum beschreibt der Text die MARKIERUNG, nicht ein Video oder eine tägliche Auswahl.
# Köder im Selbsttest: der alte viral-hits-Kopf (täglich/kuratiert/Bestenliste) und der alte hautpflege-tools-Kopf (effektiv/perfekt/revitalisierend) MÜSSEN an den Regeln anschlagen.
KOSMETIK_HANDLES = KOSMETIK_HANDLES | {"hautpflege-tools"}
KUECHE_HANDLES = KUECHE_HANDLES | {"kuechenmaschinen-geraete"}
HUB_HANDLES = {"trends-gadgets", "viral-hits"}
HUB_VERBOTEN = re.compile(r"täglich|wöchentlich|kuratiert|meistverkauft|angesagt|TikTok|Instagram|Bestenliste|beliebt|in aller Munde|viral(?:e|en|er)? im Netz|Hype", re.I)
SPIEL_HANDLES = {"spass-elektronik", "hightech-gadgets"}
SPIEL_VERBOTEN = re.compile(r"kindersicher|CE-?(?:geprüft|zertifiziert|Kennzeichen)|TÜV|ungiftig|schadstofffrei|sicher für Kinder|geprüfte Sicherheit|pädagogisch wertvoll|fördert die Entwicklung", re.I)
LICHT_HANDLES = {"lampen-leuchten"}
LICHT_VERBOTEN = re.compile(r"Augenschon|Augenpflege|augenfreundlich|flimmerfrei|Schlafqualität|Gesundheit|Wohlbefinden|Konzentration|Stress|beruhig|Entspann|Melatonin|Biorhythmus|Tageslicht", re.I)
AUDIO_HANDLES = {"elektronik-audio"}
AUDIO_VERBOTEN = re.compile(r"kristallklar|glasklar|Studioqualität|Hi-?Res|HiFi|bester Klang|Premium-Sound|Raumklang|Konzertqualität|verlustfrei", re.I)

eintrag("hautpflege-tools", "Hautpflege & Pflegegeräte: Cremes, Masken, LED" + MARKE,
        "Cremes, Seren, Masken, Pflege-Sets und Pflegegeräte wie LED-Masken und Augenmassage. Hinweise zur Anwendung. " + GRATIS, """
<h2>Hautpflege und Pflegegeräte: worauf es ankommt</h2>
<ul>
<li><strong>Produkte oder Geräte:</strong> Auf dieser Seite stehen beide. Cremes, Seren, Masken und Reiniger trägst du auf die Haut auf, Geräte wie Reinigungsbürsten, Massagegeräte, LED-Masken und Mikrostrom-Geräte laufen mit Strom oder Akku. Die Rubriken unten grenzen die Auswahl ein.</li>
<li><strong>Pflege-Sets:</strong> Sets bündeln mehrere Produkte für den Einstieg oder als Geschenk. Welche Teile dazugehören und wie viel Inhalt sie haben, steht beim Artikel.</li>
<li><strong>Reinigungsgeräte:</strong> Bürsten und Ultraschall-Reiniger unterstützen die Gesichtsreinigung mit Vibration oder Schall. Bei empfindlicher Haut sind weiche Aufsätze und kurze Anwendungen die vorsichtigere Wahl.</li>
<li><strong>Massagegeräte:</strong> Augen-, Gesichts- und Kopfhautgeräte arbeiten mit Vibration, Wärme oder Rotlicht. Welche Funktionen ein Gerät hat, steht in der Beschreibung; Akku oder Netzbetrieb und Ladezeit prüfst du vor dem Kauf.</li>
<li><strong>LED-Masken und Mikrostrom:</strong> Beides sind Elektrogeräte mit Sicherheitshinweisen in der Anleitung. Bei Herzschrittmacher, Schwangerschaft, Epilepsie oder Hauterkrankungen sprichst du vor dem ersten Einsatz mit einer Ärztin oder einem Arzt.</li>
<li><strong>Gua Sha und Roller:</strong> Das sind Handwerkzeuge ohne Strom aus Stein, Kunststoff oder Metall. Das Material steht beim Artikel, soweit der Lieferant es nennt.</li>
</ul>
<h3>Was gilt für die Anwendung von Geräten?</h3>
<p>Setze Geräte nur auf sauberer, unverletzter Haut ein, halte dich an die Zeiten der Anleitung und brich die Anwendung bei Rötung oder Unwohlsein ab. Reinige Bürstenköpfe und Aufsätze nach jedem Gebrauch und gib sie nicht an andere weiter.</p>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Produkte zum Auftragen stehen bei <a href="/collections/gesichtscreme-serum">Gesichtscreme, Serum und Öl</a>, <a href="/collections/gesichtsmasken-peelings">Masken und Peelings</a>, <a href="/collections/hautpflege-sets">Pflege-Sets</a>, <a href="/collections/sonnenschutz-braeunung">Sonnenschutz</a>, <a href="/collections/haarpflege-oele-shampoo">Haarpflege</a> und <a href="/collections/koerperpflege-bad">Körperpflege</a>. Geräte findest du bei den <a href="/collections/gesichtsreinigungsgeraete">Reinigungsgeräten</a>, <a href="/collections/led-masken-lichtgeraete">LED-Masken</a>, <a href="/collections/mikrostrom-lifting-geraete">Mikrostrom-Geräten</a>, <a href="/collections/augenmassagegeraete">Augenmassagegeräten</a> und bei <a href="/collections/gua-sha-gesichtsroller">Gua Sha und Gesichtsrollern</a>. Die grosse Übersicht steht bei <a href="/collections/hautpflege-skincare">Hautpflege und Skincare</a>.</p>
""", kopf_alt="<p>Entdecke bei LuxeStyle die innovative Welt der Hautpflege-Tools, die deine Beauty-Routine auf ein neues Level heben. Von effektiven Reinigungsgeräten bis hin zu revitalisierenden Massagetools findest du hier die perfekte Ergänzung für deine Gesichtscreme, Gesichtslotion oder dein Gesichtsserum. Vertraue auf LuxeStyle – wir bieten dir gratis Versand in der Schweiz ab CHF 50 und ein 30-tägiges Rückgaberecht.</p>",
        kopf_neu="<p>Hautpflege für Gesicht, Körper und Haar sowie Pflegegeräte: Cremes, Seren, Masken, Reinigung, Pflege-Sets, Reinigungsbürsten, Massagegeräte und LED-Masken.</p>")

eintrag("trends-gadgets", "Trends & Gadgets: Licht, Technik, Haustier" + MARKE,
        "Trend-Artikel aus vielen Bereichen: Licht, Technik, Haustier, Auto, Küche, Schmuck. Masse und Anschluss prüfen. " + GRATIS, """
<h2>Trends und Gadgets: so findest du das Passende</h2>
<ul>
<li><strong>Was hier steht:</strong> Diese Seite sammelt Artikel aus vielen Bereichen, die wir als Trend markiert haben: Licht und Lampen, Technik und Handy-Zubehör, Haustierbedarf, Auto, Küche und Haushalt, Schmuck, Uhren, Taschen und Fitness. Eine feste Kategorie gibt es hier nicht.</li>
<li><strong>Anschluss und Strom:</strong> Prüfe bei Technik, ob der Artikel zu deinem Gerät passt: USB-C, USB-A oder Batterie, mit oder ohne Netzteil. Was zum Lieferumfang gehört, steht beim Artikel.</li>
<li><strong>Masse:</strong> Fotos zeigen Gadgets oft in Grossaufnahme. Die Massangaben auf der Produktseite zeigen, wie gross ein Artikel wirklich ist, soweit der Lieferant sie nennt.</li>
<li><strong>Varianten:</strong> Farbe, Grösse oder Steckerform wählst du auf der Produktseite. Ändert sich der Preis mit der Variante, steht das dort.</li>
<li><strong>Alltagstauglichkeit:</strong> Ein Gadget lohnt sich, wenn du es regelmässig brauchst. Frage dich vor dem Kauf, wo es liegt und wie es betrieben wird, zum Beispiel per Akku, Batterie oder USB.</li>
</ul>
<h3>Wie komme ich zu einer engeren Auswahl?</h3>
<p>Tippe in der Suche den genauen Begriff ein, etwa «Galaxy Projektor» oder «Handyhalter Auto», oder nimm den Weg über eine Rubrik: <a href="/collections/elektronik-technik">Technik und Gaming</a>, <a href="/collections/sub-beleuchtung">Beleuchtung</a>, <a href="/collections/licht-nachtlicht-projektor">Nachtlicht und Projektoren</a>, <a href="/collections/handy-zubehoer">Handy-Zubehör</a>, <a href="/collections/smart-home-gadgets">Smart Home</a>, <a href="/collections/kameradrohnen-quadrocopter">Drohnen</a>, <a href="/collections/sub-haustier">Haustierwelt</a>, <a href="/collections/kuechenhelfer">Küchenhelfer</a> und <a href="/collections/wohnen-dekoration">Wohnen und Dekoration</a>.</p>
<h3>Wo sehe ich ganz neue Artikel?</h3>
<p>Neue Ware steht unter <a href="/collections/neu-eingetroffen">Neuheiten</a>, Artikel mit aktueller Trend-Markierung unter <a href="/collections/hype-jetzt">Gerade im Trend</a>.</p>
""")

eintrag("viral-hits", "Viral-Hits: Trend-Artikel aus allen Bereichen" + MARKE,
        "Trend-Artikel aus allen Bereichen: Haustier, Licht, Technik, Schmuck, Mode, Beauty. Masse und Lieferumfang prüfen. " + GRATIS, """
<h2>Viral-Hits: so liest du diese Auswahl</h2>
<ul>
<li><strong>Breite Mischung:</strong> Die Seite führt Artikel aus vielen Bereichen zusammen: Haustierbedarf, Licht und Lampen, Technik und Handy-Zubehör, Schmuck, Mode, Taschen, Beauty, Küche und Spielzeug. Was sie verbindet, ist die Markierung, nicht die Kategorie.</li>
<li><strong>Markierung ist kein Gütesiegel:</strong> Die Markierung ist ein Auswahlkriterium von uns und sagt nichts über Qualität oder Passform. Entscheidend sind die Angaben auf der Produktseite zu Material, Massen und Lieferumfang.</li>
<li><strong>Kleine Artikel in Nahaufnahme:</strong> Auf Fotos und in Kurzvideos wirken Gadgets oft grösser, als sie sind. Vergleiche die Massangaben mit dem, was du brauchst, bevor du bestellst.</li>
<li><strong>Strom und Zubehör:</strong> Bei Geräten stehen Anschluss, Akku oder Batterie und der Lieferumfang beim Artikel, soweit der Lieferant sie nennt. Ob ein Netzteil oder Kabel dabei ist, ist nicht bei jedem Artikel gleich.</li>
<li><strong>Kleidung und Schmuck:</strong> Bei Mode lohnt der Blick auf die Massangaben, weil Grössen je nach Hersteller unterschiedlich ausfallen. Bei Schmuck zählen Länge und Material.</li>
</ul>
<h3>Wo finde ich gezielt etwas?</h3>
<p>Nur die Artikel mit aktueller Trend-Markierung zeigt <a href="/collections/hype-jetzt">Gerade im Trend</a>, ganz neue Ware steht unter <a href="/collections/neu-eingetroffen">Neuheiten</a>. Nach Bereich geordnet geht es weiter bei <a href="/collections/sub-haustier">Haustierwelt</a>, <a href="/collections/sub-beleuchtung">Beleuchtung</a>, <a href="/collections/handy-zubehoer">Handy-Zubehör</a>, <a href="/collections/schmuck">Schmuck</a>, <a href="/collections/beauty-pflege">Beauty und Pflege</a> und <a href="/collections/elektronik-technik">Technik und Gaming</a>.</p>
""", kopf_alt="<p><strong>Was gerade läuft.</strong> Diese Reihe wird täglich neu kuratiert: Produkte, die im Netz gerade auffallen — vom Mini-Beamer über LED-Deko bis zu Beauty-Geräten. Keine Bestenliste, sondern das, was diese Woche interessant ist.</p>",
        kopf_neu="<p>Hier führen wir Artikel aus allen Bereichen zusammen, die eine Trend- oder Video-Markierung tragen, von Haustierbedarf über Licht und Technik bis zu Schmuck, Mode und Beauty.</p>")

eintrag("spass-elektronik", "RC-Autos, Drohnen & Spass-Elektronik" + MARKE,
        "RC-Autos, Helikopter, Mini-Drohnen, Roboter und Retro-Konsolen. Reichweite, Akku und Altersangabe im Überblick. " + GRATIS, """
<h2>RC-Spielzeug und Spass-Elektronik: worauf es ankommt</h2>
<ul>
<li><strong>Steuerung und Reichweite:</strong> RC-Fahrzeuge, Helikopter und Drohnen lenkst du per Fernsteuerung oder Handy-App. Die Reichweite im Datenblatt gilt im freien Gelände ohne Hindernisse, drinnen ist sie kürzer. Die Zahl der Kanäle zeigt, wie viele Bewegungen sich steuern lassen.</li>
<li><strong>Akku und Spielzeit:</strong> Bei kleinen Modellen ist die Spielzeit pro Ladung oft kurz und liegt unter der Ladezeit. Ein zweiter Akku verlängert den Spass, wenn für das Modell einer erhältlich ist.</li>
<li><strong>Batterien für den Sender:</strong> Fernsteuerungen brauchen häufig eigene Batterien, die nicht jedem Artikel beiliegen. Was im Lieferumfang steckt, steht beim Artikel.</li>
<li><strong>Untergrund:</strong> Autos mit kleinen Rädern kommen auf Teppich und Wiese schlecht voran, grössere Räder und Federung meistern Gelände besser. Helikopter und Mini-Drohnen fliegst du in grossen Räumen oder draussen bei Windstille.</li>
<li><strong>Roboter und Bausätze:</strong> Programmierbare Roboter und Baustein-Sets mit Motor eignen sich zum Basteln und für erste Programmierschritte. Ob Steine zu anderen Systemen passen, steht nur dort, wo der Lieferant es angibt.</li>
<li><strong>Retro-Konsolen:</strong> Geräte mit eingebauten Spielen schliesst du meist per Kabel an den Fernseher an. Prüfe den Anschluss, ob Controller dabei sind und wie das Gerät Strom bekommt.</li>
</ul>
<h3>Ab welchem Alter?</h3>
<p>Die Altersangabe steht beim Artikel, soweit der Lieferant sie nennt. Kleinteile, Knopfzellen und Magnete sind für kleine Kinder eine Verschluckungsgefahr, halte sie von Kindern unter drei Jahren fern. Bei Helikoptern und Drohnen gilt Abstand zu Gesichtern, weil die Rotoren sich schnell drehen.</p>
<h3>Gilt für Drohnen mit Kamera etwas Besonderes?</h3>
<p>Ja, dafür gibt es Registrierungs- und Betriebsregeln; Einzelheiten stehen bei den <a href="/collections/kameradrohnen-quadrocopter">Drohnen</a>. Weitere Rubriken: <a href="/collections/spielzeug-roboter">Roboter und RC-Tiere</a>, <a href="/collections/bausaetze-roboter-technik">Roboter- und Technik-Bausätze</a> und <a href="/collections/konsolen-zubehoer">Konsolen und Zubehör</a>.</p>
""")

eintrag("elektronik-kleinteile", "Elektronik-Zubehör: Adapter, Kabel, Lader" + MARKE,
        "Adapter, Kabel, Ladegeräte, Powerbanks, Batterien und Reiseadapter. Anschluss und Leistung vor dem Kauf prüfen. " + GRATIS, """
<h2>Elektronik-Zubehör und Kleinteile: so wählst du den richtigen Helfer</h2>
<ul>
<li><strong>Anschluss zuerst:</strong> Schau vor dem Kauf auf den Anschluss am Gerät, etwa USB-C, Micro-USB oder Lightning beim Handy, USB-A oder USB-C bei Netzteilen und Hubs. Ein Adapter verbindet unterschiedliche Stecker, ändert aber nichts an der Leistung des Geräts.</li>
<li><strong>Laden:</strong> Ladegeräte, Ladestationen und Powerbanks unterscheiden sich in Leistung (Watt), Zahl der Anschlüsse und Kapazität (mAh). Zusammenhänge dazu stehen bei den Rubriken <a href="/collections/ladegeraete-netzteile">Ladegeräte und Netzteile</a> und <a href="/collections/powerbanks">Powerbanks</a>.</li>
<li><strong>Reiseadapter:</strong> Er passt nur die Steckerform an das Land an, nicht die Spannung. Ob ein Gerät die Netzspannung am Reiseziel verträgt, steht auf seinem Typenschild.</li>
<li><strong>Batterien und Akkus:</strong> Bauform (AA, AAA, Knopfzelle) und Spannung müssen zum Gerät passen, Akkus brauchen ein passendes Ladegerät. Leere Batterien gibst du bei einer Sammelstelle oder im Handel ab.</li>
<li><strong>Konsolen und PC:</strong> Adapter für Controller sowie Tastatur- und Maus-Adapter für Spielkonsolen funktionieren nur mit den Konsolen, die im Artikel genannt sind.</li>
<li><strong>Lieferumfang:</strong> Netzteil, Kabel oder Halterung liegen nicht jedem Artikel bei. Die Angabe steht beim Artikel, soweit der Lieferant sie nennt.</li>
</ul>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Kabellose Lader zeigt <a href="/collections/kabellos-laden">Kabelloses Laden</a>, Lader fürs Auto <a href="/collections/auto-ladegeraete">Auto-Ladegeräte</a>, Kabel und Stecker <a href="/collections/kabel-adapter">Kabel und Adapter</a> sowie <a href="/collections/ladekabel-datenkabel">Ladekabel und Datenkabel</a>. Weiter geht es bei <a href="/collections/usb-hubs-docks">USB-Hubs und Docks</a>, <a href="/collections/batterien-akkus">Batterien und Akkus</a> und <a href="/collections/konsolen-zubehoer-ladestationen">Konsolen-Zubehör und Ladestationen</a>.</p>
""")

eintrag("handy-laden", "Handy laden: Ladegeräte, Kabel & Wireless" + MARKE,
        "Ladegeräte, Ladekabel, Wireless-Lader und Auto-Lader fürs Handy. Anschluss, Leistung und Qi-Standard erklärt. " + GRATIS, """
<h2>Handy laden: welcher Weg passt zu dir?</h2>
<ul>
<li><strong>Am Schreibtisch oder Bett:</strong> Ein Netzteil mit Kabel lädt meist schneller als jede kabellose Lösung. Ladestationen für zwei oder drei Geräte sammeln Handy, Uhr und Ohrhörer an einem Platz.</li>
<li><strong>Kabellos mit Magnet:</strong> Magnetische Lader haften genau auf der Spule, wenn das Handy einen Magnetring hat oder eine passende Hülle trägt. Ohne Magnet muss das Handy mittig auf dem Pad liegen.</li>
<li><strong>Im Auto:</strong> Auto-Lader stecken im Anzünder und haben einen oder mehrere USB-Anschlüsse, manche laden das Handy kabellos in der Halterung.</li>
<li><strong>Unterwegs:</strong> Ohne Steckdose hilft eine Powerbank; die kleinen Modelle passen in die Jackentasche.</li>
<li><strong>Leistung:</strong> Je höher die Wattzahl, desto schneller kann ein Handy laden, sofern es diese Leistung annimmt. GaN-Lader sind bei gleicher Wattzahl handlicher.</li>
</ul>
<h3>Passt das Ladegerät zu meinem Handy?</h3>
<p>Entscheidend sind der Anschluss am Handy (USB-C, Lightning oder Micro-USB), die Ladeleistung, die dein Handy annimmt, und bei kabellosen Ladern der Qi-Standard. Das genaue Modell findest du in den technischen Angaben deines Geräts, und beim Artikel steht, für welche Geräte er gedacht ist.</p>
<h3>Nicht alles hier lädt Handys</h3>
<p>In dieser Auswahl stehen auch Lader für andere Geräte, etwa für Spielcontroller, Smartwatches, Akkus oder E-Scooter. Lies Titel und Beschreibung, bevor du bestellst. Genauer sortiert findest du <a href="/collections/ladegeraete-netzteile">Ladegeräte und Netzteile</a>, <a href="/collections/kabellos-laden-magnetisch">Magnetisch und MagSafe</a>, <a href="/collections/kabellos-laden-mehrfach">Mehrfach-Lader</a>, <a href="/collections/ladegeraete-gan-schnell">GaN und Schnellladen</a>, <a href="/collections/auto-ladegeraete">Auto-Ladegeräte</a>, <a href="/collections/ladekabel-datenkabel">Ladekabel</a> und <a href="/collections/powerbanks">Powerbanks</a>.</p>
""")

eintrag("elektronik-audio", "Kopfhörer & Bluetooth-Lautsprecher" + MARKE,
        "Kopfhörer, Ohrhörer und Bluetooth-Lautsprecher plus Zubehör. Passform, Akku und Wasserschutz erklärt. " + GRATIS, """
<h2>Kopfhörer und Lautsprecher: worauf es ankommt</h2>
<ul>
<li><strong>Bauform:</strong> In-Ear-Modelle sitzen im Gehörgang und schirmen je nach Sitz Umgebungslärm ab, Over-Ear-Kopfhörer umschliessen das Ohr. Open-Ear- und Knochenschall-Modelle lassen den Gehörgang frei, die Umgebung bleibt hörbar. Manche Sportmodelle haben Bügel oder Clips, die beim Laufen halten.</li>
<li><strong>Verbindung:</strong> Bluetooth arbeitet kabellos, ein Kabel braucht keinen Akku. Bei Bluetooth koppelst du das Gerät einmal mit dem Handy und lädst es vor dem Einsatz.</li>
<li><strong>Akku:</strong> Die Laufzeit steht beim Artikel, soweit der Lieferant sie nennt. Der Wert gilt bei mittlerer Lautstärke und sinkt bei hoher. Bei Ohrhörern verlängert eine Ladebox die Gesamtzeit.</li>
<li><strong>Mikrofon und Spiele:</strong> Wer telefoniert oder spielt, achtet auf ein eingebautes Mikrofon. Geräuschunterdrückung gibt es nur bei Modellen, die sie ausdrücklich nennen.</li>
<li><strong>Bluetooth-Lautsprecher:</strong> Die Wattzahl sagt wenig über die Lautstärke aus, wichtiger sind Bauform und Akku. Manche Modelle haben Licht, Wecker oder Radio. Für draussen zählt der Wasserschutz in Form der IP-Angabe, soweit der Lieferant sie nennt.</li>
<li><strong>Zubehör:</strong> Neben Geräten stehen hier Kopfhörer-Ständer, Hüllen, Abdeckungen und Reinigungssets.</li>
</ul>
<h3>Wie laut darf ich hören?</h3>
<p>Dauerhaft hohe Lautstärke schädigt das Gehör. Drehe lieber etwas leiser und mache Pausen. In lauter Umgebung neigt man zum Aufdrehen, das gilt besonders bei Open-Ear-Modellen.</p>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Ohrhörer stehen bei <a href="/collections/kopfhoerer-in-ear">In-Ear und Ohrhörer</a>, kabellose bei <a href="/collections/kopfhoerer-kabellos-bluetooth">Kabellos und Bluetooth</a>, Sport und Open-Ear bei <a href="/collections/kopfhoerer-sport-knochenschall">Sport, Open-Ear und Knochenschall</a>, zum Spielen bei den <a href="/collections/gaming-kopfhoerer-headsets">Gaming-Headsets</a>. Boxen zeigen die <a href="/collections/bluetooth-lautsprecher-boxen">Bluetooth-Lautsprecher</a>, für draussen die Rubrik <a href="/collections/lautsprecher-outdoor-wasserdicht">Outdoor und wasserdicht</a>. Mikrofone und Adapter: <a href="/collections/mikrofone-zubehoer">Mikrofone</a>, <a href="/collections/audio-zubehoer-adapter">Audio-Zubehör und Bluetooth-Adapter</a> und <a href="/collections/audio-zubehoer-kopfhoerer">Zubehör für Kopfhörer</a>.</p>
""")

eintrag("elektronik-laden", "Ladegeräte & Powerbanks: Leistung & Anschluss" + MARKE,
        "Ladegeräte, Powerbanks und Ladestationen für Handy, Uhr, Tablet und Laptop. Wie viel Leistung welches Gerät braucht. " + GRATIS, """
<h2>Ladegeräte und Powerbanks: Leistung und Kapazität verstehen</h2>
<ul>
<li><strong>Watt:</strong> Ohrhörer und Smartwatches brauchen nur wenige Watt, Handys und Tablets deutlich mehr, Notebooks oft 45 Watt und darüber. Das sind Richtwerte, massgebend ist die Angabe des Geräteherstellers.</li>
<li><strong>mAh und Wh:</strong> Die Kapazität einer Powerbank steht meist in mAh bei 3,7 Volt. Für den Vergleich mit Notebook-Akkus und für Flugregeln zählt die Wattstunde: mAh mal 3,7, geteilt durch 1000, ergibt Wh.</li>
<li><strong>Mehrere Anschlüsse:</strong> Bei Geräten mit mehreren Ausgängen teilt sich die Gesamtleistung auf. Sind zwei Anschlüsse belegt, kann jeder weniger liefern als der Spitzenwert auf der Packung.</li>
<li><strong>Kabellos oder mit Kabel:</strong> Kabellose Pads und Ladestationen sind bequem für Nachttisch und Schreibtisch. Gegenüber einem Kabel laden sie meist langsamer und werden dabei wärmer.</li>
<li><strong>Stationen für mehrere Geräte:</strong> Modelle von 2-in-1 bis 6-in-1 laden Handy, Uhr und Ohrhörer gemeinsam. Die Ladeflächen für Uhr und Ohrhörer müssen zu den Modellen passen.</li>
<li><strong>Solar und Spezialladegeräte:</strong> Solar-Lader taugen als Reserve im Freien. Ladegeräte für Akkus, Spielcontroller oder E-Scooter sind auf genau diese Geräte ausgelegt.</li>
</ul>
<h3>Wie rechne ich die Kapazität um?</h3>
<p>Eine Powerbank mit 10'000 mAh bei 3,7 Volt speichert 37 Wh. Beim Laden geht ein Teil als Wärme verloren, im Gerät kommt entsprechend weniger an.</p>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Ladegeräte zeigen <a href="/collections/ladegeraete-netzteile">Ladegeräte und Netzteile</a> und <a href="/collections/ladegeraete-gan-schnell">GaN und Schnellladen</a>, Reserve für unterwegs die <a href="/collections/powerbanks">Powerbanks</a> und die <a href="/collections/solar-panels-ladegeraete">Solar-Ladegeräte</a>. Kabellose Lösungen: <a href="/collections/kabellos-laden-mehrfach">Mehrfach-Lader</a> und <a href="/collections/kabellos-laden-magnetisch">Magnetisch und MagSafe</a>. Für Akkus und Spielcontroller gibt es die <a href="/collections/akku-ladegeraete">Akku-Ladegeräte</a> und die <a href="/collections/konsolen-zubehoer-ladestationen">Konsolen-Ladestationen</a>, fürs Auto die <a href="/collections/auto-ladegeraete">Auto-Ladegeräte</a>.</p>
""")

eintrag("hightech-gadgets", "Hightech: Drohnen, Kameras & Saugroboter" + MARKE,
        "Drohnen, Überwachungskameras, Saugroboter, VR-Brillen und Gimbals. Worauf du bei Technik-Gadgets achtest. " + GRATIS, """
<h2>Hightech und Gadgets: worauf es ankommt</h2>
<ul>
<li><strong>Drohnen:</strong> Drohnen bilden das grösste Regal. Mini-Drohnen mit fester Flughöhe eignen sich zum Üben, Modelle mit Kamera zeigen das Bild live auf dem Handy. Flugzeit und Reichweite stehen beim Artikel, soweit der Lieferant sie nennt, und gelten unter günstigen Bedingungen.</li>
<li><strong>Überwachungskameras:</strong> Achte auf Auflösung, Nachtsicht, Stromversorgung per Akku oder Netzteil und auf die App. Kameras im Aussenbereich brauchen Wetterschutz. Wer filmt, beachtet die Privatsphäre: Nachbargrundstücke und öffentliche Flächen gehören nicht ins Bild.</li>
<li><strong>Saugroboter:</strong> Prüfe Akkulaufzeit, Behältergrösse und ob das Gerät Teppich und Hartboden bewältigt. Bürsten und Filter nutzen sich ab; ob Ersatz zum Modell passt, steht nur dort, wo der Lieferant es angibt.</li>
<li><strong>VR-Brillen:</strong> Modelle für das Smartphone brauchen ein passendes Handy. Achte auf die Grösse des Handys, die Brille aufnimmt, und auf die Verstellung für Brillenträger.</li>
<li><strong>Gimbal und Zubehör:</strong> Ein Gimbal stabilisiert Handy oder Kamera beim Filmen. Taschen, Ersatzrotoren und Landeplätze sind Zubehör für Drohnen und stehen oft als eigener Artikel da.</li>
<li><strong>Lieferumfang:</strong> Akkus, Ladekabel und Fernsteuerung sind nicht bei jedem Artikel dabei. Die Angabe steht beim Artikel.</li>
</ul>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Drohnen zeigen <a href="/collections/kameradrohnen-quadrocopter">Drohnen</a> und <a href="/collections/drohnen-mit-kamera-4k">Drohnen mit Kamera</a>, Ersatzteile das <a href="/collections/drohnen-zubehoer-fpv">Drohnen-Zubehör</a>. Kameras und Sicherheit stehen bei den <a href="/collections/ueberwachungskameras">Überwachungskameras</a> und <a href="/collections/action-sport-wildkameras">Action-, Sport- und Wildkameras</a>. Weiter geht es bei <a href="/collections/staubsauger-saugroboter">Saugrobotern</a>, <a href="/collections/vr-brillen-headsets">VR-Brillen und Headsets</a> und den <a href="/collections/smart-home-gadgets">Smart-Home-Gadgets</a>.</p>
""")

eintrag("lampen-leuchten", "Tischlampen, Wandlampen & Leuchten" + MARKE,
        "Tischlampen, Nachttischlampen, Wandlampen und Deckenleuchten mit USB, Akku oder Netzstecker. Lichtfarbe und Stromart. " + GRATIS, """
<h2>Lampen und Leuchten kaufen: worauf es ankommt</h2>
<ul>
<li><strong>Bauform:</strong> Tisch- und Nachttischlampen stehen auf Möbeln, Wandlampen werden angebracht, Deckenleuchten hängen oder werden angeschraubt, Stehlampen brauchen Standfläche. Die Massangaben zeigen, ob die Lampe auf deinen Platz passt.</li>
<li><strong>Stromart:</strong> USB-Lampen laufen an Netzteil oder Powerbank, Akku-Modelle brauchen kein Kabel, andere haben einen Stecker. Lampen mit Festanschluss gehören in die Hand einer Elektrofachperson.</li>
<li><strong>Leuchtmittel:</strong> Bei vielen Lampen ist die LED fest eingebaut. Andere haben eine Fassung wie E27 oder E14, in die ein Leuchtmittel gehört. Ob eines dabei ist, steht beim Artikel.</li>
<li><strong>Lichtfarbe und Helligkeit:</strong> Warmweisses Licht wirkt gemütlich, neutralweisses sachlicher. Manche Lampen lassen sich dimmen oder wechseln die Farbe, was nur gilt, wo es der Artikel nennt.</li>
<li><strong>Bedienung:</strong> Schalter, Touch-Sensor oder Fernbedienung. Welche Art ein Modell hat, steht in der Beschreibung.</li>
<li><strong>Bad und Aussenbereich:</strong> Hier zählt die IP-Schutzart. Je höher die zweite Ziffer, desto besser der Schutz gegen Wasser.</li>
</ul>
<h3>Welche Lampe für welchen Raum?</h3>
<p>Fürs Bett passt eine Nachttischlampe mit warmem, möglichst dimmbarem Licht, auf Sofa oder Sideboard eine Tischlampe, im Flur eine Wandlampe. Im Kinderzimmer hältst du Kabel ausser Reichweite der Kinder.</p>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Tisch- und Standlampen zeigt <a href="/collections/tisch-nachttischlampen">Tischlampen und Stehlampen</a>, fürs Bett die <a href="/collections/nachttischlampen">Nachttischlampen</a>, für die Wand die <a href="/collections/wandleuchten">Wandleuchten</a> und für die Decke die <a href="/collections/deckenleuchten">Deckenleuchten und Pendelleuchten</a>. Zum Arbeiten gibt es <a href="/collections/schreibtischlampen">Schreibtischlampen</a>, für stimmungsvolles Licht die <a href="/collections/nachtlichter-ambiente">Nachtlichter</a> und unterwegs die <a href="/collections/taschenlampen-kopflampen">Taschenlampen</a>. Alles Licht steht unter <a href="/collections/sub-beleuchtung">Beleuchtung</a>.</p>
""")

eintrag("kuechenmaschinen-geraete", "Küchenmaschinen & Elektrogeräte" + MARKE,
        "Mixer, Entsafter, Fleischwolf, Nudelmaschine, Waffeleisen und mehr. Leistung, Reinigung und Platzbedarf. " + GRATIS, """
<h2>Küchenmaschinen und Elektrogeräte: worauf es ankommt</h2>
<ul>
<li><strong>Leistung und Lautstärke:</strong> Die Wattzahl zeigt, wie kräftig ein Gerät arbeitet. Mehr Leistung bedeutet meist auch mehr Lärm und Stromverbrauch. Für kleine Mengen reichen kompakte Geräte.</li>
<li><strong>Fassungsvermögen:</strong> Mixer, Entsafter und Zerkleinerer haben Behälter in unterschiedlicher Grösse. Orientiere dich an der Menge, die du üblicherweise verarbeitest.</li>
<li><strong>Entsafter oder Mixer:</strong> Ein Entsafter trennt Saft und Fasern, ein Mixer verarbeitet die ganze Frucht zu Smoothies oder Suppen.</li>
<li><strong>Spezialgeräte:</strong> Fleischwolf, Nudelmaschine, Eismaschine und Vakuumiergerät lohnen sich bei regelmässigem Gebrauch. Aufsätze und Zubehör stehen im Lieferumfang des Artikels, soweit der Lieferant sie nennt.</li>
<li><strong>Kleine Geräte für den Alltag:</strong> Waffeleisen, Sandwichmaker, Toaster, Reiskocher, Wasserkocher und Kaffeemaschinen brauchen Platz auf der Arbeitsfläche und eine Steckdose in der Nähe.</li>
<li><strong>Reinigung:</strong> Abnehmbare Teile lassen sich einfacher säubern. Eine Spülmaschinen-Eignung gilt nur, wenn der Artikel sie nennt.</li>
<li><strong>Sicherheit:</strong> Schalte das Gerät aus und ziehe den Netzstecker, bevor du Einsätze wechselst oder reinigst. Tauche die Motoreinheit nie ins Wasser und greife nie mit den Fingern in den Einfüllschacht.</li>
</ul>
<h3>Wo finde ich die einzelnen Rubriken?</h3>
<p>Mixer, Entsafter und Zerkleinerer zeigt <a href="/collections/mixer-entsafter-zerkleinerer">diese Rubrik</a>, Heissgetränke die <a href="/collections/wasserkocher-kaffeemaschinen">Wasserkocher und Kaffeemaschinen</a>. Zum Garen gibt es <a href="/collections/reiskocher-dampfgarer">Reiskocher und Dampfgarer</a> und <a href="/collections/fritteusen-kochfelder-oefen">Fritteusen, Kochfelder und Öfen</a>, fürs Frühstück <a href="/collections/waffeleisen-sandwichmaker-toaster">Waffeleisen, Sandwichmaker und Toaster</a>. Pasta, Eis und Snacks stehen bei den <a href="/collections/nudel-eis-snackmaschinen">Nudel-, Eis- und Snackmaschinen</a>. Die Gesamtübersicht bietet <a href="/collections/kuechengeraete-alle">Küchengeräte</a>, Ergänzungen die <a href="/collections/kuechengeraete-weitere">weiteren Küchengeräte</a>.</p>
""")


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def teile(html):
    """(Kopf, Schwanz) — Schwanz beginnt beim ersten Schutzblock."""
    m = TAIL_RE.search(html)
    i = m.start() if m else len(html)
    return html[:i], html[i:]


def einsetzen(alt, p):
    """Neuer descriptionHtml: Kopf (ggf. ersetzt) + Abschnitt + Schwanz unverändert. Fail-closed."""
    marke = re.match(r"<h2>.*?</h2>", p["html"]).group(0)
    if marke in alt:
        return alt                                        # schon eingebaut
    kopf, schwanz = teile(alt)
    if p["kopf_alt"]:
        if kopf.count(p["kopf_alt"]) != 1:
            raise ValueError(f"Kopf «{p['kopf_alt'][:40]}» steht {kopf.count(p['kopf_alt'])}× statt 1×")
        kopf = kopf.replace(p["kopf_alt"], p["kopf_neu"], 1)
    sep = "" if kopf.endswith("\n") or not kopf else "\n"
    neu = kopf + sep + p["html"] + ("\n" if schwanz and not schwanz.startswith("\n") else "") + schwanz
    if not neu.endswith(schwanz):
        raise ValueError("Schwanz nicht byte-gleich")
    return neu


def selbsttest():
    f, n = [], [0]

    def ok(name, bed):
        n[0] += 1
        if not bed:
            f.append(name)
    handles = [p["handle"] for p in PLAN]
    ok("Handles eindeutig", len(handles) == len(set(handles)))
    for p in PLAN:
        h, t = p["handle"], text(p["html"])
        w = len(t.split())
        ok(f"{h}: 120–420 Wörter ({w})", 120 <= w <= 420)
        ok(f"{h}: beginnt mit H2", p["html"].startswith("<h2>"))
        b = Balance(); b.feed(p["html"])
        ok(f"{h}: HTML ausgeglichen {b.fehler[:1]}{b.stack[:1]}", not b.fehler and not b.stack)
        alles = p["html"] + " " + (p["kopf_neu"] or "") + " " + (p["titel"] or "") + " " + (p["meta"] or "")
        ok(f"{h}: kein ß", "ß" not in alles)
        ok(f"{h}: kein «!»", "!" not in alles)
        ok(f"{h}: keine Sie-Form ({SIE.search(alles).group(0) if SIE.search(alles) else ''})", not SIE.search(alles))
        ok(f"{h}: keine Floskel/Heilsversprechen ({VERBOTEN.search(alles).group(0) if VERBOTEN.search(alles) else ''})", not VERBOTEN.search(alles))
        ok(f"{h}: keine Preis-/Liefer-/Mengenzusage im Text ({ZUSAGEN.search(p['html']).group(0) if ZUSAGEN.search(p['html']) else ''})", not ZUSAGEN.search(p["html"]))
        ok(f"{h}: kein Skript/Stil", not re.search(r"<script|style=", p["html"]))
        if h in UHREN_HANDLES:
            ok(f"{h}: keine Herkunftsangabe «Swiss/Schweiz» im Uhrentext", not re.search(r"\b(Swiss|Schweizer?|Schweiz)\b", alles, re.I))
        if h in SCHMUCK_HANDLES:
            ok(f"{h}: kein Echtmetall-/Wirkversprechen bei Schmuck", not re.search(r"925|Sterling|Echtsilber|Karat|Platin|Rheuma|Arthrose|Durchblutung|Schmerz|Heilstein|Energie", alles, re.I))
        if h in TIER_HANDLES:
            ok(f"{h}: keine Angst-/Stress-/Krankheitsaussage", not re.search(r"Angst|Stress|Krankheit|Schmerz|Verhaltens", alles, re.I))
        if h in KOSMETIK_HANDLES:
            ok(f"{h}: keine Wirk-/Heilaussage bei Hautpflege", not re.search(r"Falte|Akne|Entzünd|Ekzem|Heil|lindert|Narbe|Cellulite|entgift|Wirkung|wirkt|klinisch|dermatolog|garantiert|verjüng|straff|Collagen|Hyaluron|Anti-?Aging", alles, re.I))
        if h in KUECHE_HANDLES:
            ok(f"{h}: keine Messer/Klingen im Küchentext (Klingen-Regel)", not re.search(r"\bMesser|Klinge|Cutter|Beil\b|scharf", alles, re.I))
        if h in WELLNESS_HANDLES:
            ok(f"{h}: kein Wellness-/Gesundheitsversprechen", not re.search(r"Entspann|beruhig|Gesundheit|Konzentration|Wohlbefinden|Einschlaf|Aromatherap", alles, re.I))
        if h in LUFT_HANDLES:
            ok(f"{h}: kein Gesundheits-/Wirkversprechen bei Luftreinigern ({LUFT_VERBOTEN.search(alles).group(0) if LUFT_VERBOTEN.search(alles) else ''})", not LUFT_VERBOTEN.search(alles))
            ok(f"{h}: Sicherheitssatz zu UV-C und Gasabgabe steht im Text", "UV-C-Licht schädigt Augen und Haut" in p["html"] and "Sicherheitshinweis" in p["html"])
        # Batch 9 (06.12.2026): Regeln je Warengruppe; die Köder weiter unten müssen an jeder Regel anschlagen
        if h in HUB_HANDLES:
            sicht = " ".join([text(p["html"]), text(p["kopf_neu"] or ""), p["titel"] or "", p["meta"] or ""])     # sichtbarer Text: Linkadressen (/collections/hype-jetzt) zählen nicht
            ok(f"{h}: keine Kuratier-/Täglich-/Beliebtheitsaussage im Sammelregal ({HUB_VERBOTEN.search(sicht).group(0) if HUB_VERBOTEN.search(sicht) else ''})", not HUB_VERBOTEN.search(sicht))
        if h in SPIEL_HANDLES:
            ok(f"{h}: keine Sicherheits-/Prüfzeichen-Zusage bei Spielzeug und Drohnen ({SPIEL_VERBOTEN.search(alles).group(0) if SPIEL_VERBOTEN.search(alles) else ''})", not SPIEL_VERBOTEN.search(alles))
        if h in LICHT_HANDLES:
            ok(f"{h}: kein Gesundheits-/Augenversprechen bei Lampen ({LICHT_VERBOTEN.search(alles).group(0) if LICHT_VERBOTEN.search(alles) else ''})", not LICHT_VERBOTEN.search(alles))
        if h in AUDIO_HANDLES:
            ok(f"{h}: kein Klangversprechen bei Audio ({AUDIO_VERBOTEN.search(alles).group(0) if AUDIO_VERBOTEN.search(alles) else ''})", not AUDIO_VERBOTEN.search(alles))
        if h == "hautpflege-tools":
            ok(f"{h}: Kopf wurde ersetzt (der alte Werbekopf steht nicht mehr)", bool(p["kopf_alt"]) and "perfekte Ergänzung" not in (p["kopf_neu"] or ""))
            ok(f"{h}: Sicherheitssatz zu Herzschrittmacher/Schwangerschaft/Epilepsie steht im Text", all(x in p["html"] for x in ("Herzschrittmacher", "Schwangerschaft", "Epilepsie")))
        if h == "viral-hits":
            ok(f"{h}: Kopf wurde ersetzt (der alte «täglich kuratiert»-Kopf steht nicht mehr)", bool(p["kopf_alt"]) and "täglich" not in (p["kopf_neu"] or ""))
        for lh in re.findall(r'href="/collections/([a-z0-9\-]+)"', p["html"]):
            ok(f"{h}: Link-Handle «{lh}» nicht auf sich selbst", lh != h)
        ok(f"{h}: Links relativ", not re.search(r'href="https?:', p["html"]))
        if p["titel"]:
            ok(f"{h}: SEO-Titel ≤ 60 ({len(p['titel'])}) und mit Marke", len(p["titel"]) <= 60 and p["titel"].endswith(MARKE))
        if p["meta"]:
            ok(f"{h}: Meta 90–155 ({len(p['meta'])}) mit Versandsatz", 90 <= len(p["meta"]) <= 155 and p["meta"].endswith(GRATIS))
            # 06.12.2026 (Regel R6, kollektion_versprechen_s3.py): ein Gratis-/Versandfrei-Satz ohne Land ist für Liechtenstein falsch (immer CHF 14.90)
            ok(f"{h}: Meta nennt das Land beim Versandsatz", bool(re.search(r"\b(?:CH|Schweiz)\b", p["meta"][-60:])))
        ok(f"{h}: Kopf-Paar vollständig", bool(p["kopf_alt"]) == bool(p["kopf_neu"]))
    # Köder aus dem Echtfall vom 06.12.: der alte Kopf der Luftreiniger-Seite MUSS an der Luft-Regel anschlagen (sonst prüft sie nichts)
    alt_kopf = "<p>Für ein gesundes Raumklima: Luftreiniger sorgen für frische, saubere Luft. HEPA-Filter gegen Staub &amp; Pollen, Aroma-Diffuser für Wohlfühl-Momente.</p>"
    ok("Luft-Regel schlägt am alten Kopftext an (Köder)", bool(LUFT_VERBOTEN.search(alt_kopf)))
    ok("Luft-Regel lässt den ehrlichen Satz «Ergänzung zum Lüften» durch", not LUFT_VERBOTEN.search("Plane ein Gerät als Ergänzung zum Lüften, nicht als Ersatz."))
    # Köder Batch 9 (06.12.2026): jede neue Regel muss an ihrem Echtfall bzw. an einem Beispielsatz anschlagen, sonst prüft sie nichts
    alt_viral = "<p><strong>Was gerade läuft.</strong> Diese Reihe wird täglich neu kuratiert: Produkte, die im Netz gerade auffallen — vom Mini-Beamer über LED-Deko bis zu Beauty-Geräten. Keine Bestenliste, sondern das, was diese Woche interessant ist.</p>"
    ok("Hub-Regel schlägt am alten viral-hits-Kopf an (Köder)", bool(HUB_VERBOTEN.search(alt_viral)))
    ok("Hub-Regel lässt den ehrlichen Satz «Markierung ist kein Gütesiegel» durch", not HUB_VERBOTEN.search("Die Markierung ist ein Auswahlkriterium von uns und sagt nichts über Qualität."))
    alt_haut = "Entdecke die innovative Welt der Hautpflege-Tools, die deine Beauty-Routine auf ein neues Level heben. Von effektiven Reinigungsgeräten bis hin zu revitalisierenden Massagetools findest du die perfekte Ergänzung."
    ok("Allgemeine Floskelregel schlägt am alten hautpflege-tools-Kopf an (Köder «perfekte»)", bool(VERBOTEN.search(alt_haut)))
    ok("Kosmetik-Regel schlägt an «Anti-Falten … wirkt» an (Köder)", bool(re.search(r"Falte|Akne|Entzünd|Ekzem|Heil|lindert|Narbe|Cellulite|entgift|Wirkung|wirkt|klinisch|dermatolog|garantiert|verjüng|straff|Collagen|Hyaluron|Anti-?Aging", "Anti-Falten Maske wirkt verjüngend", re.I)))
    ok("Spielzeug-Regel schlägt an «kindersicher und TÜV-geprüft» an (Köder)", bool(SPIEL_VERBOTEN.search("Kindersicher und TÜV-geprüft")))
    ok("Spielzeug-Regel lässt «Verschluckungsgefahr … unter drei Jahren» durch", not SPIEL_VERBOTEN.search("Kleinteile sind für kleine Kinder eine Verschluckungsgefahr, halte sie von Kindern unter drei Jahren fern."))
    ok("Licht-Regel schlägt am Titel «LED Schreibtischlampe mit Augenpflege» an (Köder aus dem Sortiment)", bool(LICHT_VERBOTEN.search("LED Schreibtischlampe mit Augenpflege")))
    ok("Audio-Regel schlägt an «kristallklarer Klang in Studioqualität» an (Köder)", bool(AUDIO_VERBOTEN.search("Kristallklarer Klang in Studioqualität")))
    ok("Audio-Regel lässt «Geräuschunterdrückung nur bei Modellen, die sie nennen» durch", not AUDIO_VERBOTEN.search("Geräuschunterdrückung gibt es nur bei Modellen, die sie ausdrücklich nennen."))
    ok("Küche-Regel schlägt an «scharfe Klinge» an (Köder)", bool(re.search(r"\bMesser|Klinge|Cutter|Beil\b|scharf", "Fleischwolf mit scharfer Klinge", re.I)))
    ok("Titel aller Seiten sind eindeutig", len({p["titel"] for p in PLAN if p["titel"]}) == len([p for p in PLAN if p["titel"]]))
    # Sätze dürfen sich nicht seitenübergreifend wiederholen (Duplicate Content), ausser kurzen Standardsätzen
    sätze = {}
    for p in PLAN:
        for s in re.split(r"(?<=[.:])\s+", text(p["html"])):
            if len(s.split()) >= 12:
                sätze.setdefault(s, []).append(p["handle"])
    doppelt = {s: hs for s, hs in sätze.items() if len(hs) > 1}
    ok(f"keine doppelten langen Sätze: {list(doppelt.items())[:2]}", not doppelt)
    # teile()/einsetzen(): Schutzblöcke bleiben byte-gleich
    voll = '<p>Kopf.</p><p>🚚 Lieferzeit auf jeder Produktseite · X</p><!--gd2-->\n<!-- ls-verwandt --><p>V</p><!-- /ls-verwandt -->'
    k, s = teile(voll)
    ok("teile: Kopf = erster Absatz", k == "<p>Kopf.</p>")
    ok("teile: Schwanz ab Vertrauenszeile", s.startswith("<p>🚚 Lieferzeit") and s.endswith("<!-- /ls-verwandt -->"))
    k, s = teile('<p>Kopf.</p>\n<h2>Häufige Fragen</h2><h3>F</h3><p>A</p>\n<!-- ls-verwandt -->x<!-- /ls-verwandt -->')
    ok("teile: Schwanz ab FAQ", s.startswith("<h2>Häufige Fragen") and "ls-verwandt" in s)
    k, s = teile("<p>Nur Kopf.</p>")
    ok("teile: ohne Schutzblock = nur Kopf", s == "" and k == "<p>Nur Kopf.</p>")
    q = {"handle": "x", "titel": None, "meta": None, "html": "<h2>Neu</h2><p>Text.</p>", "kopf_alt": None, "kopf_neu": None}
    for alt in (voll, '<p>Kopf.</p>\n<h2>Häufige Fragen</h2><p>A</p>', "<p>Nur Kopf.</p>", "<p>Kopf.</p>\n<!-- ls-verwandt -->x<!-- /ls-verwandt -->"):
        neu = einsetzen(alt, q)
        ok(f"einsetzen: Schwanz byte-gleich ({alt[:25]!r})", neu.endswith(teile(alt)[1]) and neu.count("<h2>Neu</h2>") == 1 and neu.startswith(teile(alt)[0]))
        ok(f"einsetzen: zweiter Lauf unverändert ({alt[:25]!r})", einsetzen(neu, q) == neu)
    q2 = dict(q, kopf_alt="<p>Alt.</p>", kopf_neu="<p>Neu.</p>")
    ok("einsetzen: Kopf ersetzt", einsetzen("<p>Alt.</p>\n<!-- ls-verwandt -->x", q2).startswith("<p>Neu.</p>"))
    try:
        einsetzen("<p>Anders.</p>", q2)
        ok("einsetzen: fehlender Kopf wirft", False)
    except ValueError:
        ok("einsetzen: fehlender Kopf wirft", True)
    # Wächter-Bausteine
    ok("abschnitt_status ok", abschnitt_status("<h2>A</h2>x", "<h2>A</h2>") == "ok")
    ok("abschnitt_status fehlt", abschnitt_status("x", "<h2>A</h2>") == "fehlt")
    ok("abschnitt_status doppelt", abschnitt_status("<h2>A</h2><h2>A</h2>", "<h2>A</h2>") == "doppelt")
    ok("woerter_kopf zählt nur den Kopf", woerter_kopf("<p>eins zwei drei</p><h2>Häufige Fragen</h2><p>a b c d e</p>") == 3)
    ok("woerter_kopf ohne Schutzblock = alles", woerter_kopf("<p>eins zwei</p>") == 2)
    ok("schutz_verloren: nichts verloren", schutz_verloren("<p>x</p><!--gd2-->", "<p>y</p><!--gd2-->") == [])
    ok("schutz_verloren: gd2 weg", schutz_verloren("<p>x</p><!--gd2-->", "<p>y</p>") == ["<!--gd2-->"])
    ok("schutz_verloren: FAQ weg", "FAQ" in schutz_verloren("<h2>Häufige Fragen</h2><p>a</p>", "<p>b</p>"))
    ok("schutz_verloren: Block neu dazu ist kein Verlust", schutz_verloren("<p>x</p>", "<p>x</p><!-- ls-verwandt -->y<!-- /ls-verwandt -->") == [])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen, {len(PLAN)} Seiten)"))
    return 1 if f else 0


STAND = os.path.join(REPO, "dropship", "_elektronik_seo_stand.json")
BERICHT = os.path.join(REPO, "dropship", "ELEKTRONIK-SEO-0512.md")
SCHUTZ = ("<!--gd2-->", "<!-- ls-verwandt -->", "<!-- /ls-verwandt -->")
FAQ_RE = re.compile(r"<h2[^>]*>\s*Häufige Fragen")
THEMEN_RE = re.compile(r"Küchengeräte|Haushaltsgeräte|Putzen & Haushalt|Raumluft|Auto-Elektronik")
DUENN_WOERTER, DUENN_PRODUKTE = 60, 15


def abschnitt_status(html, marke):
    """'ok' | 'fehlt' | 'doppelt': der eigene H2 steht genau einmal."""
    n = (html or "").count(marke)
    return "ok" if n == 1 else ("fehlt" if n == 0 else "doppelt")


def woerter_kopf(html):
    """Wörter im Kopf (vor dem ersten Schutzblock) — Mass für «dünn»."""
    kopf, _ = teile(html or "")
    return len(text(kopf).split())


def schutz_verloren(vorher, jetzt):
    """Schutzblöcke, die im Altwert standen und jetzt seltener vorkommen."""
    weg = [k for k in SCHUTZ if (jetzt or "").count(k) < (vorher or "").count(k)]
    if len(FAQ_RE.findall(jetzt or "")) < len(FAQ_RE.findall(vorher or "")):
        weg.append("FAQ")
    return weg


Q = ('query($h:String!){ c:collectionByHandle(handle:$h){ id handle descriptionHtml seo{ title description } '
     'resourcePublicationsCount{ count } } }')
M = ('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id descriptionHtml seo{ title description } } '
     'userErrors{ field message } } }')


def norm(h):
    return re.sub(r">\s+<", "><", (h or "").strip())


def wache():
    """Nur lesend. Letzte Zeile «ELEKTRONIK-SEO: …» (⚠️/unklar fällt im Aufseher auf). Exit 0 = gelesen, 2 = unklar."""
    from datetime import datetime, timezone
    from kaufwille_zeile import gql
    print("START " + datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), flush=True)   # Aufseher-Konvention: START zuerst, FERTIG/PAUSE zuletzt (still_gestorben/absturz_nachholen)
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}

    def lesen(handles):
        aus = {}
        for i in range(0, len(handles), 15):
            blk = handles[i:i + 15]
            q = "query{" + " ".join(
                f'c{j}:collectionByHandle(handle:"{h}"){{ descriptionHtml seo{{ title description }} productsCount{{ count }} resourcePublicationsCount{{ count }} }}'
                for j, h in enumerate(blk)) + "}"
            r = gql(q)
            for j, h in enumerate(blk):
                aus[h] = (r or {}).get(f"c{j}")
        return aus
    try:
        live = lesen([p["handle"] for p in PLAN])
        sys.path.insert(0, HIER)
        from kollektion_accessoires_fix import _menu_lesen
        menu = _menu_lesen()
    except Exception as e:  # Netz/Zeitlimit: nie «0 Befunde» melden
        print(f"ELEKTRONIK-SEO: unklar ({type(e).__name__}: {str(e)[:120]})", flush=True)
        print("PAUSE Elektronik-SEO-Wache (Plan-Seiten/Menü nicht lesbar)", flush=True)
        return 2
    befunde, seo_abw, ok = [], [], 0
    for p in PLAN:
        h, c = p["handle"], live.get(p["handle"])
        if not c:
            befunde.append(f"{h}: Kollektion fehlt"); continue
        if (c["resourcePublicationsCount"] or {}).get("count", 0) < 1:
            befunde.append(f"{h}: nicht veröffentlicht"); continue
        marke = re.match(r"<h2>.*?</h2>", p["html"]).group(0)
        st = abschnitt_status(c["descriptionHtml"], marke)
        weg = schutz_verloren((ledger.get(h) or {}).get("descriptionHtml"), c["descriptionHtml"])
        if st != "ok":
            befunde.append(f"{h}: Abschnitt {st}")
        elif weg:
            befunde.append(f"{h}: Schutzblock verloren {weg}")
        else:
            ok += 1
        seo = c["seo"] or {}
        if (p["titel"] and seo.get("title") != p["titel"]) or (p["meta"] and seo.get("description") != p["meta"]):
            seo_abw.append(h)
    # noch dünne Elektronik-/Geräte-Kollektionen im Hauptmenü (Kandidaten für die nächste Runde)
    def gehen(items, pfad=()):
        for i in items:
            yield pfad + (i["title"],), i
            yield from gehen(i.get("items") or [], pfad + (i["title"],))
    plan_h = {p["handle"] for p in PLAN}
    kand = {}
    for pfad, i in gehen(menu["items"]):
        m = re.search(r"/collections/([a-z0-9\-]+)", i.get("url") or "")
        if m and m.group(1) not in plan_h and (pfad[0] == "Elektronik" or THEMEN_RE.search(" > ".join(pfad))):
            kand[m.group(1)] = " > ".join(pfad)
    try:
        lk = lesen(sorted(kand))
    except Exception as e:
        print(f"ELEKTRONIK-SEO: unklar (Kandidaten: {type(e).__name__}: {str(e)[:100]})", flush=True)
        print("PAUSE Elektronik-SEO-Wache (Kandidaten nicht lesbar)", flush=True)
        return 2
    duenn = sorted(((c["productsCount"]["count"], woerter_kopf(c["descriptionHtml"]), h) for h, c in lk.items()
                    if c and (c["resourcePublicationsCount"] or {}).get("count", 0) >= 1
                    and woerter_kopf(c["descriptionHtml"]) < DUENN_WOERTER and c["productsCount"]["count"] >= DUENN_PRODUKTE), reverse=True)
    stand = {"zeit": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "plan": len(PLAN), "ok": ok, "befunde": befunde,
             "seo_abweichend": seo_abw, "duenn": [{"handle": h, "woerter": w, "produkte": n, "pfad": kand.get(h, "")} for n, w, h in duenn[:80]]}
    json.dump(stand, open(STAND, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    zeilen = ["# Elektronik-SEO-Wächter (automatisch, `python3 automation/elektronik_seo_0512.py --wache`)", "",
              f"Stand {stand['zeit']} · {ok}/{len(PLAN)} Abschnitte da · {len(befunde)} Befunde · SEO-Titel/-Meta abweichend: {len(seo_abw)}", "",
              "Regel: Kaufberatung hinter dem Einleitungssatz, Schutzblöcke (FAQ/gd2/ls-verwandt) unberührt, keine Preise/Lieferzeiten/Mengen im Text (Journal 05.12. 🔎).",
              "Neue Seite = `eintrag(...)` im Skript ergänzen, `--selbsttest`, trocken, `SCHARF=1`, IndexNow (`indexnow_melden.py --urls`).", ""]
    if befunde:
        zeilen += ["## Befunde", ""] + [f"- {b}" for b in befunde] + [""]
    if seo_abw:
        zeilen += ["## SEO-Titel/-Meta weichen vom Plan ab (anderer Schreiber? absichtlich?)", ""] + [f"- {h}" for h in seo_abw] + [""]
    zeilen += [f"## Noch dünn (< {DUENN_WOERTER} Wörter, ≥ {DUENN_PRODUKTE} Produkte): {len(duenn)} Kandidaten", "", "| Produkte | Wörter | Kollektion | Menüpfad |", "|---:|---:|---|---|"]
    zeilen += [f"| {n} | {w} | `{h}` | {kand.get(h, '')} |" for n, w, h in duenn[:60]]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(zeilen) + "\n")
    kopf = "⚠️ " if befunde else ""
    det = ("; ".join(befunde[:4]) + (" …" if len(befunde) > 4 else "")) if befunde else ""
    print(f"{kopf}ELEKTRONIK-SEO: {ok}/{len(PLAN)} Abschnitte da · {len(befunde)} Befunde" + (f" ({det})" if det else "")
          + f" · SEO abweichend {len(seo_abw)} · noch dünn {len(duenn)} Kandidaten (< {DUENN_WOERTER} Wörter, ≥ {DUENN_PRODUKTE} Produkte) → dropship/ELEKTRONIK-SEO-0512.md", flush=True)
    print("FERTIG Elektronik-SEO-Wache", flush=True)
    return 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--wache" in argv:
        return wache()
    if selbsttest():
        print("ELEKTRONIK-SEO: Selbsttest fehlgeschlagen — nichts getan")
        return 1
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    nur = [x for x in os.environ.get("HANDLES", "").split(",") if x]
    stat = {"geschrieben": 0, "schon": 0, "fehler": 0, "trocken": 0}
    for p in PLAN:
        h = p["handle"]
        if nur and h not in nur:
            continue
        c = (gql(Q, {"h": h}) or {}).get("c")
        if not c:
            print(f"{h}: Kollektion fehlt — übersprungen"); stat["fehler"] += 1; continue
        if (c["resourcePublicationsCount"] or {}).get("count", 0) < 1:
            print(f"{h}: nicht veröffentlicht — übersprungen"); stat["fehler"] += 1; continue
        if rueck:
            alt = ledger.get(h)
            if not alt:
                print(f"{h}: kein Altwert im Ledger"); continue
            ziel = {"descriptionHtml": alt["descriptionHtml"], "seo": alt["seo"]}
        else:
            try:
                neu_html = einsetzen(c["descriptionHtml"] or "", p)
            except ValueError as e:
                print(f"{h}: ABBRUCH (fail-closed): {e}"); stat["fehler"] += 1; continue
            seo_alt = c["seo"] or {}
            ziel = {"descriptionHtml": neu_html,
                    "seo": {"title": p["titel"] or seo_alt.get("title") or "", "description": p["meta"] or seo_alt.get("description") or ""}}
            if neu_html == (c["descriptionHtml"] or "") and ziel["seo"] == {"title": seo_alt.get("title") or "", "description": seo_alt.get("description") or ""}:
                print(f"{h}: schon im Zielzustand"); stat["schon"] += 1; continue
        print(f"{h}: {len(c['descriptionHtml'] or '')} → {len(ziel['descriptionHtml'])} Zeichen · Titel «{ziel['seo']['title']}» ({len(ziel['seo']['title'])}) · Meta {len(ziel['seo']['description'])}")
        if not scharf:
            stat["trocken"] += 1; continue
        if not rueck and h not in ledger:                  # Altwert sichern, nie überschreiben
            ledger[h] = {"id": c["id"], "descriptionHtml": c["descriptionHtml"], "seo": c["seo"]}
            json.dump(ledger, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = gql(M, {"i": {"id": c["id"], "descriptionHtml": ziel["descriptionHtml"], "seo": ziel["seo"]}})["collectionUpdate"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"]); stat["fehler"] += 1; continue
        gut = False
        for _ in range(6):
            time.sleep(2.5)
            b = gql(Q, {"h": h})["c"]
            gut = norm(b["descriptionHtml"]) == norm(ziel["descriptionHtml"]) and (b["seo"] or {}).get("title") == ziel["seo"]["title"] and (b["seo"] or {}).get("description") == ziel["seo"]["description"]
            if gut:
                break
        print("  RÜCKGELESEN ✓" if gut else "  ⚠️ RÜCKLESEN ABWEICHEND")
        stat["geschrieben" if gut else "fehler"] += 1
    print(f"ELEKTRONIK-SEO: {stat['geschrieben']} geschrieben · {stat['schon']} schon da · {stat['trocken']} trocken · {stat['fehler']} Fehler" + ("" if scharf else "  (TROCKEN — SCHARF=1 schreibt)"))
    return 0 if not stat["fehler"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
