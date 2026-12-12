"""Offline prüfen mit python formular.py VERZEICHNIS. Keine echten Uploads oder Warenkörbe."""
import base64
import hashlib
import json
import shutil
import sys
from pathlib import Path

SHA = "23fe4b1286ae35c6caf9f900859cfa6e0d337b48dedc818aebf5b1bc226680f7"
PRODUKT = "15427282633089"
VARIANTEN = {"55792263233921": 1320, "55792263266689": 4830}
# Synthetische Druckkarte. Die realen Druckdateien und der Kartendienst bleiben ungeprüft.
KARTE = {"schema": 1, "printfulProductId": 19, "shop": {"varianten": VARIANTEN},
         "platzierungen": [{"id": "default", "titelDe": "Test",
             "printfile": {"breitePx": 2700, "hoehePx": 1050, "dpi": 300},
             "vorlage": {"vorlageBreite": 2700, "vorlageHoehe": 1050,
                         "flaecheBreite": 2700, "flaecheHoehe": 1050,
                         "flaecheLinks": 0, "flaecheOben": 0}}]}
HINWEIS = {"de": "Tassengrösse nicht bestätigt", "fr": "Contenance non confirmée"}


def pruefe(ok, grund):
    if not ok:
        raise AssertionError(grund)


def ausschnitt(pfad, sprache, variante):
    from lxml import html
    dokument = html.fromstring(pfad.read_bytes(), parser=html.HTMLParser(encoding="utf-8", no_network=True))
    block, = dokument.xpath('//main//*[@data-testid="product-information-details"]')
    script, = block.xpath('.//script[contains(@src,"lspod-designer-v6")]')
    sri = "sha256-" + base64.b64encode(bytes.fromhex(SHA)).decode()
    if dokument.get("lang") != sprache or script.get("integrity") != sri:
        raise ValueError("Quelle passt nicht")
    editor, = block.xpath('.//div[@class="lspod-designer-v6"]')
    radio = block.xpath(f'.//variant-picker[@data-product-id="{PRODUKT}"]//input[@type="radio"]')
    feld, = block.xpath(f'.//product-form-component[@data-product-id="{PRODUKT}"]'
                        '//form[contains(@action,"/cart/add")]//input[@name="id"]')
    pruefe(sorted(x.get("data-variant-id", "") for x in radio) == sorted(VARIANTEN)
           and [x.get("data-variant-id") for x in radio if "checked" in x.attrib] == [variante]
           and feld.get("value") == variante and editor.get("data-variant") in VARIANTEN, "Ausgangsvariante")
    pruefe(editor.get("data-karte-pflicht") == "1"
           and f"/lspod-{PRODUKT}.karte.json" in editor.get("data-karte-url", ""), "Kartenbezug")
    # Originale Elternstruktur erhalten. Keine anderen Elemente, Skripte oder Handler übernehmen.
    behalten = set()
    for knoten in [editor, feld, *radio]:
        behalten.add(knoten)
        behalten.update(knoten.iterancestors())
    for x in list(block.iter()):
        if x not in behalten:
            x.getparent().remove(x)
            continue
        x.text = x.tail = None
        for attr in list(x.attrib):
            if attr not in ("class", "type", "name", "value", "checked", "disabled", "action",
                            "data-product-id", "data-testid", "data-variant-id", "data-variant",
                            "data-karte-url", "data-karte-pflicht"):
                del x.attrib[attr]
    editor.set("data-karte", json.dumps(KARTE))
    return html.tostring(block, encoding="unicode", with_tail=False)


def testen(seite, block, code, sprache, variante):
    seite.set_default_timeout(6000)
    seite.set_content(f"""<html lang="{sprache}"><head><meta http-equiv="Content-Security-Policy"
        content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline';
        img-src blob: data:; form-action 'none'; base-uri 'none'"></head><body><main>{block}</main></body></html>""")
    seite.evaluate("""() => {
      window.cart = []; window.uploads = 0;
      window.fetch = async (url, opt) => {
        if (String(url).includes('cloudinary.com')) {
          uploads++;
          return {ok:true, json:async()=>({secure_url:'https://example.invalid/test'})};
        }
        if (String(url).includes('/cart/add')) {
          cart.push(JSON.parse(opt.body));
          return {ok:false, json:async()=>({description:'Testende'})};
        }
        throw Error('Offline');
      };
    }""")
    seite.add_script_tag(content=code)
    seite.wait_for_function("window.LSPOD6?.editors?.length === 1")
    seite.evaluate("LSPOD6.editors[0].neuerText('TEST')")
    cta = seite.locator(".lsp6-cta")
    # Nachladen ausgefallen. Nur der sichtbare Schalter wechselt.
    seite.locator("variant-picker input:not(:checked)").evaluate("x => x.checked = true")
    cta.click()
    seite.wait_for_function("""hint => document.querySelector('.lsp6-review-accept') ||
        document.querySelector('.lsp6-status').innerText.includes(hint)""", arg=HINWEIS[sprache])
    pruefe(seite.locator(".lsp6-status").is_visible() and
           seite.evaluate("!document.querySelector('.lsp6-review-accept') && !cart.length && !uploads"),
           "Abweichende Auswahl nicht sicher gestoppt")
    # Wieder übereinstimmend. Genau eine simulierte Anfrage samt richtiger Druckvariante.
    seite.locator(f'input[data-variant-id="{variante}"]').evaluate("x => x.checked = true")
    cta.click()
    seite.locator(".lsp6-review-accept").check()
    seite.locator(".lsp6-review-confirm").click()
    seite.wait_for_function("cart.length > 0")
    cart = seite.evaluate("cart")
    pruefe(len(cart) == 1 and str(cart[0]["id"]) == variante and cart[0]["quantity"] == 1, "Warenkorb")
    druck = json.loads(cart[0]["properties"]["_pod_karte"])
    pruefe((druck["m"], druck["sv"], druck["pv"]) == (19, variante, VARIANTEN[variante]), "Druckvariante")


def main():
    from playwright.sync_api import sync_playwright
    ordner = Path(sys.argv[1])
    code = (ordner / "cdn-qa.js").read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError("Editorversion")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        ctx = browser.new_context(offline=True, service_workers="block", viewport={"width":390,"height":844})
        ctx.route("**/*", lambda route: route.abort())
        for sprache in HINWEIS:
            for variante in VARIANTEN:
                print(sprache, variante, end=" ", flush=True)
                block = ausschnitt(ordner / f"public-std-{sprache}-{variante}.html", sprache, variante)
                seite = ctx.new_page()
                testen(seite, block, code.decode(), sprache, variante)
                seite.close()
                print("OK Ausfall und Normalfall")
        browser.close()


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print("FEHLER", exc)
        sys.exit(1)
    except Exception as exc:
        print("UNBEKANNT", type(exc).__name__)
        sys.exit(2)
