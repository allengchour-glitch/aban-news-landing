#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KI-Helfer: Stripe-Abo einrichten (idempotent, Trockenlauf als Vorgabe).

Legt an (nur mit LIVE=1 und STRIPE_API_KEY):
  - 2 Produkte (Starter, Pro) mit Monatspreisen in CHF und festen lookup_keys
    (ki_helfer_starter_monat, ki_helfer_pro_monat; functions/_helfer.mjs erkennt das Paket daran)
  - je einen Payment Link im Abo-Modus mit 14 Tagen Testphase, Weiterleitung auf ki-helfer-start.html
  - eine Kundenportal-Konfiguration (kündigen zum Periodenende, Paket wechseln, Zahlungsmittel, Rechnungen)
Schreibt data/ki-helfer-stripe.json (nur IDs und öffentliche Links, keine Geheimnisse).

    python3 automation/stripe_abo_sync.py            # Trockenlauf
    LIVE=1 python3 automation/stripe_abo_sync.py     # anlegen
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = REPO / "data" / "ki-helfer-stripe.json"
SITE = os.environ.get("ABAN_SITE_URL", "https://abannews.com").rstrip("/")
API = os.environ.get("STRIPE_API_BASE", "https://api.stripe.com/v1")
PLAENE = [
    {"plan": "starter", "name": "KI-Helfer Starter", "cents": 2900, "lookup": "ki_helfer_starter_monat",
     "desc": "Offerten und E-Mail-Antworten, 100 Entwürfe pro Monat"},
    {"plan": "pro", "name": "KI-Helfer Pro", "cents": 7900, "lookup": "ki_helfer_pro_monat",
     "desc": "Offerten, E-Mails, Bewertungen und Social Media, 600 Entwürfe pro Monat"},
]
TRIAL_TAGE = 14


def api(method: str, path: str, key: str, params: list[tuple] | None = None) -> dict:
    data = urllib.parse.urlencode(params or []).encode() if method == "POST" else None
    url = f"{API}{path}" + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def plan_params(p: dict, prod: str) -> list[tuple]:
    return [("product", prod), ("unit_amount", str(p["cents"])), ("currency", "chf"),
            ("recurring[interval]", "month"), ("lookup_key", p["lookup"]), ("nickname", p["name"])]


def link_params(price: str, plan: str) -> list[tuple]:
    return [("line_items[0][price]", price), ("line_items[0][quantity]", "1"),
            ("subscription_data[trial_period_days]", str(TRIAL_TAGE)),
            ("subscription_data[metadata][plan]", plan), ("metadata[ki_helfer]", plan),
            ("allow_promotion_codes", "true"),
            ("after_completion[type]", "redirect"),
            ("after_completion[redirect][url]", f"{SITE}/ki-helfer-start.html?session_id={{CHECKOUT_SESSION_ID}}")]


def portal_params(state: dict) -> list[tuple]:
    p = [("business_profile[headline]", "KI-Helfer für Kleinfirmen: Abo verwalten"),
         ("business_profile[privacy_policy_url]", f"{SITE}/ki-helfer-datenschutz.html"),
         ("business_profile[terms_of_service_url]", f"{SITE}/ki-helfer.html#bedingungen"),
         ("default_return_url", f"{SITE}/ki-helfer-app.html"),
         ("features[invoice_history][enabled]", "true"),
         ("features[payment_method_update][enabled]", "true"),
         ("features[customer_update][enabled]", "true"),
         ("features[customer_update][allowed_updates][]", "email"),
         ("features[customer_update][allowed_updates][]", "address"),
         ("features[subscription_cancel][enabled]", "true"),
         ("features[subscription_cancel][mode]", "at_period_end"),
         ("features[subscription_update][enabled]", "true"),
         ("features[subscription_update][default_allowed_updates][]", "price"),
         ("features[subscription_update][proration_behavior]", "create_prorations")]
    for i, pl in enumerate(PLAENE):
        s = state.get(pl["plan"], {})
        if s.get("product") and s.get("price"):
            p += [(f"features[subscription_update][products][{i}][product]", s["product"]),
                  (f"features[subscription_update][products][{i}][prices][]", s["price"])]
    return p


def main() -> int:
    live = os.environ.get("LIVE") == "1"
    key = os.environ.get("STRIPE_API_KEY", "").strip()
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if not live:
        for p in PLAENE:
            s = state.get(p["plan"], {})
            print(f"PLAN {p['plan']}: CHF {p['cents']/100:.2f}/Monat, {TRIAL_TAGE} Tage Test, lookup {p['lookup']}"
                  f" -> {'vorhanden ' + s.get('link', '') if s.get('link') else 'würde angelegt'}")
        print("PLAN Kundenportal:", "vorhanden " + state.get("portal_config", "") if state.get("portal_config") else "würde angelegt")
        print("Trockenlauf: nichts geändert (LIVE=1 legt an).")
        return 0
    if not key.startswith(("sk_", "rk_")):
        print("::error::STRIPE_API_KEY fehlt oder ist kein geheimer Schlüssel.")
        return 2
    try:
        for p in PLAENE:
            s = state.get(p["plan"], {})
            if not s.get("product"):
                prod = api("POST", "/products", key, [("name", p["name"]), ("description", p["desc"]),
                                                      ("metadata[ki_helfer]", p["plan"])])
                s["product"] = prod["id"]
                print(f"✓ Produkt {p['plan']}: {prod['id']}")
            if not s.get("price"):
                found = api("GET", "/prices", key, [("lookup_keys[]", p["lookup"]), ("active", "true")]).get("data", [])
                ok = [x for x in found if x.get("unit_amount") == p["cents"] and x.get("currency") == "chf"
                      and (x.get("recurring") or {}).get("interval") == "month"]
                if ok:
                    s["price"] = ok[0]["id"]
                    print(f"• Preis {p['plan']} vorhanden: {s['price']}")
                else:
                    price = api("POST", "/prices", key, plan_params(p, s["product"]) + [("transfer_lookup_key", "true")])
                    s["price"] = price["id"]
                    print(f"✓ Preis {p['plan']}: {price['id']}")
            if not s.get("link"):
                link = api("POST", "/payment_links", key, link_params(s["price"], p["plan"]))
                s["link"], s["link_id"] = link["url"], link["id"]
                print(f"✓ Bezahllink {p['plan']}: {link['url']}")
            s["cents"] = p["cents"]
            state[p["plan"]] = s
            STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if not state.get("portal_config"):
            cfg = api("POST", "/billing_portal/configurations", key, portal_params(state))
            state["portal_config"] = cfg["id"]
            print(f"✓ Kundenportal: {cfg['id']}")
        state["trial_tage"] = TRIAL_TAGE
        STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except urllib.error.HTTPError as e:
        print(f"::error::Stripe HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}")
        return 1
    # Frisch zurücklesen: Links aktiv, Preise passen
    fehler = 0
    for p in PLAENE:
        s = state[p["plan"]]
        pr = api("GET", f"/prices/{s['price']}", key)
        pl = api("GET", f"/payment_links/{s['link_id']}", key)
        gut = pr.get("unit_amount") == p["cents"] and pr.get("lookup_key") == p["lookup"] and pl.get("active") is True
        print(("✓" if gut else "✗") + f" Rücklesen {p['plan']}: Preis {pr.get('unit_amount')} {pr.get('currency')}, lookup {pr.get('lookup_key')}, Link aktiv {pl.get('active')}")
        fehler += 0 if gut else 1
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
