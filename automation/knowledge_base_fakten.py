#!/usr/bin/env python3
"""knowledge_base_fakten.py — füllt die «Knowledge Base Facts» für KI-Assistenten (ChatGPT, Copilot, Shop) (07.10.2026).

ANLASS (Betreiber 07.10. 20:00 «knowledge installiert»): Die Shopify-App «Knowledge Base» legte 10 Fakten als Metaobjekte
`shopify--knowledge-base-fact` an — alle unveröffentlicht, nur mit KI-Vorschlägen. GEMESSEN: mehrere Vorschläge sind FALSCH
und hätten über ChatGPT/Copilot an Kundinnen gehen können: «verzichtet auf Zwischenhändler» (wir sind Direktversand ab
Lieferant), «Preise 50–70 % unter Boutiquen» (nicht belegt), «Schweizer Qualität», «Geschwindigkeit», Geschenkbelege /
Geschenkverpackung / Gutscheine = ja (alle drei gemessen 0; Quelle laut App /pages/ueber-uns — dort steht nichts davon).
Jeder Wert hier ist belegt: Richtlinien (Versand/Rückgabe/AGB/Impressum), Seite «Über uns», Admin-API-Zählungen.
Ledger dropship/_knowledge_base_fakten.tsv (handle, alter Wert, neuer Wert). Rückweg: published=false.
  python3 automation/knowledge_base_fakten.py          # Trockenlauf
  SCHARF=1 python3 automation/knowledge_base_fakten.py
  python3 automation/knowledge_base_fakten.py --wache   # eine Zeile «KNOWLEDGE-BASE: …» für den Aufseher (täglich)
Wache: meldet Fakten, die die App NEU angelegt hat (Handle nicht in FAKTEN — Vorschläge ungeprüft) und belegte Fakten,
deren Wert jemand/etwas geändert hat. Schreibt nichts.
"""
import json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER); sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
LEDGER = os.path.join(REPO, "dropship", "_knowledge_base_fakten.tsv")

FAKTEN = {   # handle → (feld, wert, beleg)
    "business_dna_business_overview": ("value_string",
        "LuxeStyle CH ist ein Einzelunternehmen von Alleng Chour aus Belp, gegründet 2026. Der Shop bietet eine Auswahl von über "
        "40'000 Artikeln aus Mode, Schmuck & Uhren, Beauty, Technik und Wohnen und liefert in die Schweiz und nach Liechtenstein. "
        "Der grösste Teil wird direkt ab Lieferantenlager verschickt (in die Schweiz 10–20 Werktage); Artikel ab Schweizer Lager "
        "kommen in 5–20 Werktagen — das genaue Datum steht beim Artikel und in der Kasse. Nach Liechtenstein "
        "kostet der Versand CHF 14.90 und dauert 15–45 Tage. Bezahlung mit TWINT, Klarna, Karte, PayPal, Apple Pay oder "
        "Google Pay; 30 Tage Rückgabe.",
        "Versand-/Rückgabe-Richtlinie (CH + LI seit 09.10.2026), AGB (Zahlungsmittel), Impressum, /pages/ueber-uns; "
        "27.12.2026: CH-Lager 2–3 → 5–20 Werktage (Kasse: Bearbeitung P1D + Transit 4–19, Profil «CH-Lager»; gemessen 0 von 3 Bestellungen in 2–3), EU-Lager-Satz 2–7 "
        "gestrichen (die Kasse rechnet für eu-lager-Ware 10–20) — Wächter: kassen_lieferdatum_wache.py «ZUSAGE CH-LAGER»"),
    "target_audience": ("value_string",
        "Erwachsene in der Schweiz und in Liechtenstein, die online Mode, Schmuck & Uhren, Beauty, Technik und Wohnideen zu "
        "fairen Preisen kaufen und Lieferzeit, Rückgabe und Endpreis vor dem Kauf klar sehen wollen.",
        "Markt «Switzerland» = [CH, LI] (Shopify Markets, 09.10.2026), Sortiment 20 Welten"),
    "brand_info_main_brands": ("value_string_list", ["LuxeStyle"],
        "productVendors: 51'475 von 51'476 aktiven Produkten tragen den Hersteller «LuxeStyle» (07.10.)"),
    "business_dna_brand_values": ("value_string_list",
        ["Ehrliche Lieferzeit je Artikel", "Direkt ab Lieferantenlager, Preise ohne Streichpreise", "30 Tage Rückgabe",
         "Persönlicher Service aus Belp", "Keine erfundenen Bewertungen", "Keine versteckten Kosten"],
        "/pages/ueber-uns («Mein Versprechen», «Was du bei uns NICHT findest»); 02.12.2026: Boutique-Vergleiche aus der Seite entfernt (unbelegt), Stichprobe 750 Produkte: 0 Vergleichspreise"),
    "business_dna_brand_aesthetic": ("value_string_list", ["Modern", "Minimalistisch", "Schwarz und Gold", "Klar und übersichtlich"],
        "Marken-Schriftzug LUXESTYLE in Gold auf Schwarz (Reels, Startseite)"),
    "business_info_start_year": ("value_number", "2026.0", "/pages/ueber-uns «seit 2026» (Feld value_number, nicht value_string — 02.12.2026 gemessen: so führt es die App)"),
    "gift_services_info_gift_cards_available": ("value_boolean", True, "Produkt luxestyle-gutschein ACTIVE, isGiftCard, CHF 25/50/100, digital per E-Mail (02.12.2026), /pages/geschenkkarte-schweiz, AGB «Geschenkkarten»"),
    "gift_services_info_gift_receipts_available": ("value_boolean", False, "kein Geschenkbeleg-Angebot im Shop oder in den Richtlinien"),
    "gift_services_info_gift_wrapping_available": ("value_boolean", False, "0 Produkte «Geschenkverpackung»/«Geschenkservice» (07.10.)"),
    "second_hand_info_is_second_hand": ("value_boolean", False, "0 aktive mit generalüberholt/Refurbished/gebraucht/B-Ware (07.10.)"),
}


