import sys, json, os
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "automation"))
from seo_autopilot import gql

ART = "gid://shopify/Article/1002487841153"
PID = "gid://shopify/Product/16592643817863"
TM = "gid://shopify/Metafield/213630965088647"
PFAD, ZIEL = "/products/tunmate-rizinusol-382081", "/collections/rizinusoel"


def q(query, v=None):
    r = gql(query, v) if v else gql(query)
    if r.get("errors"):
        raise SystemExit(r["errors"])
    return r.get("data", r)


def ok(res):
    if res.get("userErrors"):
        raise SystemExit(res["userErrors"])
    return res


def stand():
    d = q('''query($a:ID!,$p:ID!){article(id:$a){body seoT:metafield(namespace:"global",key:"title_tag"){value}}
      product(id:$p){descriptionHtml title status handle seo{title description}}
      a:translatableResource(resourceId:$a){translatableContent{key digest} translations(locale:"fr"){key value outdated}}
      p:translatableResource(resourceId:$p){translatableContent{key digest} translations(locale:"fr"){key value outdated}}
      urlRedirects(first:5,query:"path:%s"){nodes{id path target}}}''' % PFAD, {"a": ART, "p": PID})
    fr = lambda n: {t["key"]: t for t in d[n]["translations"]}
    dig = lambda n: {t["key"]: t["digest"] for t in d[n]["translatableContent"]}
    return {"art_de": d["article"]["body"], "art_titel": d["article"]["seoT"]["value"], "art_fr": fr("a"), "art_dig": dig("a"),
            "prod_de": d["product"]["descriptionHtml"], "prod": d["product"], "prod_fr": fr("p"), "prod_dig": dig("p"),
            "redirects": d["urlRedirects"]["nodes"]}


def art_body(de):
    ok(q("mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}",
         {"i": ART, "a": {"body": de}})["articleUpdate"])


def art_titel(t):
    ok(q("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}",
         {"m": [{"ownerId": ART, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": t}]})["metafieldsSet"])


def prod_body(de):
    ok(q("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}",
         {"p": {"id": PID, "descriptionHtml": de}})["productUpdate"])


def fr_setzen(res, werte):
    d = q("query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}", {"i": res})
    dig = {t["key"]: t["digest"] for t in d["translatableResource"]["translatableContent"]}
    ok(q("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}",
         {"i": res, "t": [{"key": k, "locale": "fr", "value": v, "translatableContentDigest": dig[k]} for k, v in werte.items()]})["translationsRegister"])
