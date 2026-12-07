#!/usr/bin/env python3
"""kasse_konfig_wache.py — meldet jede UNBEKANNTE Änderung an Apps und Kassen-Konfiguration (02.12.2026, «verbessere alles gratis mögliche»).

ANLASS (Spähtrupp «kasse» 02.12.): `appInstallations` ist lesbar (am 14.09. «access denied»). 34 Apps, darunter «SMART Checkout Rules» mit Rechten für
Zahlarten/Versand/Validierung — im Gedächtnis unbekannt; das veröffentlichte Checkout-Profil änderte sich am 02.11. 23:19 UTC ohne Eintrag. Es gab nur den
Tarif-Wächter (kassen_sentinel), keinen Wächter für Apps oder Kassen-Konfiguration. Wer eine App mit write_checkouts/Zahlungs-/Versand-Anpassung installiert,
kann Zahlarten verstecken oder Tarife ändern — und die Conversion sinkt, ohne dass jemand es merkt.

MISST (nur lesen): Apps mit Handle + Rechte-Hash + kritischen Rechten · veröffentlichtes Checkout-Profil (updatedAt) · Zahlungs-/Versand-Anpassungen, Funktionen,
Script-Tags, Versanddienste (Zahl) · Kassen-Einstellungen (Pflicht-Login, Wallets, SMS-Häkchen, Preise inkl. MwSt).
BASIS: dropship/_kasse_konfig_stand.json (Erststand = Messung 02.12.2026). Abweichung → «⚠️ …»; Quittung = `--quittieren` (übernimmt den heutigen Stand).
Zeile: «KASSE-KONFIG: ok (34 Apps · 0 Funktionen · 0 Zahl-/Versand-Anpassungen · Kasse 02.11. · Login-Pflicht aus)». Rückweg: Datei und Aufseher-Block löschen.
⚠️ 07.12.2026: «Kasse <Datum>» (checkoutProfiles.updatedAt) ist NICHT der Zeitpunkt, an dem die Seite «Einstellungen → Checkout» gespeichert wurde: Opt-in und Trinkgeld waren live, der Zeitstempel blieb 02.11. Beweis für Kassen-Einstellungen ist nur die Live-Kasse (`/opt/node22/bin/node tools/kaufweg_handy.mjs --aus /tmp/kaufweg_kasse`, Schritt 7 + schritt-7-voll.png).
Aufruf: python3 automation/kasse_konfig_wache.py [--selbsttest] [--quittieren]
"""
import hashlib, json, os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
STAND = os.environ.get("KK_STAND") or os.path.join(REPO, "dropship", "_kasse_konfig_stand.json")
KRITISCH = ("checkout", "payment", "delivery_customization", "validation", "shipping", "script_tag", "cart_transform", "order_edits")

Q = '''{ appInstallations(first:100){ nodes{ app{ handle title } accessScopes{ handle } } }
  checkoutProfiles(first:10){ nodes{ id name isPublished updatedAt } }
  shopifyFunctions(first:50){ nodes{ id } }
  deliveryCustomizations(first:50){ nodes{ id enabled } }
  paymentCustomizations(first:50){ nodes{ id enabled } }
  scriptTags(first:50){ nodes{ id } }
  carrierServices(first:50){ nodes{ id name active } }
  shop{ customerAccountsV2{ loginRequiredAtCheckout } marketingSmsConsentEnabledAtCheckout taxesIncluded paymentSettings{ supportedDigitalWallets } } }'''


