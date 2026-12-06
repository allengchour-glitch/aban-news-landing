#!/usr/bin/env python3
"""Test für lagerstand_hygiene.printful_lieferbar (06.12.2026): regionsbewusstes Urteil, jede Printful-SKU-Form, nie auf Verdacht entsperren.
Aufruf (Repo-Wurzel): python3 automation/lagerstand_hygiene_pod_test.py — ohne Netz, Exit 0 = grün."""
import io, json, os, sys
os.environ["PRINTFUL_API_KEY"] = "test"
sys.path.insert(0, os.path.join(os.getcwd(), "automation"))
import lagerstand_hygiene as H  # noqa: E402

H.time.sleep = lambda s: None
KAT = {
    1: {"US": "in_stock", "EU": "in_stock"},                       # lieferbar
    2: {"US": "supplier_out_of_stock", "EU": "supplier_out_of_stock", "EU_LV": "supplier_out_of_stock"},   # EU aus
    3: {"US": "stocked_on_demand", "EU": "stocked_on_demand"},     # Druck auf Bestellung (in_stock-Feld waere False)
    4: {"US": "in_stock"},                                         # nur US gelistet → im Shop gewollt kaufbar
    5: {"US": "in_stock", "EU": "preorder"},                       # unbekannter Status → nie entsperren
}


class Antwort(io.BytesIO):
    pass


def fake_urlopen(req, timeout=0):
    i = int(req.full_url.rsplit("/", 1)[1])
    if i not in KAT:
        raise OSError("404")
    return Antwort(json.dumps({"result": {"variant": {"in_stock": False, "availability_status": [{"region": r, "status": s} for r, s in KAT[i].items()]}}}).encode())


H.urllib.request.urlopen = fake_urlopen
V = lambda *skus: [{"sku": s} for s in skus]  # noqa: E731
FAELLE = [
    ("EU lieferbar (9000001_) → True", V("9000001_1"), True),
    ("EU aus → False", V("9000001_2"), False),
    ("on demand, Feld in_stock=False → True", V("9000001_3"), True),
    ("nur US gelistet → True", V("9000001_4"), True),
    ("unbekannter Status → False", V("9000001_5"), False),
    ("andere SKU-Form 5599797_ lieferbar → True", V("5599797_1"), True),
    ("andere SKU-Form 5599797_ EU aus → False (früher still True!)", V("5599797_2"), False),
    ("LS-Form LS518_ EU aus → False", V("LS518_2"), False),
    ("eine lieferbare + eine ausverkaufte → False", V("9000001_1", "9000001_2"), False),
    ("Printful kennt die ID nicht (Fehler) → False", V("9000001_99"), False),
    ("eigene Druckware ohne Printful-SKU → True (kein Abgleich, wie bisher)", V("TRANSFER-A3"), True),
    ("leere Liste → True", [], True),
]
fehler = []
for name, vs, erw in FAELLE:
    ist = H.printful_lieferbar(vs)
    if ist != erw:
        fehler.append("%s: ist %s" % (name, ist))
os.environ.pop("PRINTFUL_API_KEY")
if H.printful_lieferbar(V("9000001_1")) is not False:
    fehler.append("ohne Schlüssel muss False kommen")
for f in fehler:
    print("FEHLER:", f)
print("lagerstand_hygiene_pod_test: %d Prüfungen, %d Fehler" % (len(FAELLE) + 1, len(fehler)))
sys.exit(1 if fehler else 0)
