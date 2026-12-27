for i in $(seq 1 60); do grep -q fertig export_ek.txt && break; sleep 5; done
/opt/node22/bin/node export_gew.mjs gewichte.jsonl > export_gew.txt 2>&1