def main():
    r = gql('{metaobjects(type:"shopify--knowledge-base-fact",first:100){nodes{id handle fields{key value}}}}')
    alle = {n["handle"]: n for n in r["metaobjects"]["nodes"]}
    ok = fehl = 0
    for h, (feld, wert, beleg) in FAKTEN.items():
        n = alle.get(h)
        if not n:
            print(f"   fehlt in der App: {h}"); continue
        alt = {f["key"]: f["value"] for f in n["fields"]}
        neu = json.dumps(wert, ensure_ascii=False) if isinstance(wert, list) else ("true" if wert is True else "false" if wert is False else wert)
        gleich = lambda a, b: (json.loads(a) == json.loads(b)) if (a or "").startswith("[") and (b or "").startswith("[") else a == b
        if gleich(alt.get(feld), neu) and alt.get("published") == "true":
            print(f"{h:45s} schon gesetzt"); continue
        print(f"{h:45s} {feld:18s} → {str(neu)[:90]}")
        if not SCHARF:
            continue
        r = gql('mutation($id:ID!,$m:MetaobjectUpdateInput!){metaobjectUpdate(id:$id,metaobject:$m){metaobject{fields{key value}} userErrors{field message}}}',
                {"id": n["id"], "m": {"fields": [{"key": feld, "value": neu}, {"key": "published", "value": "true"}]}})
        u = r["metaobjectUpdate"]
        ist = {f["key"]: f["value"] for f in ((u.get("metaobject") or {}).get("fields") or [])}
        if not u["userErrors"] and gleich(ist.get(feld), neu) and ist.get("published") == "true":
            ok += 1
            with open(LEDGER, "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{h}\t{alt.get(feld) or ''}\t{neu}\t{beleg}\n")
        else:
            fehl += 1; print("   ⚠️", u["userErrors"] or ist)
    print(f"FERTIG: {ok} gesetzt + veröffentlicht, {fehl} Fehler" if SCHARF else "FERTIG (trocken)")


def wache():
    try:
        r = gql('{metaobjects(type:"shopify--knowledge-base-fact",first:100){nodes{handle fields{key value}}}}')
    except Exception as e:
        print(f"KNOWLEDGE-BASE: unklar ({type(e).__name__})"); return
    neu, weg = [], []
    for n in r["metaobjects"]["nodes"]:
        f = {x["key"]: x["value"] for x in n["fields"]}
        if n["handle"] not in FAKTEN:
            # 02.12.2026: nur VERÖFFENTLICHTE Fakten mit eigener Aussage sind ein Risiko. Verweise auf Richtlinien/Adresse/Zahlarten (value_reference shopify://…,
            # Quelle «admin») und unveröffentlichte Vorschläge der App enthalten keine freie Behauptung — kein Befund (sonst warnt der Wächter täglich ins Leere).
            if f.get("published") != "true" or (f.get("value_reference") or "").startswith("shopify://") and not any(
                    f.get(k) for k in ("value_string", "value_string_list", "value_boolean", "value_number")):
                continue
            neu.append(n["handle"]); continue
        feld, wert, _ = FAKTEN[n["handle"]]
        soll = json.dumps(wert, ensure_ascii=False) if isinstance(wert, list) else ("true" if wert is True else "false" if wert is False else wert)
        ist = f.get(feld) or ""
        gleich = (json.loads(ist) == json.loads(soll)) if ist.startswith("[") and soll.startswith("[") else ist == soll
        if not gleich or f.get("published") != "true":
            weg.append(n["handle"])
    if neu or weg:
        print(f"⚠️ KNOWLEDGE-BASE: {len(neu)} neue Fakten ungeprüft ({', '.join(neu[:4])}) · {len(weg)} abweichend ({', '.join(weg[:4])})"
              f" → automation/knowledge_base_fakten.py prüfen")
    else:
        print(f"KNOWLEDGE-BASE: {len(FAKTEN)}/{len(FAKTEN)} Fakten belegt + veröffentlicht")


if __name__ == "__main__":
    wache() if "--wache" in sys.argv else main()