def messen(d):
    """GraphQL-Antwort → vergleichbarer Zustand."""
    apps = {}
    for n in (d.get("appInstallations") or {}).get("nodes") or []:
        sc = sorted(x["handle"] for x in n.get("accessScopes") or [])
        apps[n["app"]["handle"]] = {"titel": n["app"]["title"], "scopes": len(sc), "hash": hashlib.sha1("|".join(sc).encode()).hexdigest()[:12],
                                    "kritisch": [s for s in sc if any(k in s for k in KRITISCH)], "alle": sc}
    pub = [p for p in (d.get("checkoutProfiles") or {}).get("nodes") or [] if p.get("isPublished")]
    sh = d.get("shop") or {}
    return {
        "apps": apps,
        "kasse": {"id": pub[0]["id"], "name": pub[0]["name"], "updatedAt": pub[0]["updatedAt"]} if pub else {},
        "funktionen": len((d.get("shopifyFunctions") or {}).get("nodes") or []),
        "versand_anpassungen": len([x for x in (d.get("deliveryCustomizations") or {}).get("nodes") or [] if x.get("enabled")]),
        "zahl_anpassungen": len([x for x in (d.get("paymentCustomizations") or {}).get("nodes") or [] if x.get("enabled")]),
        "script_tags": len((d.get("scriptTags") or {}).get("nodes") or []),
        "versanddienste": sorted(x["name"] for x in (d.get("carrierServices") or {}).get("nodes") or [] if x.get("active")),
        "login_pflicht": bool(((sh.get("customerAccountsV2") or {}).get("loginRequiredAtCheckout"))),
        "wallets": sorted((sh.get("paymentSettings") or {}).get("supportedDigitalWallets") or []),
        "sms_haekchen": bool(sh.get("marketingSmsConsentEnabledAtCheckout")),
        "preise_inkl_mwst": bool(sh.get("taxesIncluded")),
    }


def vergleich(alt, neu):
    """→ Liste von Abweichungen (Klartext). Leer = unverändert."""
    f = []
    aa, na = alt.get("apps", {}), neu.get("apps", {})
    for h in sorted(set(na) - set(aa)):
        k = na[h]["kritisch"]
        f.append(f"neue App «{na[h]['titel']}» ({h}, {na[h]['scopes']} Rechte" + (f", kritisch: {', '.join(k[:4])}{'…' if len(k) > 4 else ''}" if k else "") + ")")
    for h in sorted(set(aa) - set(na)):
        f.append(f"App entfernt «{aa[h]['titel']}» ({h})")
    for h in sorted(set(aa) & set(na)):
        if aa[h]["hash"] != na[h]["hash"]:
            plus = sorted(set(na[h]["alle"]) - set(aa[h].get("alle", [])))
            minus = sorted(set(aa[h].get("alle", [])) - set(na[h]["alle"]))
            f.append(f"Rechte geändert «{na[h]['titel']}»" + (f" +{','.join(plus[:5])}" if plus else "") + (f" −{','.join(minus[:5])}" if minus else ""))
    if alt.get("kasse", {}).get("updatedAt") != neu.get("kasse", {}).get("updatedAt"):
        f.append(f"Kassen-Konfiguration «{neu.get('kasse', {}).get('name', '?')}» geändert: {alt.get('kasse', {}).get('updatedAt')} → {neu.get('kasse', {}).get('updatedAt')}")
    for k, name in (("funktionen", "Shopify-Funktionen"), ("versand_anpassungen", "Versand-Anpassungen"), ("zahl_anpassungen", "Zahlarten-Anpassungen"), ("script_tags", "Script-Tags")):
        if neu.get(k, 0) > alt.get(k, 0):
            f.append(f"{name}: {alt.get(k, 0)} → {neu.get(k)}")
    if neu.get("versanddienste") != alt.get("versanddienste"):
        f.append(f"Versanddienste: {alt.get('versanddienste')} → {neu.get('versanddienste')}")
    if neu.get("login_pflicht") and not alt.get("login_pflicht"):
        f.append("Pflicht-Login an der Kasse eingeschaltet")
    gone = sorted(set(alt.get("wallets", [])) - set(neu.get("wallets", [])))
    if gone:
        f.append("Wallet entfernt: " + ", ".join(gone))
    if neu.get("sms_haekchen") and not alt.get("sms_haekchen"):
        f.append("SMS-Häkchen an der Kasse eingeschaltet")
    if alt.get("preise_inkl_mwst") is not None and neu.get("preise_inkl_mwst") != alt.get("preise_inkl_mwst"):
        f.append("Preise inkl. MwSt umgestellt")
    return f


def zeile(neu, abw):
    k = neu.get("kasse", {}).get("updatedAt", "")[:10]
    k = f"{k[8:10]}.{k[5:7]}." if len(k) == 10 else "?"
    z = (f"{len(neu['apps'])} Apps · {neu['funktionen']} Funktionen · {neu['zahl_anpassungen']} Zahl-/{neu['versand_anpassungen']} Versand-Anpassungen · "
         f"Kasse {k} · Login-Pflicht {'AN' if neu['login_pflicht'] else 'aus'}")
    return ("KASSE-KONFIG: ⚠️ " + "; ".join(abw) + f"  [{z}]  — Quittung: python3 automation/kasse_konfig_wache.py --quittieren") if abw else f"KASSE-KONFIG: ok ({z})"


