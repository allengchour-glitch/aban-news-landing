"""Vergleicht die Regeln der 93 Kinder + Hub vor/nach dem Schnitt (nur lesen). Aufruf: kinder_vergleich.py vorher.json nachher.json"""
import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
def norm(k):
    r = k.get("regeln") or []
    return (bool(k.get("smart")), k.get("angewandt_oder"), sorted((x["column"], x["relation"], x["condition"].lower()) for x in r), k.get("sortOrder"), k.get("titel"))
ka = {k["handle"]: k for k in a["kollektionen"]}; kb = {k["handle"]: k for k in b["kollektionen"]}
print("Kinder vorher/nachher:", len(ka), len(kb), "· Menüpunkte", a.get("menue_punkte"), b.get("menue_punkte"))
fehlt = sorted(set(ka) ^ set(kb))
print("nur in einer Menge:", fehlt)
diff = [h for h in ka if h in kb and norm(ka[h]) != norm(kb[h])]
print("Regel/Sortierung/Titel geändert:", diff)
upd = [h for h in ka if h in kb and ka[h].get("updatedAt") != kb[h].get("updatedAt")]
print("updatedAt geändert (Kinder):", upd)
zaehl = {h: (ka[h].get("anzahl_admin"), kb[h].get("anzahl_admin")) for h in ka if h in kb and ka[h].get("anzahl_admin") != kb[h].get("anzahl_admin")}
print("Admin-Zähler anders (alle Status):", len(zaehl), dict(list(zaehl.items())[:8]))
ha, hb = a["hub"], b["hub"]
print("Hub vorher:", ("ODER" if ha["angewandt_oder"] else "UND"), len(ha["regeln"]), "Regeln, Admin alle Status", ha["anzahl_admin"], "updatedAt", ha["updatedAt"])
print("Hub nachher:", ("ODER" if hb["angewandt_oder"] else "UND"), len(hb["regeln"]), "Regeln, Admin alle Status", hb["anzahl_admin"], "updatedAt", hb["updatedAt"])
