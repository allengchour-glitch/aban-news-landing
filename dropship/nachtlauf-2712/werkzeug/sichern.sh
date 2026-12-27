#!/bin/bash
# Werkzeuge und Sicherungen ins Repo legen (keine Rohdaten des Lieferanten, keine Einkaufspreise)
S=/tmp/claude-0/s/427061884732/scratchpad; Z=$S/wtsg/dropship/nachtlauf-2712
mkdir -p $Z/werkzeug/bildmodell $Z/werkzeug/groessentabelle $Z/sicherung $Z/listen
cd $S/gmc
for f in artsetzen.mjs titeljob.py umfang.py properson.mjs groessefix.mjs varbild.mjs varblatt.py modebulk.mjs varbulk.mjs optsetzen.mjs entwurf5.mjs nurtag.mjs drcj.mjs sichern.sh zollname.mjs; do cp $f $Z/werkzeug/; done
cp $S/tk/g.mjs $Z/werkzeug/g.mjs; cp $S/tk/hoch.mjs $Z/werkzeug/ 2>/dev/null
for f in grholen.mjs grbild.py grladen.py grlesen.py grtafel.py grauswert.py grhtml.py grsetzen.mjs grschleife.sh grblatt.py; do cp $f $Z/werkzeug/groessentabelle/; done
cp $S/web2612/tafel.cjs $Z/werkzeug/groessentabelle/; cp $S/bildmodell/skripte/*.py $S/bildmodell/skripte/*.mjs $Z/werkzeug/bildmodell/; cp $S/bildmodell/konflikt.py $Z/werkzeug/bildmodell/
for f in titel1 titel2 titel3 titel4 korr1 korr2; do [ -f $f.txt ] && cp $f.txt $Z/listen/; done
for f in p_mode p_konf p_um p_tasche p_schuh; do [ -f $S/bildmodell/$f.json ] && gzip -9 -n -c $S/bildmodell/$f.json > $Z/listen/$f.json.gz; done
for f in art-vorher.jsonl gf-vorher.jsonl pp-vorher.jsonl opt-vorher.jsonl entwurf-vorher.jsonl nurtag-vorher.txt remap-vorher.jsonl ring-vorher.jsonl teilen-vorher.jsonl; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in grsetzen-ledger.txt gf-ledger.txt pp-ledger.txt; do [ -f $f ] && gzip -9 -n -c $f > $Z/sicherung/$f.gz; done
for f in marke_*.json weg*.json; do cp $f $Z/sicherung/liste-$f; done
du -sh $Z
