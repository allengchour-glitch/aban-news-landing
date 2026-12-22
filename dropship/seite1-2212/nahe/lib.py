"""Gemeinsame Helfer fuer die Spur «nahe» (seite1-2212, 22.12.2026)."""
import os, sys, json, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "automation"))
from seo_autopilot import gql  # noqa: E402


def q(query, v=None):
    r = gql(query, v or {})
    if r.get("errors"):
        raise RuntimeError(r["errors"])
    return r.get("data") or r


def m(query, v):
    d = q(query, v)
    for k, x in d.items():
        e = (x or {}).get("userErrors") or (x or {}).get("mediaUserErrors")
        if e:
            raise RuntimeError(f"{k}: {e}")
    return d


PRODUKT = """query($h:String!){productByIdentifier(identifier:{handle:$h}){id handle title descriptionHtml seo{title description}
 options{id name optionValues{id name}} variants(first:40){nodes{id title sku price}}
 media(first:20){nodes{... on MediaImage{id alt}}}}}"""
KOLL = """query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id handle title descriptionHtml sortOrder seo{title description}
 translations(locale:"fr"){key value outdated}}}"""


def produkt(h):
    return q(PRODUKT, {"h": h})["productByIdentifier"]


def koll(h):
    return q(KOLL, {"h": h})["collectionByIdentifier"]


def reihenfolge(cid):
    ids, cur = [], None
    while True:
        c = q("query($i:ID!,$c:String){collection(id:$i){products(first:250,after:$c,sortKey:MANUAL){pageInfo{hasNextPage endCursor} nodes{id}}}}",
              {"i": cid, "c": cur})["collection"]["products"]
        ids += [n["id"] for n in c["nodes"]]
        if not c["pageInfo"]["hasNextPage"]:
            return ids
        cur = c["pageInfo"]["endCursor"]


def artikel():
    out, cur = {}, None
    while True:
        a = q("query($c:String){articles(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle body blog{handle}}}}", {"c": cur})["articles"]
        out.update({x["handle"]: x for x in a["nodes"]})
        if not a["pageInfo"]["hasNextPage"]:
            return out
        cur = a["pageInfo"]["endCursor"]


def seo_setzen(pid, html, titel, meta):
    m("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}",
      {"p": {"id": pid, "descriptionHtml": html, "seo": {"title": titel, "description": meta}}})


def alt_setzen(paare):
    if paare:
        m("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}",
          {"f": [{"id": i, "alt": a or ""} for i, a in paare]})


def option_setzen(pid, oid, werte):
    """werte = [(wert_id, name)] in Zielreihenfolge: zuerst umbenennen, dann ordnen."""
    live = {v["id"]: v["name"] for o in q("query($i:ID!){product(id:$i){options{id optionValues{id name}}}}", {"i": pid})["product"]["options"]
            if o["id"] == oid for v in o["optionValues"]}
    neu = [{"id": i, "name": n} for i, n in werte if live[i] != n]
    if neu:
        m("mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{field message}}}",
          {"p": pid, "o": {"id": oid}, "v": neu})
    m("mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{field message}}}",
      {"p": pid, "o": [{"id": oid, "values": [{"id": i} for i, _ in werte]}]})


def option_name(pid, oid, name):
    m("mutation($p:ID!,$o:OptionUpdateInput!){productOptionUpdate(productId:$p,option:$o){userErrors{field message}}}", {"p": pid, "o": {"id": oid, "name": name}})


def ziel_aroma(orig, vorne):
    """Zielreihenfolge: vorne, danach alle übrigen in der gesicherten Reihenfolge."""
    return vorne + [i for i in orig if i not in vorne]


def koll_setzen(cid, html, titel, meta):
    m("mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message}}}",
      {"i": {"id": cid, "descriptionHtml": html, "seo": {"title": titel, "description": meta}}})


def fr_setzen(rid, werte):
    """werte = {key: text}; Digest frisch vom deutschen Original."""
    d = q("query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}", {"i": rid})["translatableResource"]
    dig = {c["key"]: c["digest"] for c in d["translatableContent"]}
    t = [{"locale": "fr", "key": k, "value": v, "translatableContentDigest": dig[k]} for k, v in werte.items()]
    m("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}", {"i": rid, "t": t})


def fr_weg(rid, keys):
    if keys:
        m("mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:[\"fr\"]){userErrors{field message}}}",
          {"i": rid, "k": keys})


def umordnen(cid, ziel):
    """Ganze Zielreihenfolge in Paketen zu 250 (Grenze der API); wartet auf jeden Auftrag, bevor der nächste kommt."""
    moves = [{"id": p, "newPosition": str(i)} for i, p in enumerate(ziel)]
    for k in range(0, len(moves), 250):
        d = m("mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){userErrors{field message} job{id}}}", {"i": cid, "m": moves[k:k + 250]})
        job = ((d.get("collectionReorderProducts") or {}).get("job") or {}).get("id")
        for _ in range(60):
            if not job or q("query($i:ID!){job(id:$i){done}}", {"i": job})["job"]["done"]:
                break
            time.sleep(1)


def artikel_setzen(aid, body):
    m("mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}", {"i": aid, "a": {"body": body}})
