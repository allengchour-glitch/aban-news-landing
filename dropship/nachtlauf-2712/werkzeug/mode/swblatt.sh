cd /tmp/claude-0/s/427061884732/scratchpad/gmc; export SHOPIFY_SHOP=au3j0y-hq.myshopify.com
N=$(python3 -c "import json;print(len(json.load(open('hl/sw_h.json'))))")
for ((i=0;i*60<N;i++)); do ../ocrv/bin/python3 galidx.py hl/sw_h.json hl/sw$i.png 165 2 10 $((i*60)) $((i*60+60)) > hl/sw$i.log 2>&1; done; echo FERTIG
