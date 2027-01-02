cd /tmp/claude-0/s/427061884732/scratchpad/gmc
i=0;while [ $i -lt 908 ]; do j=$((i+60)); n=$((i/60)); [ -f hl/dm$n.png ] || ../ocrv/bin/python3 galidx.py hl/dm_h.json hl/dm$n.png 165 2 10 $i $j | tail -n 1; i=$j; done; echo FERTIG