def selbsttest():
    f = []
    def d(apps, upd="2026-11-02T23:19:14Z", fn=0, zp=0, login=False, wallets=("APPLE_PAY",)):
        return {"appInstallations": {"nodes": [{"app": {"handle": h, "title": h.upper()}, "accessScopes": [{"handle": s} for s in sc] } for h, sc in apps.items()]},
                "checkoutProfiles": {"nodes": [{"id": "1", "name": "K", "isPublished": True, "updatedAt": upd}, {"id": "2", "name": "alt", "isPublished": False, "updatedAt": "2020-01-01T00:00:00Z"}]},
                "shopifyFunctions": {"nodes": [{"id": "x"}] * fn}, "deliveryCustomizations": {"nodes": []}, "paymentCustomizations": {"nodes": [{"id": "p", "enabled": True}] * zp},
                "scriptTags": {"nodes": []}, "carrierServices": {"nodes": [{"id": "c", "name": "Collective", "active": True}]},
                "shop": {"customerAccountsV2": {"loginRequiredAtCheckout": login}, "marketingSmsConsentEnabledAtCheckout": False, "taxesIncluded": True,
                         "paymentSettings": {"supportedDigitalWallets": list(wallets)}}}
    basis = messen(d({"judgeme": ["read_products"], "flow": ["read_orders"]}))
    if vergleich(basis, messen(d({"judgeme": ["read_products"], "flow": ["read_orders"]}))): f.append("gleicher Stand meldet")
    a = vergleich(basis, messen(d({"judgeme": ["read_products"], "flow": ["read_orders"], "neu": ["write_checkouts", "read_orders"]})))
    if not (len(a) == 1 and "neue App" in a[0] and "write_checkouts" in a[0]): f.append(f"neue App: {a}")
    a = vergleich(basis, messen(d({"judgeme": ["read_products", "write_shipping"], "flow": ["read_orders"]})))
    if not (len(a) == 1 and "Rechte geändert" in a[0] and "+write_shipping" in a[0]): f.append(f"Rechte: {a}")
    a = vergleich(basis, messen(d({"judgeme": ["read_products"], "flow": ["read_orders"]}, upd="2026-12-05T10:00:00Z")))
    if not (len(a) == 1 and "Kassen-Konfiguration" in a[0]): f.append(f"Kasse: {a}")
    a = vergleich(basis, messen(d({"judgeme": ["read_products"]})))
    if not (len(a) == 1 and "App entfernt" in a[0]): f.append(f"entfernt: {a}")
    a = vergleich(basis, messen(d({"judgeme": ["read_products"], "flow": ["read_orders"]}, zp=1, fn=1, login=True, wallets=())))
    if len(a) != 4: f.append(f"Zahl/Funktion/Login/Wallet: {a}")
    ok = zeile(basis, [])
    if not ok.startswith("KASSE-KONFIG: ok (2 Apps") or "Kasse 02.11." not in ok or "Login-Pflicht aus" not in ok: f.append(f"Zeile: {ok}")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  "); sys.exit(1)
    print("Selbsttest OK (7 Fälle)")


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    print("START " + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    from chatgpt_landeseiten_wache import gql
    try:
        neu = messen(gql(Q))
    except Exception as e:
        print(f"KASSE-KONFIG: unklar — {str(e)[:140]}"); print("FERTIG"); return 1
    if not neu["apps"] or not neu["kasse"]:
        print("KASSE-KONFIG: unklar — Apps oder veröffentlichtes Checkout-Profil nicht lesbar"); print("FERTIG"); return 1
    if "--quittieren" in sys.argv or not os.path.exists(STAND):
        json.dump(neu, open(STAND, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
        print("KASSE-KONFIG: Stand gespeichert (" + ("Quittung" if "--quittieren" in sys.argv else "Erststand") + ") — " + zeile(neu, []).split("(", 1)[1].rstrip(")"))
        print("FERTIG"); return 0
    alt = json.load(open(STAND, encoding="utf-8"))
    print(zeile(neu, vergleich(alt, neu)))
    print("FERTIG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
