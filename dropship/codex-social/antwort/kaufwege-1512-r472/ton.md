# Musik vor dem Posten prüfen

**15.12.2026 · Stilwahl** · Der Inhaber bevorzugt [Missfav Jewelry](https://www.instagram.com/reel/DgVHIAZgbGN/) als Stilreferenz für Cascade Modell 1. Für den Schnitt schlagen wir einen klaren Beat ab dem ersten Bild und rund 120 BPM vor. Die Hörprobe R472 bleibt abgelehnt. Keine Übernahme der fremden Tonspur und keine Freigabe zur Veröffentlichung.

**15.12.2026 · Hörprobe abgelehnt.** Der Inhaber hat zur 18-sekündigen Cascade-Fassung aus R472 «musik nein» und «passt nicht» geschrieben. Diese Fassung weder für Beiträge noch für Werbung verwenden. Die Tonwahl für den Master bleibt offen.

LuxeStyle · 15.12.2026 · R472 · Direkter Rechercheauftrag. Shopify luxestyle.ch in CHF und Metricool 6227837 mit Europe/Zurich und allen sechs Profilen bestätigt. Nur gelesen. Die Termine stammen aus der bestehenden Planung. Keine Ausgaben oder Änderungen an Shop, Publisher, Werbekonten oder Posts.

## Zuerst den Termin am 16.12. prüfen

**TikTok · 08.05 Uhr Zürich · Metricool 470082590 · UUID `-2842983651310221459`**. Buchstaben-Formen-Set. Metricool hat zum MP4 ein zusätzliches Musikobjekt gespeichert. «Dramatic Tension» von Litne, ID 7416082661871650817, Ausschnitt 58,25 bis 69,25 s, Musik 99, Original 0. Die MP4 selbst enthält «Epic Tech». Damit würde eine Änderung allein am Videoschnitt die eingestellte Musik nicht korrigieren. Die tatsächlich hörbare Fassung in der App bleibt bis zur Prüfung offen. Der Post war PENDING mit draft=false und autoPublish=true. Die Rückgabe enthielt keinen separaten TikTok-Autopublish-Wert. Den bestehenden Termin beim Koordinator prüfen lassen. Keinen Ersatzpost anlegen.

**Ursache** · Im [geprüften Stand](https://github.com/allengchour-glitch/aban-news-landing/tree/a5808dc42412cf3d205f1c51bbd73b955c8c19d6) ist `dropship/_tt_trend_modus.txt` auf «an». `automation/social_autopilot.sh` liest diesen Wert. Bei Treffer fügt `automation/metricool_tiktok_post.mjs` ein zusätzliches Feld `tiktokData.music` an. `automation/lib/tt_trend.mjs` setzt originalVolume auf 0. Diese Option ist für den neuen Cascade-Master mit der ausdrücklichen Musikvorgabe unvereinbar. Die frühere Freigabe eines Piloten entscheidet diese Frage für Cascade nicht. Das Laufprotokoll alleine belegt keine Wiedergabe.

**Kaufweg** · [TT-Kurzlink](https://luxestyle.ch/tt) lieferte die Bio-Kollektion mit TikTok-Parametern. Das Set stand beim Abruf auf Platz 2 von 36 sichtbaren Artikeln. [Produkt](https://luxestyle.ch/products/buchstaben-formen-set-fur-epoxidharz-142106) 15525493113217, Variante 56225601323393. Die öffentliche Seite zeigt CHF 26.90, die richtige Formular-ID und einen aktiven Warenkorbknopf. Das Shopify-Foto stimmt mit einem der Motive im Quellclip überein. Der Clip zeigt vor allem wechselnde Standbilder. Das ist kein Vorbild für den neuen Master. Die Auswahl des Profilziels in der TikTok-App bleibt offen.

## Was tatsächlich in den Videodateien steckt

Metricool am 15.12. um 21.39 Uhr Zürich. Acht verschiedene Shopify-MP4 für zehn Kanalzeilen. Zwei Videos sind je auf Facebook und Instagram enthalten. In der Stichprobe keine doppelte Medienadresse auf demselben Kanal. Je Datei die im Plan genannte URL ausgewertet. Spalte r ist die normierte Kreuzkorrelation gegen die gefundene WAV und gegen Premium. Die Werte sind kein Leistungsmass.

| Zürich | Kanal und ID | UUID | Beitrag | Zustand | Musik der MP4 | r Treffer / Premium |
|---|---|---|---|---|---|---|
| 15.12. 07:05 | tiktok 468675630 | `6298238203865941979` | Amethystarmband mit Sonnenblumen-Perlen | PUBLISHED | Epic Winter | 0,9829 / 0,0526 |
| 15.12. 10:05 | tiktok 468956929 | `-6206483509623635958` | Plüsch-Tiertragetasche für kleine Haustiere | PUBLISHED | Epic Anime | 0,9839 / 0,0585 |
| 15.12. 10:05 | instagram 469052652 | `2854696302502300887` | Behandlungsinstrument | PUBLISHED | Epic Elegant | 0,9824 / 0,0834 |
| 15.12. 10:05 | facebook 469052663 | `-8234784975471030409` | Behandlungsinstrument | PUBLISHED | Epic Elegant | 0,9824 / 0,0834 |
| 15.12. 18:05 | tiktok 469633468 | `9097969483089593823` | Multifunktionales elektrisches Kopfmassagegerät – Weiss/Schwarz | PUBLISHED | Epic Hero | 0,9743 / 0,0554 |
| 15.12. 20:48 | youtube 470045147 | `-2641277438208031407` | Glasteekanne | PUBLISHED | Epic Hybrid | 0,9766 / 0,0544 |
| 15.12. 21:05 | tiktok 469980324 | `8289175582777231309` | Grosse Reisetasche 24" | PUBLISHED | Epic Trailer | 0,9824 / 0,0833 |
| 15.12. 21:36 | instagram 470114110 | `744675555853552930` | Vielseitiger Wärmeschal | PUBLISHED | Epic Winter | 0,9839 / 0,0633 |
| 15.12. 21:36 | facebook 470114115 | `55794269472243990` | Vielseitiger Wärmeschal | PUBLISHED | Epic Winter | 0,9839 / 0,0633 |
| 16.12. 08:05 | tiktok 470082590 | `-2842983651310221459` | Buchstaben-Formen-Set für Epoxidharz | PENDING | Epic Tech | 0,9726 / 0,0716 |

Die Zuordnung beruht auf der Audiospur in der von Metricool referenzierten Datei. Nach Mono-Dekodierung bei 8 kHz über die ganze Dauer gegen sieben Epic-Stücke und Premium verglichen. Drei zusätzliche Einsekundenfenster pro Datei stützen die Treffer. Abweichungen zwischen einem protokollierten Startzeitpunkt und dem hörbaren Einsatz sind möglich. Weder ein Rechteverstoss noch ein Einfluss der Musik auf die Reichweite lässt sich daraus ableiten.

Zusätzlich am 15.12. ein Instagram-Karussell und ein Pin als PUBLISHED. Der Wärmeschal ist um 21.36 Uhr auf Instagram und Facebook jeweils mit Plattform-ID bestätigt. Insgesamt elf veröffentlichte Kanalbeiträge, davon vier TikTok, drei Instagram, zwei Facebook, einer auf Pinterest und einer auf YouTube. Für Threads kein Eintrag. Am 16.12. ausser dem TikTok ein Instagram-Karussell um 21.15 Uhr PENDING (470085722). Für den 17.–22.12. keine belegten Termine in den abgefragten Fenstern. Offene oder reservierte Einträge in `dropship/_vorlauf_plan.json` sind keine Buchung. Der Horizont ist im Regelwerk rollend. Keine Aussage über Veröffentlichungen ausserhalb von Metricool.

## Ein hörbarer Entwurf für Cascade

**[Modell 1](https://luxestyle.ch/products/creolen-ohrhanger-cascade-mit-tropfen-gold?variant=67870931517831)** · Produkt 15431606829441, Variante 67870931517831, CHF 26.90. Shopify-Medien-ID 77410490384775 und das aktuelle Originalfoto stimmen mit der Drehprobe überein. Die öffentliche Produktseite wählt die richtige Variante. Beide geprüften Produkte sind ACTIVE, kaufbar, ohne Bestandsverfolgung und mit CONTINUE. Nicht leere Tags, im aktuellen `kanal_sperren.mjs` keine Treffer und kein rueckhol. Keine Bestands- oder Lieferzusage.

**Aufnahmeplan** · Ein Master `luxe_cascade_creolen_20261122`, 18 s, 30 fps, 9:16. [Schnitt und Ausschnitt](../kaufwege-1512-r469/cascade-studio.md) beibehalten. Ab Bild 0 die Verbindung von Kugel und Tropfen zeigen. Ab 0,20 s «Was hält den Tropfen?». Bei 2,50 s den Ring klar im Licht zeigen. Der nächste hörbare Impuls um 3,76 s bleibt im Detail. Bei 4,00 s auf das Paar wechseln. Die Ringmitte bleibt dabei am selben Ort. Der Rhythmus bei 10,01 s trägt die seitliche Kamerafahrt. Bei 12,51 s soll der Reflex die Kugel erreichen. Ab 15,01 s das Paar ruhig stehen lassen. Ab 15,20 s «Creolen Cascade suchen» und «Modell 1 wählen». Kein zusätzlicher Schnitt für jeden Impuls. Die Zeiten sind anhand der realen Musik mit etwa 5 ms Messschritt bestimmt. Den tatsächlichen Lichtverlauf am Dreh prüfen.

**Tonprobe** · Nur `automation/music/luxe-premium.wav`, 96 BPM. Die Repo-Credits führen sie als eigene Produktion. In der Sperrliste kein Treffer für Premium. SHA-256 `a7674ecadb21fca447267be25c7e9cc44f35d2a1583ec0953d4185c7a3b16688`. Keine Stimme, keine übernommenen Sounds. Dieselben 18 s aus Sekunde 10–28 mit vorhandenen Blenden. Die beiden Hörproben liegen bei −15,0 LUFS in Stereo. In Mix B ist der Tiefbass reduziert und die Klaviermitte leicht angehoben. Der Anteil der Mono-Signalenergie unter 160 Hz sank von 53,7 auf 34,1 Prozent. Eine Mono-Simulation von 300 bis 6500 Hz ergab −21,3 gegenüber −20,2 LUFS. Ein realer Gerätetest und eine Hörabnahme stehen aus. Kein Plattformzielwert.

**Technische Kontrolle** · Lokaler Prüfentwurf zum Export. WAV `f9f449cb437e00aad24adcbd2c035f34514c65a26c87b7c15a5c7bbeb92c2ec1`, AAC `ce5f1f2321f73a2e3b2b65bb0bf9279eda4ee170b32973359be4856b51398a81`. Die AAC hatte −3,4 dBTP und in sechs Messfenstern null Samples Versatz. Eine passende und 26 abgelehnte Testeingaben. Die acht realen Videos scheiterten im Exporttest bereits an der Dauer. Die Titelzuordnung oben wurde separat gemessen. Das echte Musikfeld von 470082590 löste in einer weiteren isolierten Gegenprobe eine Sperre aus. Browserprobe bei 320, 390 und 1170 px mit Wiedergabe, Umschalten, Mono-Simulation, Sprung und Neustart. Der Prüfhelfer ist lokal, ohne Anschluss an den Publisher.

**Freigabe** · Im privaten Eingang keine neuen Dateien sichtbar. Für die Master-MP4 fehlen die drei echten Aufnahmen A, B, C und kommerzielle Bearbeitungs- und Werberechte. Vor einer Veröffentlichung Musikrechte, Modelldetails und Ton am fertigen Film abnehmen. Bei TikTok vor und nach dem Einplanen die Musikfelder überprüfen. Erst die endgültige Wiedergabe in der App belegt den ausgelieferten Ton.

## Ein Post und eine Werbeidee

**Instagram-Entwurf** · «Was hält den Tropfen? Zwischen Kugel und Tropfen sitzt ein kleiner Ring. Beim Wechsel zum Paar findest du ihn links wieder. Folge LuxeStyle für Schmuckdetails, die du auf dem ersten Foto leicht übersiehst. Auf luxestyle.ch nach ‹Creolen Cascade› suchen und Modell 1 wählen.»

Nur die erste Textzeile bleibt als offener Vergleich aus R470 vorgemerkt. Den Klang intern vorab festlegen. Kein paralleler öffentlicher Musiktest. Der Tagesabruf zeigte beim Adapter auf Instagram 5,58 von 10 Sekunden und bei der Uhr 2,57 von 8 Sekunden mittlere Sehdauer. Andere Produkte, andere Längen. Das ergibt keinen Sieger für die Musik. Nach frühestens 72 Stunden ab belegter Veröffentlichung und frühestens am 19.12. mit ähnlich alten Schmuck-Reels gleicher Länge vergleichen. Bei fehlenden Impressionen bleiben Raten offen.

**Bezahlte Platzierung, nur Konzept** · «Creolen Cascade · Modell 1» mit genau einem Ziel [Modell 1 ansehen](https://luxestyle.ch/products/creolen-ohrhanger-cascade-mit-tropfen-gold?variant=67870931517831&utm_source=instagram&utm_medium=paid_social&utm_campaign=cascade_master_18s&utm_content=reels_modell1_ring). Die Frage muss stumm verständlich sein. In der Meta-Vorschau die automatische Titelauswahl ausschliessen. Den alten Uhren-Test mit Linkklicks nicht als Kaufkampagne verwenden. [R471](../kaufwege-1512-r471/neukunden.md) dokumentiert 97 Google-Uhrenklicks für CHF 45.51 ohne belegten zugeordneten Kauf sowie die aktive Meta-Gruppe ohne Anzeige. Erst Einwilligung, genau eine Übermittlung je Kauf mit korrektem CHF-Wert, empfangenes Kaufereignis, Deckungsbeitrag und Gesamtbudget prüfen. Keine Änderung am früheren Test. Keine zusätzlichen Tagesreports.

## Was die Musik im Bild auslösen kann

Geprüft am 15.12.2026 in drei öffentlich eingebetteten Schmuckfilmen. Die Herstellerseiten belegen weder ein Veröffentlichungsdatum noch eine Ausspielung als Ad oder Social-Post. Reichweite, Umsatz und die Absicht der Regie bleiben unbekannt.

**Swarovski, blaue Geschenkbox.** [Herstellerseite](https://www.swarovski.com/en-US/) · [Clip](https://asset.swarovski.com/videos/f_auto,q_auto,w_960,h_960,c_fill/swa-cms/videos/2026_T2_HOLIDAY_GIFTING_ANIMATIONS_4_6s_4x5/2026_T2_HOLIDAY_GIFTING_ANIMATIONS_4_6s_4x5_INTT-BIG.mp4). 6,04 s, 25 Bilder/s, AAC mit Spitzenpegel −6,6 dBFS. Bei 2,20 s springt die Ansicht vom Schwan in der Box auf die Steine. Ein Klangimpuls fällt auf etwa 2,20 s. Die folgenden Impulse bei 2,36, 2,51, 2,67 und 2,83 s bleiben in der Makroansicht. Bei 4,28 s kommt die Feder ins Bild, bei 5,00 s der ganze Schwan. Die nächstgelegenen Impulse liegen bei 4,23 und 5,01 s.

**Swarovski, Meeresmotive.** [Herstellerseite](https://www.swarovski.com/en-US/) · [Clip](https://asset.swarovski.com/videos/f_auto,q_auto,w_1024,h_1365,c_fill/so_0,eo_13/swa-cms/videos/SWA_TEASER01_9-16/CM_port.mp4). 13 s, 25 Bilder/s, AAC mit −5,1 dBFS Spitze. Ein Puls wiederholt sich etwa alle 0,46 s. Der Wechsel zum Muscheldetail bei 6,00 s und die Schlussgrafik bei 10,16 s liegen jeweils nahe an Impulsen bei 5,99 und 10,14 s. Dazwischen bleibt für mehrere Impulse dasselbe Motiv sichtbar.

**Chopard, Winterlandschaft.** [Herstellerseite](https://www.chopard.com/en-us) · [Clip](https://objects-prod.cdn.chopard.com/video/upload/q_auto/f_auto/Campaigns/Holiday-season-2026/01-Homepage/Chopard_HD_HS_2026_Animation_1_vertical.mp4). 21,23 s, 30 Bilder/s, AAC mit −1,4 dBFS Spitze. Bei 4,44 s setzt ein Akzent während der Kamerafahrt über die Uhr ein. Beim Anhänger folgt auf einen Impuls um 12,11 s die Unschärfe um 12,17 s. Ab ca. 12,23 s werden Ballons sichtbar. Die Bewegung trägt den Übergang.

**Für Cascade.** Beim vorhandenen Schnitt von B auf A den Reflex um 3,75 s wirken lassen und erst bei 4,00 s zur nächsten Ansicht wechseln. Die Lichtbewegung im unveränderten Bild vor dem Schnitt muss am Originalmaterial sichtbar sein. Ein zusätzlicher Schnitt würde die gemeinsame Ringposition kürzer zeigen. Bei der internen Hörprobe nur die vorgegebene Eigenproduktion verwenden.

**Messgrenze.** Einzelbilder rund um die Übergänge kontrolliert. FFmpeg hat die Tonspuren dekodiert. Klangimpulse sind lokale Spitzen im positiven spektralen Fluss des gesamten Tons, Mono 16 kHz, Hann-Fenster 40 ms, Schritt 5 ms. Messzeiten sind Näherungen. Musik und Geräusche sind im Mix nicht getrennt. Auch bei 50 ms Nähe ist Absicht nicht nachgewiesen. Kein fremdes Material übernommen.

## Quellen der Plattformen

Am 15.12.2026 öffentlich per HTTP 200 abgerufen. Die Plattformen beschreiben ihre Formate. Der Rechtebeleg für die konkrete Musik und das Originalmaterial bleibt separat zu prüfen.

### Musik

- [TikTok Business, Commercial Music Library](https://ads.tiktok.com/help/article/commercial-music-library?lang=en) · Stand Juli 2025. Die allgemeine Musikbibliothek ist für kommerzielle Zwecke ausgeschlossen. TikTok nennt organische Markeninhalte, Videoanzeigen und Markenkooperationen. Bei anderweitig lizenzierter Musik müssen die Rechte zur konkreten Nutzung passen. Für LuxeStyle nur `automation/music/luxe-premium.wav` prüfen. Herkunft, Aufnahme und Komposition, Schnitt und Verbindung mit Bild, Plattformen, Gebiete, Dauer und Einsatz organisch bzw. bezahlt dokumentieren. Eine passende Prüfsumme identifiziert die Datei.
- [Meta, Reels Ads für Facebook und Instagram](https://www.facebook.com/business/ads/facebook-instagram-reels-ads) · Die automatische Musikauswahl kann der Plattform überlassen werden. Reels Ads starten grundsätzlich mit Ton, Nutzer können ihn ausschalten. In einer späteren Anzeigenvorschau die automatische Auswahl ausschliessen und die kanonische Tonspur auf beiden Platzierungen kontrollieren. Den Film einmal stumm und einmal mit Telefonlautsprecher prüfen.

### Einstieg und Bildausschnitt

- [TikTok Business, Creative best practices for performance ads](https://ads.tiktok.com/help/article/creative-best-practices?lang=en) · Stand Juni 2025. Die Plattform empfiehlt, das Thema innerhalb der ersten drei Sekunden zu zeigen und in den ersten sechs Sekunden Aufmerksamkeit aufzubauen. Hochformat 9:16, Ton und gut sichtbarer Text innerhalb der Bedienoberfläche gehören zusammen. Bei Cascade soll der Schmuck ab Bild 0 sichtbar sein. Die einzige vorgesehene Textänderung steht oben.
- [Google Ads, YouTube Shorts ads](https://support.google.com/google-ads/answer/16041697?hl=en) · Google nennt für den Anzeigenbutton Sekunde 3 bei Performance Max, App und Demand Gen sowie Sekunde 10 bei Video View und Video Reach. Für einen späteren Anzeigentest Ausschnitt und Überlagerungen um Bild 90 und 300 bei 30 fps ab Bild 0 kontrollieren. Schmuck und Modellname müssen beim Einblenden sichtbar bleiben. Diese Zeitpunkte betreffen die genannten Anzeigenformate. Organische Shorts separat kontrollieren.

Keine Kontoänderung, keine Ausspielung, keine Musikfreigabe. Die Empfehlungen liefern keine Prognose für Käufe.
