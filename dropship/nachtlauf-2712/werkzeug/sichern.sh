#!/bin/bash
# Werkzeuge und Sicherungen ins Repo legen (keine Rohdaten des Lieferanten, keine Einkaufspreise)
S=/tmp/claude-0/s/427061884732/scratchpad; Z=$S/wtsg/dropship/nachtlauf-2712
mkdir -p $Z/werkzeug/bildmodell $Z/werkzeug/groessentabelle $Z/sicherung $Z/listen
cd $S/gmc
for f in artsetzen.mjs titeljob.py umfang.py properson.mjs groessefix.mjs varbild.mjs varblatt.py modebulk.mjs varbulk.mjs optsetzen.mjs entwurf5.mjs nurtag.mjs drcj.mjs sichern.sh zollname.mjs taschenjob.py namecheck.py kleinfix.mjs grammatik.py textholen.mjs zeigtext.py; do cp $f $Z/werkzeug/; done
cp $S/tk/g.mjs $Z/werkzeug/g.mjs; cp $S/tk/hoch.mjs $Z/werkzeug/ 2>/dev/null
for f in grholen.mjs grbild.py grladen.py grlesen.py grtafel.py grauswert.py grhtml.py grsetzen.mjs grschleife.sh grblatt.py grblatt2.py grersetzen.mjs grabgleich.py; do cp $f $Z/werkzeug/groessentabelle/; done
cp $S/web2612/tafel.cjs $Z/werkzeug/groessentabelle/; cp $S/bildmodell/skripte/*.py $S/bildmodell/skripte/*.mjs $Z/werkzeug/bildmodell/; cp $S/bildmodell/konflikt.py $Z/werkzeug/bildmodell/
for f in titel1 titel2 titel3 titel4 titel5 titel6 titel8 titel9 typo4 korr1 korr2 tasch1 tasch2 tasch3; do [ -f $f.txt ] && cp $f.txt $Z/listen/; done
for f in p_mode p_konf p_um p_tasche p_schuh p_tkonf; do [ -f $S/bildmodell/$f.json ] && gzip -9 -n -c $S/bildmodell/$f.json > $Z/listen/$f.json.gz; done
for f in art-vorher.jsonl gf-vorher.jsonl pp-vorher.jsonl opt-vorher.jsonl entwurf-vorher.jsonl nurtag-vorher.txt klein-vorher.jsonl remap-vorher.jsonl ring-vorher.jsonl teilen-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in grsetzen-ledger.txt gf-ledger.txt pp-ledger.txt; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in weg*.json gram_job.json klein[0-9]*.json titel*_job.json on1.json spez7.json tb1.json tb2.json tb3.json tb4.json typo*_job.json auto_job*.json tm_job.json textneu1.json bw*.json seosetz*.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
# Entwurfslisten (Marken, Recht) bewusst nicht im oeffentlichen Repo: der Stand steht als Tag am Artikel
rm -f $Z/sicherung/liste-marke_*.json $Z/sicherung/liste-recht*.json
mkdir -p $Z/werkzeug/texte
for f in vokabel_regeln.mjs seotext.mjs textfix.mjs textliste.mjs vokdiff.mjs voktest.mjs seotest.mjs vokneu.mjs seobulk.mjs seotitelweg.mjs seoleer.mjs seoneu.mjs seoneu0.mjs seosetz.mjs andere.mjs anderecheck.mjs andere_fix.mjs phrasen.py podnamen.mjs podnamen.txt podcheck.mjs cjpunkte.mjs wort2.py wortpruef.py englisch.py zeig_en.py varz.mjs umlaut.json heil.py heil2.py heilfix.mjs satzfix.mjs kurzcheck.mjs bildweg.mjs bilder.mjs galerie.py gross.py gross2.py lupe.py markliste.py markocr.py markauswert.py nenn.mjs galerien.mjs optname.mjs tankini.mjs varliste.mjs tax.mjs bulkid.mjs titelbild.mjs putzen.mjs putzlauf.mjs putztest.mjs engsubj.py engsubj.json engsubjfix.mjs neublatt.py galblatt.py rechtpruef.mjs rechtpruef2.mjs suche.mjs; do [ -f $f ] && cp $f $Z/werkzeug/texte/; done
for f in text-vorher.jsonl pod-vorher.jsonl andere-vorher.jsonl heil-vorher.jsonl seoleer-vorher.jsonl bildweg-vorher.jsonl titelbild-vorher.jsonl optname-vorher.jsonl putz-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
du -sh $Z
# Ergaenzung 27.12. frueh: Pruefzeichen, seltene Woerter, Motivbilder, Schweizer-Lager-Texte
for f in fortext.mjs export.mjs galraster.py galblatt.py neublatt.py zeig.mjs varbild.mjs putzen.mjs putzlauf.mjs titelbild.mjs markenbild.mjs engsubj.py engsubjfix.mjs rechtpruef.mjs rechtneu.mjs psahol.mjs psaocr.py psahin.mjs resteng.mjs bruderhol.py bruderlies.py slx.py; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in bruder.txt fort2.txt selt1.txt; do [ -f $f ] && cp $f $Z/listen/; done
for f in bruder_job.json fort2_job.json bru_ohne_job.json tb5.json ue_job.json kor_job.json kor_opt.json k9_job.json vd_job.json vh_job.json tw_job.json tw_t.json slx_job.json selt1_neu.json ha_job.json schuhtitel.json psahin.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
# Ergaenzung 27.12. morgens: Materialangaben, Auswahl neu geordnet, Hinweise
for f in textlauf.mjs optneu_plan.py optneu_regeln.py optneu.mjs varurl.mjs varblatt.py einzelbild.mjs cjein.mjs pelzcj.mjs pelzfix.py kaschreg.py kunstseide.py hinweis.mjs bildidx.mjs wahlschau.mjs modewort.py; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in mw1.txt mw2.txt s3.txt eis.txt; do [ -f $f ] && cp $f $Z/listen/; done
for f in mw_live.json kasch_titel.json pelz_titel.json rest27.json eis_job.json mt_fix.json tk_fix.json f5_job.json s3_live.json satin1.json bk_t.json hinweis1.json hinweis2.json hinweis3.json tb7.json tb8.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
for f in optneu-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 27.12. vormittags: Uhren und Marken auf Fotos, Edelstein-Angaben, gemischte Auswahl geteilt
for f in mosheet.py uhrblatt.py uhrzoom.py galzoom.py gross.mjs uhrgal.mjs uhrocr.py teilplan2.py teilen.mjs teilplan.py diaopt.py bst.mjs AUFTRAG_TITEL.md; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in s4.txt mw3.txt; do [ -f $f ] && cp $f $Z/listen/; done
for f in s4_live.json mw3_live.json dia_t.json dia_text.json dia_opt_job.json teilplan_neu.json schweiz_text.json gen_t.json bst_opt.json bst_t.json t5_live.json t6_live.json t7_live.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
# Ergaenzung 27.12. mittags: Beschreibungen vom falschen Ding, Kategorien, Franzoesisch Fasnacht
for f in neuschreiben.py altname.py textrest.py textbau.py texteinbau.py textfix1.py textneu.mjs anders.mjs uhrhit.py dro3.mjs katpruef.py AUFTRAG_TEXT.md; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in ../kat/AUFTRAG_KAT.md ../kat/katsetzen.mjs ../kat/katbau.py; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in rest5.json wid_t.json seo_setz9.json kat_job.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
for f in dro-vorher.jsonl kat-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
mkdir -p $Z/franzoesisch-fasnacht; for f in bauen.py setzen.mjs fr.json; do cp $S/frfas/$f $Z/franzoesisch-fasnacht/; done
# Ergaenzung 27.12. nachmittags: Name gegen Foto (388 Artikel), Auswahl benannt, Farbe im Namen, Bereiche nachgetragen
for f in vonhand.py frtext.mjs cjvoll.mjs gkver.py gkent.py gkbau.py pzprep.mjs pzblatt.py pzwahl.py pzpruef.py AUFTRAG_PZ.md farbtitel.py farbweg.py farbfix.py markneu.py markfast.py geplant.mjs varbild.mjs varjson.mjs varblatt.py varweg.mjs weg_idx.mjs skufix.mjs kltafel.py klbau.py h1bau.py h23bau.py gen59.py katfind.mjs optname.mjs seite.cjs schreib.sh topf2.mjs; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in gkdiff.mjs tagplus.mjs tagneu.mjs bereichplus.mjs menue.mjs ohneheim.py heim.py katdiff.mjs; do [ -f ../kat/$f ] && cp ../kat/$f $Z/werkzeug/kategorien/; done
for f in gk_job.json farb_live.json gen59_tit.json h1_tit.json h23_tit.json kl_tit.json h1_kat.json h23_kat.json kl_kat.json on27.json skufix1.json h1_vw.json h23_vw.json q2_tit.json q2_kat.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
for f in varweg-vorher.jsonl skufix-vorher.jsonl optname-vorher.jsonl text-vorher.jsonl klein-vorher.jsonl kat-vorher.jsonl titelbild-vorher.jsonl bildweg-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in um_l.json bplus_l.json heim_l.json gkd_l.json plus2.json; do [ -f ../kat/$f ] && gzip -9 -n -c ../kat/$f > $Z/sicherung/$f.gz; done
# Ergaenzung 27.12. spaeter Nachmittag: zweite Haelfte Name gegen Foto, Buchstaben, Raucherbedarf, Auswahl nachgezogen
for f in r2schreib.sh r2lint.py raucher.mjs raucherfix.mjs cjliste.mjs cjroh.mjs zoomlist.py galvoll.mjs planblatt.py zeig3.mjs lies.mjs ordne.mjs bildhol.mjs tausch277.mjs seitenprobe.cjs shot.cjs tagsetz.mjs optname.mjs varweg.mjs varblatt.py pzprep.mjs pzpruef.py AUFTRAG_PZ.md vonhand.py; do [ -f $f ] && cp $f $Z/werkzeug/; done
for f in bereich_neu.mjs tagneu.mjs; do [ -f ../kat/$f ] && cp ../kat/$f $Z/werkzeug/kategorien/; done
for f in r2_tit.json r2_kat.json r2_opt.json r2_vw.json r2_weg.json hemd_opt.json nach1_tit.json nach2_tit.json; do [ -f $f ] && cp $f $Z/sicherung/liste-$f; done
[ -f wahl_hand.json ] && cp wahl_hand.json $Z/listen/auswahl-namen.json
for f in raucher-vorher.jsonl varweg-vorher.jsonl optname-vorher.jsonl text-vorher.jsonl klein-vorher.jsonl kat-vorher.jsonl titelbild-vorher.jsonl bildweg-vorher.jsonl entwurf-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in um2_ll.json bn2.json; do [ -f ../kat/$f ] && gzip -9 -n -c ../kat/$f > $Z/sicherung/$f.gz; done
# Ergaenzung 27.12. Mittag: Ratgeber, alte Seiten, Valentinstag, Jahreszahl, Franzoesisch der Bestseller
mkdir -p $Z/werkzeug/ratgeber $Z/werkzeug/valentinstag
for f in textlive.mjs artmetaset.mjs artfrisch.mjs artseo.mjs artfr.mjs blockplan.mjs zuordnung.mjs texthand.py alt5.py alt7.py alt7stellen.py stilfix.py jahrweg.py frhand.mjs titelneu.txt titelkorr.txt seitenweg.mjs artweg.mjs kollweg.mjs koll60.mjs kq.mjs mischpr.py laserfix.mjs anzug.mjs zweibest.mjs wickel_text_fr.html lampe_text_fr.html fr18k.mjs frbulk.mjs frbody.mjs optfr.mjs redir6.mjs recht12.mjs versand.mjs sql.mjs magshot.cjs seitentest.cjs koll404.cjs artshot.cjs artlies.mjs artalle.mjs; do [ -f $f ] && cp $f $Z/werkzeug/ratgeber/; done
for f in valkand.py valblatt.py valwahl.py valdat.mjs valgal.py valzoom.py valsamml.mjs valnach.mjs valfr.mjs valartikel.mjs vallink.mjs; do [ -f $f ] && cp $f $Z/werkzeug/valentinstag/; done
for f in textlive-vorher.jsonl artmeta-vorher.jsonl frhand-vorher.jsonl seitenweg-vorher.jsonl artweg-vorher.jsonl kolltitel-vorher.jsonl laserfix-vorher.jsonl zweibest-vorher.jsonl recht12-vorher.jsonl optname-vorher.jsonl kat-vorher.jsonl entwurf-vorher.jsonl klein-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in kollweg-vorher.json anzug-vorher.json; do [ -f $f ] && cp $f $Z/sicherung/; done
# Ergaenzung 27.12. Nachmittag: Google-Merchant-Bilder, Landeseiten der ChatGPT-Besucher, Wirkversprechen, Goldangaben
mkdir -p $Z/werkzeug/landeseiten
for f in gmclese.mjs gmcbild.py gal2.py bildkl.py landblatt.mjs landblatt.py gptland.mjs ringkat.mjs mainbild.mjs bildtausch.mjs tagweg.mjs kollordne.mjs gtext.mjs wirkscan.py wirkfix.py wirkhand.py wirkrest.py wirkrest2.py karat27.mjs karatscan.mjs goldlauf.mjs goldprobe.mjs wirktitel.mjs bruch2.py bruchfix.py frbulk.mjs autorab.mjs codenutz.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in gold7.json gold8.json gold9.json led2.json wirkhand.json wirk3.json wirk4.json karat27_hand.json bruch_job.json wirkrest_tit.json wirkh_tit.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in tagweg-vorher.jsonl kollordne-vorher.jsonl titelbild-vorher.jsonl bildweg-vorher.jsonl text-vorher.jsonl klein-vorher.jsonl optname-vorher.jsonl karat27-vorher.jsonl varbild-weg-vorher.jsonl kat-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# entwurf-vorher.jsonl nicht: enthaelt Artikel ohne Nachweis
# Ergaenzung 27.12. spaeter Nachmittag 2: Auswahlnamen, Gewichte in kg, Malsets, Artikelseiten der ChatGPT-Besucher
for f in landprod.mjs landprodblatt.py optwort.py optreg.py uhrreg.py optbild.py wertblatt.py wahlvoll.mjs ersetz1.mjs skuname.py pfund.py malbau.py blattliste.py wb3.py mut_gold.py mut_wahl.py; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in land5.json land6.json land7.json skuopt.json skuopt2.json wb1.json wb3.json optreg_job.json milan_job.json wahlvoll_plan.json pfund_live.json malen_q2.json mal_tit.json band1.json band2.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in tagweg-vorher.jsonl kollordne-vorher.jsonl titelbild-vorher.jsonl bildweg-vorher.jsonl text-vorher.jsonl klein-vorher.jsonl optname-vorher.jsonl karat27-vorher.jsonl kat-vorher.jsonl entwurf-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 27.12. 14:30: Auswahl, die nur Zubehoer ist; Reihenfolge; Bilder je Ausfuehrung
for f in prod.mjs lies.mjs vsku.mjs gew.mjs bildzu.mjs opt1.mjs varweg.mjs varreihe.mjs bildjeausf.mjs kanalweg.mjs cjblatt.py cjbild.mjs cjdesc.mjs nurbox.mjs erstzub.py leicht.py export_v.mjs export_gew.mjs medl.mjs warte_gew.sh gal2.py wertblatt.py landprod.mjs landprodblatt.py vonhand.py textneu.mjs kleinfix.mjs optname.mjs entwurf5.mjs mainbild.mjs katsetzen.mjs bildweg.mjs export.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in busyplan.json becherplan.json zwei_q.json raus_q.json raus_opt.json rausweg.json l146_opt.json l146_q.json kn_weg.json kn_opt.json kn_reihe.json kn_q.json gr_weg.json gr_opt.json gr_reihe.json gr_q.json sch_opt.json sch_reihe.json sch_q.json sch_bild.json l3weg.json zweiweg.json nurzub_weg.json nurzub.json leicht.json erstzub.json stecktext.json landprod.json landprod200.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in opt1-vorher.jsonl bildzu-vorher.jsonl varweg-vorher.jsonl varreihe-vorher.jsonl bildjeausf-vorher.jsonl kanalweg-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 27.12. 15 Uhr: englische Reste, Kissen, Landeseiten Rest, Mixer
for f in englprobe.mjs kissenprobe.mjs teilprobe.mjs mixlive.mjs wahlvoll.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in l200_opt.json l201_opt.json l201_q.json l201_teil.json l201_reihe.json l201_bild.json l201_opt1.json fuenf_opt.json fuenf_q.json fuenf_reihe.json fuenf_bild.json ems_weg.json mix_weg.json mix_bildweg.json timer_opt.json timer_q.json engl_werte.json kissen.json teilprobe.json wahlvoll_plan.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in optname-vorher.jsonl teilen-vorher.jsonl opt1-vorher.jsonl varweg-vorher.jsonl bildjeausf-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 27.12. 15 Uhr: abgebrochene Einkaeufe, Tastaturen, «Bild zeigt nur ein Teil»
for f in galreihe.py bildkurz.mjs tastlayout.mjs tastbild.py tastalle.py sql.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
cp $S/bildmodell/skripte/teilbild.py $S/bildmodell/skripte/teilblatt.py $Z/werkzeug/bildmodell/ 2>/dev/null
for f in ab1_opt.json ab1_q.json ab2_opt.json ab2_q.json ab2_bild.json ab2_reihe.json tastfix_opt.json tastfix_q.json tastfix_weg.json t87_opt.json t87_q.json layout.json v1_opt.json v1_q.json v1_reihe.json v1_weg.json v1_bildweg.json v2_opt.json v2_q.json v2_weg.json v2_bw.json v3_q.json v3_weg.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
gzip -9 -n -c $S/bildmodell/teilbild.json > $Z/listen/teilbild.json.gz
for f in layout-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 27.12. 16 Uhr: Fell-Namen, Mengen-Namen, Kategorie-Texte, Titelbilder 2
for f in opts.mjs kattext.mjs rechtneu.mjs kollblatt.py; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in fell1_opt.json fell1_q.json fell1_teil.json fell2_tit.json fell2_txt.json fell3_q.json hund_weg.json hund_q.json v5_opt.json v5_q.json v5_weg.json v5_varweg.json q1_opt.json q1_q.json q1_teil.json q1_weg.json c1_opt.json c1_tit.json kattext1.json tb2.json tb3.json tb4.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in kattext-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 27.12. 17 Uhr: 125+ Kategorie-Ratgeber, Pluesch-Kategorie, Franzoesisch von ChatGPT gegengelesen
mkdir -p $Z/werkzeug/kategorietexte
for f in kt/t[0-9]*.py kt/bau.py kt/bau2.py; do [ -f $f ] && cp $f $Z/werkzeug/kategorietexte/; done
for f in frsetzen.mjs fakt2.mjs fakt3.mjs kolalle.mjs kolwort.mjs kolfakt.mjs plusort.mjs plutag.mjs tagpm.mjs plkat.py seite.cjs kattext.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in kattext[2-9]*.json fr2_plan.json pa_bw.json pa_opt.json pa_reihe.json menge_reihe.json codes.json duenn.json pl_plan.json pl_kat.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in kattext-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl bildweg-vorher.jsonl varreihe-vorher.jsonl kat-vorher.jsonl klein-vorher.jsonl titelbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in plutag-ledger.txt tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 27.12. 16:30 Uhr: weitere Ratgeber, offene UV-C-Geraete, Autolampen, «Handheld» raus aus den Spielkonsolen
for f in aktivzahl.py regelhol.mjs katshot.cjs wortweg.mjs tagpm.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in kattext1[0-9].json uvq.json uv_tit.json hhq.json hh_opt.json hh_tit.json hh_w.json duenn_offen.json aktivzahl.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# 01.01.2027: Kosmetik ohne Wirkversprechen, Kategorie-Texte an den geschrumpften Bestand angepasst, Geschenkseiten nach Weihnachten, Menü
for f in guidecheck.mjs aktivfrisch.mjs aktivliste.mjs rd.mjs katname.mjs menutitel.mjs menuit.mjs coltext.mjs collueb.mjs trstand.mjs sperrnach.mjs iplsuche.mjs suchtitel.mjs seh.cjs kattext.mjs bejob.py; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in kt/t[0-9]*.py kt/uebs*.py kt/bau2.py; do [ -f $f ] && cp $f $Z/werkzeug/kategorietexte/; done
for f in be_txt.json be_tit.json iplq.json kattext1[0-9].json katname1.json menut1.json menuz1.json coltext1.json ueb_coll1.json ueb_it1.json aktivfrisch.json tagfix0101.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in kattext-vorher.jsonl katname-vorher.jsonl coltext-vorher.jsonl collueb-vorher.jsonl text-vorher.jsonl klein-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# sperrnach-vorher.jsonl und drohnenplan.json nicht: Artikel ohne Nachweis
# 01.01.2027 nachmittags: Ratgeber berichtigt, 956 Artikel umgezogen, 125 kaputte Namen, Feuerzeuge
for f in artedit.mjs ratpreise.mjs ratlinks.mjs kopfwort.py umzug.mjs umzugscan.mjs haushaltumzug.py katvorbild.mjs coltit.mjs geaendert.mjs selten.py namfakt.mjs optvoll.mjs cjvar.mjs frprobe.mjs tagzeig.mjs varmedia.mjs feuprobe.mjs englrest.py englbau.py; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in art1.json umz2_tag.json umz4_tag.json haus_tag.json umz_kat.json haus_kat.json nx_q.json ny_q.json nx_opt.json ny_opt.json nx_tag.json nx_kat.json nx_kat2.json vm1.json kopfwort.json en*_q.json en*_tit.json en*_opt.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in art-vorher.jsonl varmedia-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl kat-vorher.jsonl titelbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 01.01.2027 16 Uhr: 95 Namen mit englischen Resten, 25 doppelte Artikel zusammengelegt, Fitnessarmband, Rizinusöl-Ratgeber
mkdir -p $Z/werkzeug/namen; for f in nx1.py nx2.py nx_tags.py en1.py en1_tags.py dp1.py en_kurz.py bildzoom.py varein.py galdicht.py doppelt.py doppelinfo.mjs doppelbesuch.mjs doppelweg.mjs varaus.mjs artfredit.mjs fb_neu.py schau.cjs; do [ -f $f ] && cp $f $Z/werkzeug/namen/; done
for f in en1_opt.json en1_tag.json en1_kat.json en1_kat2.json en1_bw.json en1_bw2.json dp1_q.json dp1_opt.json dp_tag2.json doppelplan.json fb_q.json riz.json rizfr.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in doppelweg-vorher.jsonl varaus-vorher.jsonl artfr-vorher.jsonl art-vorher.jsonl bildweg-vorher.jsonl kat-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# 01.01.2027 abends: 659 Namen am Foto, 144 Texte dazu, Uhrenfotos mit fremden Figuren, Grösse im Farbfeld, Kategorien nachgezogen
for f in st_mat.py varall.py holgal.py galreihe.py cjvoll.mjs cjdesc.mjs cjschl.mjs schuhfix.mjs teilen2.mjs varzeig.mjs mischscan.py uhrinfo.mjs uhrscan.py leer404.mjs drafttags.mjs ziel1.mjs leerwert.mjs jsopt.cjs uf_neu.py uf_neu2.py uf_neu3.py uf_q.py st_plan.py st_w.py tx1.py tx2.py st_tags.py cxstand.mjs vonhand.py tagzeig.mjs umzug.mjs artedit.mjs artfredit.mjs; do [ -f $f ] && cp $f $Z/werkzeug/namen/; done
cp $S/bildmodell/skripte/figuren.py $Z/werkzeug/bildmodell/ 2>/dev/null
for f in st_T.json st_tit.json st_w.json st_tag.json st_bwv.json st_bw2v.json st_bw3v.json tx_q.json tx_tit.json uf_q.json uf_tit.json uf_opt.json teil2.json r241_q.json riz2.json riz3.json rizfr2.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in varaus-vorher.jsonl artfr-vorher.jsonl art-vorher.jsonl bildweg-vorher.jsonl kat-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl varmedia-vorher.jsonl teilen-vorher.jsonl titelbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# st_drf*.json und sperrnach-vorher.jsonl nicht: Artikel, die Marken nachahmen
# 01.01.2027 nachts: Nagel-Bereich ganz durchgesehen (Bildtafel je Kategorie), 87 überschriebene Namen zurück
for f in katblatt.py zoomwahl.py zurueck89.mjs nl_q.py kn_q.py; do [ -f $f ] && cp $f $Z/werkzeug/namen/; done
for f in zur89.json cord_opt.json nag_q.json nag_opt.json nl_q.json nl_opt.json nl_bwv.json nz_q.json nz_opt.json nz_tag.json nbit_q.json nbit_opt.json n93_q.json n95_q.json nc8_bwv.json na_q.json na_opt.json na_tag.json kn_q.json kn_opt.json kn_tag.json kn_bwv.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in zurueck89-vorher.jsonl varaus-vorher.jsonl bildweg-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl varmedia-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# *_dr*.json nicht: Artikel ohne Nachweis oder mit fremder Marke
# 01.01.2027 spät: Auswahl von Hand für 141 Artikel, EU-Ausführung für 32 Geräte, 173 Namen und Texte dazu
mkdir -p $Z/werkzeug/auswahl
for f in cjkeys.mjs cjvarbild.py eusku.mjs arlauf.sh hand_neu.py viele_hand.py ar2_opt.py ar_t1.py ar_t2.py ar_t3.py arfakt.mjs hblatt.py teil3.py pidq.mjs; do [ -f $f ] && cp $f $Z/werkzeug/auswahl/; done
for f in ar1_q.json ar2_q.json ar3_q.json ar1_opt.json ar2_opt.json ar3_opt.json eusku.json eubild_kurz.json eubild_neu.json foehn_neu.json rollo_kurz.json pg_q.json pg_opt.json pg_bwv.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
cp ar_ledger.txt $Z/listen/auswahl-ledger-0101.txt
for f in bildweg-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl varmedia-vorher.jsonl titelbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# ar_fakt.jsonl, ar_keys.jsonl, viele_keys.jsonl (Lieferantendaten) und eusku_aus.json (Kosten) nicht; aw*_dr.json nicht
# 01.01.2027 spät, zweiter Teil: die letzten 28 Artikel ohne Auswahl, 9 Geräte fest auf eine Ausführung, 33 Namen und Texte
for f in rest_hand.py letzte_hand.py ar_t4.py ar_t5.py cjkeys2.mjs eusku.mjs; do [ -f $f ] && cp $f $Z/werkzeug/auswahl/; done
for f in ar5_q.json ar6_q.json ar7_q.json eusku2.json eusku3.json uz_final.json uz2_tag.json rb_kurz.json rc_kurz.json rd_kurz.json ruck_neu.json kuehl_neu.json vm_kl.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
cp ar_ledger.txt $Z/listen/auswahl-ledger-0101.txt
for f in bildweg-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl varmedia-vorher.jsonl titelbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in tagpm-ledger.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# k15*.jsonl, rest_fakt.jsonl, lf.jsonl (Lieferantendaten), eusku2_*.json, eusku3_*.json (Kosten), aw4_dr.json, aw5_dr.json nicht
# 01.01.2027 abends: Bildsuche nach heikler Ware, Namen des Lieferanten, Importsperre mit 22 neuen Gruppen
mkdir -p $Z/werkzeug/heikel; for f in cjgefahr.mjs gefahrtreffer.py sperrprobe.mjs; do [ -f $f ] && cp $f $Z/werkzeug/heikel/; done
cp $S/bildmodell/skripte/gefahrbild.py $S/mutsperr.py $Z/werkzeug/heikel/ 2>/dev/null; cat $S/bildmodell/fr[1-8].txt > $Z/werkzeug/heikel/fragen.txt
cp ar_t6.py $Z/werkzeug/auswahl/
for f in ar8_q.json ar8_opt.json re_kurz.json rf_kurz.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in bildweg-vorher.jsonl klein-vorher.jsonl text-vorher.jsonl optname-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# aw6_dr.json, aw7_dr.json, aw8_dr.json, gefahr*.json, en8*.jsonl, ge*.jsonl, pelz.jsonl, schm*.jsonl, nerz.jsonl, sku_index.json, watt*.json nicht: Artikel ohne Nachweis, Lieferantendaten

# Ergaenzung 01.01. abends: schwache Titelfotos, erste Seite der Landekategorien, Artikel mit Namen wie "Modell 2"
mkdir -p $Z/werkzeug/titelfotos
for f in katerste.py titelblatt.py galidx.py varbild.py erstbild.mjs; do [ -f $f ] && cp $f $Z/werkzeug/titelfotos/; done
for f in mzt_tit.json sk_tit.json mdall_tit.json kl_tit.json emo_tit.json wb_tit.json mzt_opt.json sk_opt.json md_opt.json kl_opt.json emo_opt.json wb_opt.json uz_tag.json kat3_tag.json eb1.json eb2.json mzg_voll.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in erstbild-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 01.01. 20:25 UTC: Auswahl lesbar, Ein-Wort-Namen, Ladegeraete
mkdir -p $Z/werkzeug/auswahl
for f in mischgr.py mischles.mjs mischfix.mjs usopt.mjs usplan.py codeputz.py codeputz2.py uhrwerte.py wortwerte.py zollfix.mjs plugpruef.mjs einmalig.py; do [ -f $f ] && cp $f $Z/werkzeug/auswahl/; done
[ -f varstapel.py ] && cp varstapel.py $Z/werkzeug/titelfotos/
for f in ew1_tit.json ew2_tit.json ew3_tit.json ewf_tit.json ewn_tit.json lg_tit.json mg1_tit.json tm_tit.json ewopt_opt.json cp_opt.json cp2_opt.json us_opt.json uhr_opt.json wort_opt.json zoll_opt.json nurgr_opt.json lg_opt.json ew_tags.json mg_tags.json lg_erst.json tm_plan.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in optname-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in mischvar.json mischvar4.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
rm -f $Z/sicherung/liste-klein20.json; (cd $Z && git checkout -- sicherung/liste-kl_kat.json sicherung/liste-kl_tit.json)
# Ergaenzung 01.01. 22:45 Zuerich: erste Seite der Landekategorien von Hand
for f in zusammen.mjs farbspalt.mjs; do [ -f $f ] && cp $f $Z/werkzeug/auswahl/; done
for f in grossbild.mjs; do [ -f $f ] && cp $f $Z/werkzeug/titelfotos/; done
mkdir -p $Z/werkzeug/texte; for f in trend.py textmass.py wortweg.mjs vonhand.py; do [ -f $f ] && cp $f $Z/werkzeug/texte/; done
for f in hp_tit.json ak_tit.json ak2_tit.json ks_tit.json ks2_tit.json gp_tit.json gp2_tit.json df_tit.json dft_tit.json bk_tit.json bkq_tit.json ts_tit.json tsq_tit.json ts3_tit.json rg_tit.json rgq_tit.json al_tit.json alq_tit.json kiq_tit.json vg_opt.json gpo_opt.json df_opt.json bk_opt.json ts_opt.json ts3_opt.json rg_opt.json al_opt.json kj_opt.json zs1.json trend_plan.json silber_plan.json eb6.json eb7.json eb8.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# Ergaenzung 02.01. nach Mitternacht Zuerich: zeigt das Titelfoto, was geliefert wird
for f in einfarb.mjs einfarb_liste.py galgegen.py cjvbild.mjs mehrlive.mjs lebend.mjs; do [ -f $f ] && cp $f $Z/werkzeug/titelfotos/; done
for f in farbgegen.py farbblatt.py; do cp ../bildmodell/skripte/$f $Z/werkzeug/titelfotos/; done; cp ../bildmodell/skripte/einfarb_liste.py $Z/werkzeug/titelfotos/einfarb_gal.py
for f in jn_tit.json uh_tit.json lst_tit.json sj_tit.json ku_tit.json nl_tit.json pr1_tit.json pr2_tit.json lst_opt.json sj_opt.json ku_opt.json nl_opt.json umz2_tag.json eb9.json eb10.json eb12.json eb13.json eb15.json eb16.json eb17.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# Ergaenzung 02.01. gegen 00:00 Zuerich: gibt es den Artikel beim Lieferanten noch, weitere Landekategorien
mkdir -p $Z/werkzeug/lieferbar; for f in regalpruef.mjs regal2.mjs katvorn.mjs cjroh.mjs; do cp $f $Z/werkzeug/lieferbar/; done
for f in bo_tit.json bo_opt.json lk_tit.json pt_tit.json ow_tit.json umz3_tag.json eb18.json eb19.json eb20.json eb21.json va40.json va41.json vm20.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# Ergaenzung 02.01. gegen 00:50 Zuerich: Schmuck, Waerme, Kueche, Becher, Malen nach Zahlen und Diamond Painting
cp schwach.py livemini.mjs $Z/werkzeug/auswahl/; cp paare.py $Z/werkzeug/titelfotos/
for f in sw1a_tit.json sw1b_tit.json kk1_tit.json ow_tag.json ps_tag.json ps3_tag.json ps3_tit.json ps4k.json wk_tit.json sw2_tit.json sw2_on2.json mnall_tit.json mnall_on.json mnall_bw.json mnall_tag.json mnk2.json eb22.json eb23.json eb24.json mnall_eb.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# Ergaenzung 02.01. gegen 01:10 Zuerich: 24 Landekategorien, ausgelistete Armbaender, dritter Fotovergleich
cp varabgl.mjs prodabgl.mjs kolda.mjs $Z/werkzeug/lieferbar/; cp seitentest.cjs besch.mjs faktlesen.py $Z/werkzeug/auswahl/; cp fotoneu.mjs siegelweg.py galidx.py $Z/werkzeug/titelfotos/
for f in umz5_tag.json umz5_kat.json shark_va.json kvq_tit.json kvq_on.json zk_tag.json umz6_tag.json va42.json va43.json kw_tit.json kw_on.json fn1.json bw40.json eb40.json e3_tit.json e3_eb.json e4_tit.json e4_eb.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
# Grosse Vorher-Listen nicht jedes Mal ganz neu ablegen (je 6 MB im Verlauf), sondern nur die neuen Zeilen als Teilstueck
teil(){ f=$1; D=$Z/sicherung; (cd $Z && git checkout -q -- sicherung/$f.gz); alt=$(cat $D/$f.gz $(ls $D/$f.teil-*.gz 2>/dev/null) | gzip -dc | wc -l); neu=$(wc -l < $f); [ $neu -gt $alt ] && tail -n +$((alt+1)) $f | gzip -9 -n -c > $D/$f.teil-$(date -u +%m%d%H%M).gz; echo "$f alt $alt neu $neu"; }
teil klein-vorher.jsonl; teil optname-vorher.jsonl
# Ergaenzung 02.01. gegen 01:40 Zuerich: weitere 24 Kategorien, vierter Fotovergleich, fremde Schriftzuege
cp kolwegliste.mjs menutitel.mjs $Z/werkzeug/landeseiten/; cp schriftweg.py galocr.py varbild.mjs holbild.mjs $Z/werkzeug/titelfotos/; cp ereig.mjs stich.mjs $Z/werkzeug/lieferbar/
for f in kwl1.json mt9.json e5_tit.json e5_eb.json fn2.json bw41.json lwq_tit.json lwq_on.json lwq_eb.json  umz7_tag.json umz7_kat.json hb_tag.json hb_tit.json fn3.json vm21.json bw42.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
[ -f kollweg-vorher.json ] && cp kollweg-vorher.json $Z/sicherung/; for f in menu-vorher-*.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 02.01. gegen 02:10 Zuerich: weitere 24 Kategorien (ly), Teppichfotos, ausgelistete Ausfuehrungen
cp balkenweg.py zifferblatt.py varstapel.py $Z/werkzeug/titelfotos/; cp katfrage.mjs cjroh.mjs $Z/werkzeug/lieferbar/
for f in lyq_tit.json lyq_on.json lyq_eb.json  ly_kat.json ly_tag.json ly_typ.json bw43.json bw44.json vm22.json fn4.json umz8_tag.json t84.json k84.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done

# Abgeschaltete Ausführungen ohne Begründung (öffentliches Repo): ohnegrund
for f in va44 va45 va46; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 03:20 Zuerich: 24 Kategorien (mc), herausgefallene Artikel, Kostuemnamen
cp titelregel.mjs titelstand.mjs herausgefallen.py menulos.mjs regelplus.mjs $Z/werkzeug/landeseiten/; cp ausschnitt.py blaetter.sh neubild.py $Z/werkzeug/titelfotos/; mkdir -p $Z/werkzeug/fasnacht; cp kostuemliste.mjs kopruef.py fr_wieder.mjs $Z/werkzeug/fasnacht/
for f in mcq_tit.json mcq_on.json mcq_eb.json mc_kat.json mc_tag.json mc_tag2.json bw45.json hg_tag.json hg_tit.json ko_tit.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
[ -f regel-vorher.jsonl ] && cp regel-vorher.jsonl $Z/sicherung/
for f in va47; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 04:00 Zuerich: Landeseiten, alte Adressen, Franzoesisch, 24 Kategorien (na), falsch benannte Artikel
mkdir -p $Z/werkzeug/landeseiten $Z/werkzeug/franzoesisch $Z/werkzeug/wahrheit
for f in umleitall.mjs umleitziel.py umleitziel2.py umleitsetz.mjs totland.mjs landpr.mjs gpt14.mjs trichter.mjs gptwoche.mjs melden.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in sprachen.mjs frbesucht.mjs frsetz.mjs fr_wieder.mjs; do [ -f $f ] && cp $f $Z/werkzeug/franzoesisch/; done
for f in widerspruch.py faktn.py pinfo.mjs nbtext.mjs artereig.mjs optliste.mjs cjfarb.mjs zweibild.py; do [ -f $f ] && cp $f $Z/werkzeug/wahrheit/; done
for f in tierpruefung.py tpblatt.py; do [ -f ../bildmodell/skripte/$f ] && cp ../bildmodell/skripte/$f $Z/werkzeug/wahrheit/; done
for f in umleitneu.json umleit7.json umleit20.json lpq_tit.json lpq_on.json lpq_eb.json bw46.json lpr_tit.json fr1.json fr2.json fr_recht.json naq_tit.json naq_on.json naq_eb.json bw47.json na_tag.json na_tag2.json ef5_eb.json efpq_tit.json efpq_eb.json tpq_tit.json tpq_on.json tpq_eb.json bw48.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in va48 va49 va50; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 04:45 Zuerich: Geschenk-Kategorien, Menue, bedruckte Kleider, Titelfotos mit Werbeschrift
mkdir -p $Z/werkzeug/menue $Z/werkzeug/titelfotos $Z/werkzeug/auswahl
for f in menureihe.mjs menue.mjs sortsetz.mjs koltext.mjs; do [ -f $f ] && cp $f $Z/werkzeug/menue/; done
for f in erstpruef.mjs fotozu.mjs cjbilder.mjs fotoplan.mjs bildzu.mjs fotoblatt.py; do [ -f $f ] && cp $f $Z/werkzeug/titelfotos/; done
for f in mischeinzel.mjs muster.mjs; do [ -f $f ] && cp $f $Z/werkzeug/auswahl/; done
for f in startbild.cjs enlinks.cjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
for f in txtwahl.py txtblatt.py galocr.py fremdfoto.py fremdblatt.py; do [ -f ../bildmodell/skripte/$f ] && cp ../bildmodell/skripte/$f $Z/werkzeug/titelfotos/; done
for f in m3q_tit.json m3q_on.json umz10_tag.json gw2_tag.json kt2.json mr1.json pr_reihe.json me1.json txt_eb.json soq_tit.json soq_on.json soq_eb.json mu_tit.json mu_on.json mu_foto.json bw50.json bw51.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in va51 va52 va53; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
for f in koltausch-vorher.jsonl sortsetz-vorher.jsonl reihe-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 02.01. gegen 05:50 Zuerich: Basteln, Artikel ohne Unterkategorie, Uhren, Damenmode nach Foto
mkdir -p $Z/werkzeug/ohneplatz $Z/werkzeug/mode $Z/werkzeug/uhren
for f in titelsuche.mjs dopkat.mjs landeweg.mjs kolregeln.mjs kolkanal.mjs wohin.cjs kolwegliste.mjs; do [ -f $f ] && cp $f $Z/werkzeug/landeseiten/; done
cp menureihe.mjs $Z/werkzeug/menue/; cp modetext.mjs hl/dm_bau.py hl/dmblatt.sh hl/dmmat.mjs hl/dmtext.mjs $Z/werkzeug/mode/
cp hl/bulk.mjs hl/menu.mjs hl/heimatlos2.py hl/zuordnen.py hl/zuordnung.txt ../bildmodell/skripte/heimat_knn.py $Z/werkzeug/ohneplatz/; cp hl/uhr_bau.py hl/uhr_pruef.py hl/uhr_namen.txt $Z/werkzeug/uhren/
for f in dyq_tit.json dyq_on.json dyq_eb.json dy_tag.json bw52.json kw3.json kw4.json n1q_tit.json n1q_on.json mr2.json uhrq_tit.json dm0_mt.json dm1_mt.json dm2_mt.json dm3_mt.json dm4_mt.json dm5_mt.json dm_on.json bw54.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in tag1 uhr_tag uhr_tag2 dm_tag; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/ohneplatz_$f.json.gz; done
for f in va54 va55 va56 va57 va58; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
[ -f kollweg-vorher.json ] && cp kollweg-vorher.json $Z/sicherung/; for f in menu-vorher-*.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
# Ergaenzung 02.01. gegen 06:10 Zuerich: Schuhe, Herrenmode, Taschen, Schmuck, Kueche, Spielsachen nach Foto
cp modetext.mjs sachtext.mjs lobrest.mjs varbilder.mjs bilderblatt.py optz.mjs hl/fakten.mjs hl/rs_bau.py hl/st_pr.py $Z/werkzeug/mode/
for f in rs0_mt.json rs1_mt.json st0_st.json st1_st.json st2_st.json rs_on.json rs_eb.json rs2_eb.json bw55.json bw56.json rs0_tp.json rs1_tp.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in va58 va59; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 07:10 Zuerich: 1 106 Artikel mit nichtssagendem Namen (Mode, Schuhe, Taschen, Uhren, Tiere, Kissen)
cp kopfteil.mjs cjfarb.mjs varstapel.py modetext.mjs sachtext.mjs lobrest.mjs hl/sw_bau.py hl/st_pr.py hl/um_plan.py hl/swmat.mjs hl/swblatt.sh hl/vimg.mjs hl/tagsvon.mjs hl/lederpruef.mjs $Z/werkzeug/mode/; cp hl/st_u.py hl/uhrfakt.py $Z/werkzeug/uhren/
cp hl/bulkopt.mjs hl/kurz.py hl/schwach.py $Z/werkzeug/ohneplatz/; gzip -9 -n -c hl/sw_namen.txt > $Z/listen/sw_namen.txt.gz; gzip -9 -n -c hl/st_d.py > $Z/listen/sw_st_d.py.gz
for f in sw0_mt.json sw1_st.json sw2_st.json sw3_st.json sw_on.json sw_on2.json sw_eb.json sw_bw.json mr3.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in sw_tg sw_um_plan sw_ru sw_zur; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
for f in va60; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 08:00 Zuerich: Kuerzel in der Auswahl, Oberseiten, Leinen, Groessentabellen
mkdir -p $Z/werkzeug/kuerzel $Z/werkzeug/oberseiten $Z/werkzeug/groessentabelle
cp hl/kz_holen.mjs hl/kz_bild.py hl/kz_vor.py hl/kz_tafel.py hl/kz_zoom.py hl/kz_teil.py hl/kz_an.py hl/kzsku.py hl/kurz.py hl/galbild.py hl/gal.mjs hl/cjbesch.mjs hl/kz_live.mjs $Z/werkzeug/kuerzel/
cp kolregelsetz.mjs menureihe.mjs hl/baum.mjs hl/eltern.py hl/eltern_plan.py hl/allekol.mjs hl/menudopp.mjs hl/erste.mjs hl/kolvoll.mjs hl/redir.mjs $Z/werkzeug/oberseiten/; cp menureihe.mjs $Z/werkzeug/menue/
cp grholen.mjs grholen2.mjs grladen.py grbild.py grlesen.py grtafel.py grauswert.py grhtml.py grsetzen.mjs grschleife.sh hl/mode_bau.mjs hl/gt_cj.mjs hl/gt_mess.mjs $Z/werkzeug/groessentabelle/ 2>/dev/null
for f in kz0_n kz1a_n kz1a_z kz1b_n kz1b_z; do [ -f hl/$f.txt ] && gzip -9 -n -c hl/$f.txt > $Z/listen/$f.txt.gz; done
for f in gk_on.json gr_on.json gr_st.json gr_bw.json gr_eb.json le_st.json mr4.json kz0_on.json kz0_tit.json kz0_st.json kz0_tx.json kz1a_on.json kz1a_st2.json kz1b_on.json kz1b_st2.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in le_kol le_tag gr_tg sm_tg sm_tg2 sm_tg3 el_p1 el_p2 schuh_tg; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
[ -f kolregel-vorher.jsonl ] && gzip -9 -n -c kolregel-vorher.jsonl > $Z/sicherung/kolregel-vorher.jsonl.gz
for f in va61 va62 va63 va64; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 08:40 Zuerich: alle Artikel mit bis zu sechs Ausfuehrungen benannt (kz1b bis kz1g)
cp hl/kzkeys.py hl/kzrest.py hl/titdopp.py modetext.mjs sachtext.mjs $Z/werkzeug/kuerzel/
for f in kz1b_n kz1c_n kz1d_n kz1e_n kz1f_n kz1g_n; do [ -f hl/$f.txt ] && gzip -9 -n -c hl/$f.txt > $Z/listen/$f.txt.gz; done
for f in kz1b_on.json kz1b_st.json kz1c_on.json kz1c_st.json kz1d_on.json kz1d_st.json kz1e_on.json kz1e_st.json kz1f_on.json kz1f_st.json kz1g_on.json kz1g_st.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
[ -f hl/um_kz_plan.json ] && gzip -9 -n -c hl/um_kz_plan.json > $Z/listen/um_kz_plan.json.gz
for f in va65 va66 va67; do [ -f $f.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" $f.json | gzip -9 -n -c > $Z/listen/$f.json.gz; done
# Ergaenzung 02.01. gegen 09:45 Zuerich: Namen gegen das Titelfoto, Google-Kategorie gegen das Produktwort
mkdir -p $Z/werkzeug/widerspruch
cp ../bildmodell/skripte/regeln_wi.txt ../bildmodell/skripte/widerspruch.py ../bildmodell/skripte/wiblatt.py ../bildmodell/skripte/wiliste.py ../bildmodell/skripte/wlblatt.py ../bildmodell/skripte/wl_an.py ../bildmodell/skripte/wl_zus.py ../bildmodell/skripte/wi_neu.py $Z/werkzeug/widerspruch/
cp hl/galn.py hl/gal.mjs hl/altkopf.mjs hl/zufall.mjs hl/zufblatt.py hl/kurztext.mjs hl/zaehl.mjs hl/opts.mjs hl/varbild.mjs hl/varblatt.py hl/wl_foto.py hl/wl_opt.py hl/katsoll.py hl/katplan.py hl/katfest.py hl/taxid.mjs hl/gmeta.mjs hl/um_plan.py hl/um_gruppe.py hl/tier_tags.py hl/regel.mjs hl/kolda.mjs umzug.mjs katsetzen.mjs modetext.mjs sachtext.mjs $Z/werkzeug/widerspruch/
for f in wl1_mt.json wl1_st.json wl1d_st.json wl1_opt.json wl1_bild.json wl1_kat.json wl1_kat2.json kf_plan.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in wl_um_plan2 tt_plan; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 10:25 Zuerich: zweiter und dritter Durchgang Name gegen Foto, Farbe im Namen, Sammelabruf beim Lieferanten
cp hl/farbe_weg.py hl/vz2.mjs hl/katsoll.py $Z/werkzeug/widerspruch/; cp hl/cjliste.mjs hl/cjkat.mjs hl/tage.py hl/grlauf.sh grsetzen2.mjs $Z/werkzeug/groessentabelle/
for f in wl1e_mt.json wl1e_st.json wl3_mt.json wl3_st.json wl3_bild.json wl3_kat.json wl4_mt.json wl4_st.json wl4_bild.json wl4_kat.json wl4_opt.json fw_kf.json zr_opt.json zr_st.json zr_mt.json; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in wl3_um_plan2 wl4_um_plan2 alle_um_plan3; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
[ -f va_wl4.json ] && python3 -c "import json,sys;json.dump([{k:x[k] for k in ('h','v')} for x in json.load(open(sys.argv[1]))],sys.stdout,ensure_ascii=False)" va_wl4.json | gzip -9 -n -c > $Z/listen/va_wl4.json.gz
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 11:40 Zuerich: Auswahllisten mit 7 bis 12 Werten (kz2a bis kz2e), Packliste beim Lieferanten, Groessen im Farbfeld
mkdir -p $Z/werkzeug/auswahl
cp varopt.mjs doppelweg.mjs varaus.mjs hl/grfeld.mjs hl/livetit.mjs hl/wahlseite.cjs hl/skus.mjs hl/cjtext.mjs hl/kz_block.sh hl/kz_frisch.py hl/kz_teil.py hl/kz_bild.py hl/kz_vor.py hl/kz_tafel.py hl/kz_zoom.py hl/kz_an.py $Z/werkzeug/auswahl/
cp ../bildmodell/skripte/aehn_zu.py $Z/werkzeug/widerspruch/; cp grtafel.py grauswert.py grhtml.py grsetzen2.mjs grladen.py grlesen.py hl/grprobe.py hl/mode_bau.mjs hl/gr_runde.sh hl/tablive.mjs hl/grvergleich.py hl/grplaus.py hl/grsicht.py hl/grbau.py $Z/werkzeug/groessentabelle/
gzip -9 -n -c x_live.json > $Z/listen/groessentabellen_live.json.gz
[ -f hl/kz2_um_plan2.json ] && gzip -9 -n -c hl/kz2_um_plan2.json > $Z/listen/kz2_um_plan2.json.gz; [ -f kz2_kf2.json ] && gzip -9 -n -c kz2_kf2.json > $Z/listen/kz2_kf2.json.gz
for f in kz2a_n kz2b_n kz2b_mode kz2b_n2 kz2c_mode neu2c_n kz2c_s kz2d_mode neu2d_n kz2d_n kz2d_n3 kz2e_n kz2e_n2 kz2e_mode neu2e_n; do [ -f hl/$f.txt ] && gzip -9 -n -c hl/$f.txt > $Z/listen/$f.txt.gz; done
for f in kz2a_on kz2a_st pk_mt kz2b_on kz2bm_on kz2bn_on kz2bm_mt kz2b_stx kz2cm_on neu2c_on kz2cs_on kz2cm_mt kz2dm_on neu2d_on kz2ds_on kz2dm_mt kz2ds_st kz2e_on kz2em_on kz2em_mt kz2e_st vo_kass; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
for f in vo1 vo2; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 13:00 Zuerich: Auswahllisten mit 13 bis 17 Werten (kz3a, kz3b), Korb-Artikel, erstes Foto der Artikelseite
cp hl/erstvar.mjs hl/bulkerst.mjs hl/preise.mjs hl/handy2.cjs hl/fenster.cjs bildjeausf.mjs $Z/werkzeug/auswahl/; cp hl/cjhtml.mjs hl/korbbild.py $Z/werkzeug/groessentabelle/
for f in kz3a_s kz3a_m kz3a_n kz3b_s kz3b_m kz3b_n kz3b_o kz3c_s kz3c_m kz3c_n kz3d_s kz3d_m kz3d_n; do [ -f $f.txt ] && gzip -9 -n -c $f.txt > $Z/listen/$f.txt.gz; done
for f in kz3a_on kz3as_st kz3am_mt kz3b_on kz3b_st kz3b_mt kz3c_on kz3c_st kz3c_mt kz3d_on kz3d_st kz3d_mt gr_korb; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 13:20 Zuerich: erstes Foto der Artikelseite (erstwahl), Auswahllisten bis 20 Werte
cp erstwahl.mjs hl/bulkerst2.mjs hl/vt_plan.py hl/vt_wahl.py hl/vt_lauf.sh hl/ef_plan.py hl/ef_liste.py hl/vfotos.mjs hl/wahlbild.mjs hl/wahltafel.py hl/cjvbild.mjs hl/taxsuch.mjs galocr.py $Z/werkzeug/auswahl/
for f in erstwahl-ledger.txt erstwahl-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/listen/$f.gz; done
for f in hl/vt_schrift hl/vt_teurer hl/vt_roh; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/erstwahl-$(basename $f).json.gz; done
for f in kz3c_kf kz3d_on kz3d_st kz3d_mt kz4_kf kz3_kf; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 15:00 Zuerich: Auswahllisten ab 21 Werten, besuchte Artikelseiten, Titelfoto ohne eigene Ausfuehrung
cp hl/g_zoom.py hl/katvon.mjs erstplan.mjs fotolink.mjs titelwieerste.mjs hl/bulkvp.mjs hl/feldbild.mjs hl/fw_ein.py hl/fw_blatt.py hl/umlneu.mjs hl/umlpruef.mjs hl/lp_holen.mjs hl/lp_blatt.py ../bildmodell/skripte/farbwahl.py $Z/werkzeug/auswahl/
for f in kz3e_m kz3e_s kz3f_m kz3f_s; do [ -f $f.txt ] && gzip -9 -n -c $f.txt > $Z/listen/$f.txt.gz; done
for f in kz3em_on kz3em_alle kz3es_on kz3es_alle kz3fm_on kz3fm_alle kz3fs_on kz3fs_alle kz3e_kf kz3e_kf2 kz3f_kf bs1_on bs1_sa bs1_mo bs1_kf bs2_on bs2_sa bs2_mo bs3_f bs5_on bs5_sa; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
for f in kz4_um_plan2 kz3e_um_plan2 kz3f_um_plan2; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 15:30 Zuerich: Wortschatz der Auswahl, Werbetexte, letzte Titelfotos
cp hl/en_an.py hl/lob1_bau.py hl/te2_blatt.py hl/txt_holen.mjs $Z/werkzeug/auswahl/
for f in en_neu od_neu; do gzip -9 -n -c hl/$f.txt > $Z/listen/$f.txt.gz; done
for f in en1_on en2_on lob1_sa lob1_mo te2n_on te2n_sa te2n_mo te2n_ep te2_wechsel et1_fl et1_ti cu_sa cu_on um35_p2 tp36 k35; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 16:00 Zuerich: unbekannte Woerter in Namen und Beschreibungen
cp hl/bulktext.mjs lobputz.mjs hl/lobzahl.mjs hl/lobneu.mjs hl/titwort.py hl/titgram.py hl/textwort.py hl/textscan.py hl/fehlstellen.py hl/volltext.py hl/regelfix.mjs hl/vzoom.py hl/et_teil.py hl/em_liste.py $Z/werkzeug/auswahl/
[ -f hl/em_plan.py ] && cp hl/em_plan.py $Z/werkzeug/auswahl/
for f in gn_sa gn_mo wg_sa wg_mo; do gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
for f in wf_regeln gn_umplan2 gn_tag3 gn_kat; do gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 16:30 Zuerich: Artikel und Endungen, Titelfotos von hinten, erste Fotos
cp hl/genus.py hl/genus_regeln.py hl/genus_tit2.py hl/titelblatt.py hl/paarblatt.py hl/ts_setz.py hl/em_plan.py $Z/werkzeug/auswahl/
mkdir -p $Z/werkzeug/bildmodell; cp ../bildmodell/skripte/titelsicht.py ../bildmodell/skripte/titelwahl.py ../bildmodell/skripte/neuvek.py hl/ts_fragen.txt $Z/werkzeug/bildmodell/
for f in mk_sa mk_mo gt_sa gt_mo kf_sa kf_mo hh_sa cx_sa cx_mo ts1_ti ts1_eb ts1_fl ts2_eb ts3_ti em_eins ma_sa ma_mo; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
for f in genus_regeln mk_regeln mg_umplan2 mg_kat hl_tag; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 17:30 Zuerich: besuchte Kategorien von Hand, Agenden 2027, Schmuck richtig einsortiert, restliche Titelfotos
mkdir -p $Z/werkzeug/kategorie; cp hl/katkopf.mjs hl/katkopf2.mjs hl/kataktiv.mjs hl/katentw.mjs hl/katganz.mjs hl/vorn.mjs hl/katseo.mjs hl/katinfo.mjs hl/runde.py hl/schmuckklasse.py hl/titelfang.py hl/umziel.mjs $Z/werkzeug/kategorie/
cp hl/em_plan.py hl/tw_blatt.py hl/tw_ja.py $Z/werkzeug/auswahl/; cp ../bildmodell/skripte/titelwahl.py $Z/werkzeug/bildmodell/
for f in twt1_ti twu1_ti tws1_ti twk1_ti twk2_ti twr1_ti tw1_ti tw2_ti tw3_ti tw4_ti tw5_ti tw6_ti twn1_ti twr_eb tx1_eb tx2_eb em_zwei em12_ja em12_ti db_sa db_mo ma_fl cx_eb lpn_sa lpn_mo tf_kl ks_sa ks_mo ks_opt sk_tags sk_opt sk_sa sk_mo sk_kl sk_eb x3_mo x4_sa x4_eb x7_fl x7_op x9_sa x9_op x10_eb x12_mo x12_eb k6_eb k6_tg k7_eb k8_eb k8_tg k8_kl k9_eb k9_tg ka_eb ka_tg kb_eb ag_sa ag2_sa tp_op kp_seo kp_tg fz_sa; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 18:20 Zuerich: restliche besuchte Kategorien, Stoffe mit Laenge, Groessentabellen, Titelfoto gegen erste Ausfuehrung, Shop-Suche
cp hl/wpruef.mjs hl/nw_bau.py hl/dz_bau.py hl/stoff_bau.py hl/dopinfo.mjs hl/dopfoto.py fotozu.mjs modetext.mjs sachtext.mjs $Z/werkzeug/auswahl/
cp hl/eugr.py hl/eubau.py hl/grlauf.sh hl/gr_runde.sh $Z/werkzeug/groessentabelle/
cp ../bildmodell/skripte/ungleich.py ../bildmodell/skripte/doppelt.py ../bildmodell/skripte/titelwahl.py $Z/werkzeug/bildmodell/
mkdir -p $Z/werkzeug/suche; cp hl/shopsuche.mjs hl/suchschub.mjs $Z/werkzeug/suche/
for f in kc_eb kc_tg kc_kl kc_sa kc_mo kd_eb kd_tg kd_sa kd_mo ke_mo ke_sa ke_eb ke_tg er_sa er_eb stoff_sa nw_sa nw_mo nw2_tg nw2_eb ug_mo ug_sa ug_eb x8_sa x8_mo x8_eb x8_tg x9b_sa x9b_mo x9b_eb x9b_tg dn_sa dn_mo dz_sa dz_mo dz_op f8_mo f8_sa bw1_sa wpruef_op nach_mo kb2_tg; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 19:15 Zuerich: Shop-Suche mit Schweizer Woertern, Kategorietexte, falsche Namen ueber aehnliche Fotos
cp hl/shopsuche.mjs hl/suchschub.mjs hl/suchseite.cjs hl/kandidat.py $Z/werkzeug/suche/
cp hl/kattext.mjs hl/kattextneu.mjs hl/katseo.mjs hl/vonhand.mjs hl/leerkat.mjs hl/leerkat2.mjs hl/kolpub.mjs $Z/werkzeug/kategorie/
cp modetext.mjs sachtext.mjs hl/hblatt.py hl/roh.mjs hl/mfdef.mjs hl/nn_bau.py hl/nn2_bau.py $Z/werkzeug/auswahl/
cp ../bildmodell/skripte/namenachbar.py ../bildmodell/skripte/namenachbar2.py ../bildmodell/skripte/namenachbar3.py ../bildmodell/skripte/ohrmann.py $Z/werkzeug/bildmodell/
for f in ss1 ss2 kb2_tg ch_sa ch_mo ch_mo2 ch_mo3 ch_kf ch_kf2 ch_tg ch_ty ch_gk ch_eb ch_kat kt_neu kt_seo mi_tg leer_kf leer_kf2 nn_sa nn_mo nn_on nn_tg nn_gk nn_eb nn2_sa nn2_mo nn2_tg nn2_gk nn2_eb; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
for f in um_neu_plan3 nn_um_plan2 nn2_um_plan2; do [ -f hl/$f.json ] && gzip -9 -n -c hl/$f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 20:00 Zuerich: dritter Durchgang der Namen, Fasnacht, technische Sammlungen
cp hl/nn_info.py hl/nn3_bau.py hl/nn3_lese.mjs $Z/werkzeug/auswahl/
cp hl/katerste.mjs hl/fasnkat.mjs hl/poolkat.mjs hl/poolneu.mjs hl/themelesen.mjs hl/themekopie.mjs hl/vorschau.cjs hl/startlinks.cjs $Z/werkzeug/kategorie/
for f in nn3_sa nn3_mo nn3_kf nn3_kf2 nn3_tg nn3_gk nn3_eb nn3_on; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 20:45 Zuerich: Uhren, falsche Mengen
mkdir -p $Z/werkzeug/wahrheit; cp hl/mengenpruef.py hl/mengenpruef2.py $Z/werkzeug/wahrheit/; cp hl/nn4_bau.py $Z/werkzeug/auswahl/
for f in nn4_sa nn4_mo nn4_kf nn4_tg nn4_gk nn4_gk2 mg_mo2 mg_sa2 mg_kf2 mg_kf3 mg2_tg mg2_gk mg3_mo mg3_on mg3_tg mg3_gk mg4_sa mg4_on mg4_kf; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 21:00 Zuerich: deutsche Kleidernamen, Suchwoerter als Schlagwort, Merkmale am Foto
mkdir -p $Z/werkzeug/namen $Z/werkzeug/bildmodell; cp hl/denglisch.py hl/denglisch2.py $Z/werkzeug/namen/; cp ../bildmodell/skripte/schulter.py ../bildmodell/skripte/merkmal.py $Z/werkzeug/bildmodell/
cp hl/mk1_bau.py hl/sf_txt.py $Z/werkzeug/auswahl/
for f in deng_kf deng4_kf deng_tg wt_test wt_2 sf_mo sf_kf2 wid_kf wid_mo mk1_mo; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Ergaenzung 02.01. gegen 21:15 Zuerich: Schuhe, Kleider, Taschen, Haustier beim richtigen Namen, Google-Kategorie gegen den Namen
cp ../bildmodell/skripte/merkmal.py ../bildmodell/mk_schuh.json ../bildmodell/mk_tasche.json ../bildmodell/mk_schmuck.json $Z/werkzeug/bildmodell/
cp hl/mkblatt.py hl/rarliste.py hl/nummerblatt.py hl/wahlblatt.py hl/namebau.py hl/fakten.py hl/optzeig.py hl/gksoll.py hl/gkplan.py hl/gkregel2.py hl/gk3bau.py $Z/werkzeug/namen/
cp hl/schuhfakt.py schuhdaten.mjs hl/sr_bau.py hl/fm_bau.py hl/ta_bau.py hl/ht_opt.py hl/br_bau.py sperrzurueck.mjs $Z/werkzeug/auswahl/
cp hl/bulkkat.mjs hl/tier_kat.py $Z/werkzeug/kategorie/
mkdir -p $Z/listen/namen; cp hl/sr_neu1.txt hl/sr_neu2.txt hl/schuh_neu.txt hl/fm_neu.txt hl/ta_neu.txt hl/ht_neu.txt $Z/listen/namen/
for f in schuh_mo sr_mo mt_mo sr_tg mt_tg sr_gk tf_eb mt_eb fm_mo fm_tg ta_mo ta_tg gk_all gk2_all gk3_all br_sa br_mo ht_sa ht_on ht_tg; do [ -f $f.json ] && gzip -9 -n -c $f.json > $Z/listen/$f.json.gz; done
[ -f hl/sfk2.json ] && gzip -9 -n -c hl/sfk2.json > $Z/listen/sfk2.json.gz
gzip -9 -n -c hl/neue_namen.json > $Z/listen/neue_namen.json.gz
# Zum Schluss: Begründungen aus allen Listen und Sicherungen nehmen (öffentliches Repo)
cp grundweg.py $Z/werkzeug/; python3 grundweg.py $Z
