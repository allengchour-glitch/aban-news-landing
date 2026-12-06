#!/usr/bin/env python3
"""Tresor — Zugangsdaten überleben den Snapshot-Rewind.

DAS PROBLEM: Der Container stellt regelmässig einen alten Disk-Snapshot her (fester Stand
24.08.2026 15:36). Dabei wird auch /tmp zurückgedreht. Eine Datei, die VOR dem Snapshot
angelegt wurde, überlebt (deshalb ist /tmp/secrets_env.sh vom 02.08. noch da); alles, was
DANACH entsteht, ist weg. Die Judge.me-Token vom 28.08. waren schon nach Stunden verschwunden,
und der tägliche Bewertungs-Import endete als No-op. Ins Repo dürfen sie nicht — es ist
ÖFFENTLICH.

DIE LÖSUNG: ein Shop-Metafeld. Es liegt bei Shopify, nicht auf dieser Platte, überlebt also
jeden Rewind und jeden Container-Wechsel. Die Definition ist ausdrücklich mit
`access: {storefront: NONE}` angelegt — von der API bestätigt, nicht bloss angenommen. Damit
ist es nur über die Admin-API lesbar, für die man ohnehin ein Token braucht.

⚠️ Das ist KEIN Passwortmanager. Es schützt gegen Datenverlust, nicht gegen einen Angreifer,
der bereits Admin-Zugriff auf den Shop hat — der käme an dieselben Daten auch sonst.

  tresor.py setzen <name> <schluessel>=<wert> [...]   speichern
  tresor.py holen  <name>                             als KEY=WERT ausgeben
  tresor.py loeschen <name>                           Eintrag entfernen
  tresor.py env    <name> <zieldatei>                 als `export KEY=WERT` schreiben (chmod 600)
  tresor.py liste                                     gespeicherte Namen zeigen (OHNE Werte)
  tresor.py selbsttest                                Gegenprobe der Env-Datei (Quoting, bash UND sh; ohne Netz, ohne Tresor)
"""
import json, os, shlex, subprocess, sys

SHOP = "au3j0y-hq.myshopify.com"
SHOP_GID = "gid://shopify/Shop/94368563585"
NS = "ls_tresor"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def token():
    p = "/tmp/cj_shop_token.txt"
    if not (os.path.exists(p) and open(p).read().strip()):
        subprocess.run(["bash", os.path.join(REPO, "automation", "shop_token_refresh.sh")],
                       capture_output=True)
    t = open(p).read().strip()
    if not t:
        print("kein Shopify-Token — Tresor nicht erreichbar", file=sys.stderr)
        sys.exit(1)
    return t


def env_zeile(k, w):
    """Eine Zeile `export K=<quotiert>` für die Env-Datei. 06.12.2026 (Gegenlesung SEC-6): shlex.quote statt roher Wert — ein Wert mit Komma/Leerzeichen behielt beim `source` nur den ersten Teil,
    bei «;» oder «$(…)» wurde der Rest als Befehl ausgeführt (als root). shlex.quote benutzt nie $'…' (das dash falsch liest), die Datei ist für bash und sh gleich lesbar."""
    return f"export {k}={shlex.quote(str(w))}\n"


def _env_pruefen(schreiber):
    """Schreibt Testwerte mit `schreiber(k, w)`, liest die Datei mit bash UND sh und meldet jede Abweichung (Wert falsch, Befehl ausgeführt). → Liste der Befunde (leer = sauber)."""
    import tempfile
    faelle = {"EINFACH": "abc123", "KOMMA": "gsk_a, gsk_b", "SEMI": "gsk_a;echo PWNED", "DOLLAR": "$(echo PWNED)", "BACKTICK": "`echo PWNED`", "ZEILE": "gsk_a\ngsk_b",
              "TAB": "a\tb", "UMLAUT": "Grüezi", "ANFUEHRUNG": "it's \"x\"", "PROZENT": "100%s", "LEER": ""}
    befunde = []
    with tempfile.TemporaryDirectory() as d:
        pfad = os.path.join(d, "t.env")
        with open(pfad, "w") as f:
            for k, w in faelle.items():
                f.write(schreiber(k, w))
        for shell in ("bash", "sh"):
            for k, w in faelle.items():
                r = subprocess.run([shell, "-c", f". '{pfad}' 2>/dev/null; printf %s \"${k}\""], capture_output=True, text=True)
                if r.stdout != w:
                    befunde.append(f"{shell}: {k} gelesen {r.stdout!r} ≠ {w!r}")
            r = subprocess.run([shell, "-c", f". '{pfad}' 2>/dev/null; echo fertig"], capture_output=True, text=True)
            if r.stdout != "fertig\n":
                befunde.append(f"{shell}: Ausgabe nach dem Lesen {r.stdout!r} (ein Wert wurde als Befehl ausgeführt?)")
    return befunde


def selbsttest():
    n = 0; f = []
    gut = _env_pruefen(env_zeile)
    n += 1
    if gut:
        f.append("env_zeile (shlex.quote) fehlerhaft: " + "; ".join(gut[:3]))
    # Gegenprobe: der ALTE Schreiber (roher Wert) MUSS durchfallen — sonst sagt dieser Test nichts
    alt = _env_pruefen(lambda k, w: f"export {k}={w}\n")
    n += 1
    if len(alt) < 4:
        f.append(f"Gegenprobe: der alte rohe Schreiber fällt nicht durch ({len(alt)} Befunde) — die Prüfung ist zu schwach")
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f)); return 1
    print(f"SELBSTTEST OK (tresor env, {n} Prüfungen; alter Schreiber fiel mit {len(alt)} Befunden durch)")
    return 0


class TresorFehler(RuntimeError):
    """Der Tresor konnte NICHT gelesen werden. Das ist etwas anderes als «leer» — wer beides
    gleich behandelt, haelt ein totes Token fuer einen leeren Tresor und ueberschreibt beim
    naechsten `setzen` echte Geheimnisse mit einem einzigen Schluessel."""


def gql(q, v=None):
    b = {"query": q}
    if v:
        b["variables"] = v
    r = subprocess.run(["curl", "-s", "--max-time", "40",
                        f"https://{SHOP}/admin/api/2026-01/graphql.json",
                        "-H", "X-Shopify-Access-Token: " + token(),
                        "-H", "Content-Type: application/json",
                        "-d", json.dumps(b)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        raise TresorFehler(f"keine lesbare Antwort von Shopify: {r.stdout[:120]!r}")
    # ⚠️ Ein totes Token liefert {"errors":"[API] Invalid API key..."} — ohne diese Pruefung
    # sieht ein NICHT ERREICHBARER Tresor aus wie ein LEERER (Lehre 07.09.2026).
    if "errors" in d:
        raise TresorFehler(str(d["errors"])[:200])
    if d.get("data") is None:
        raise TresorFehler("Shopify antwortet ohne data — Tresor nicht lesbar")
    return d


def lesen(name):
    d = gql('query($ns:String!,$k:String!){shop{metafield(namespace:$ns,key:$k){value}}}',
            {"ns": NS, "k": name})
    mf = ((d.get("data") or {}).get("shop") or {}).get("metafield")
    if not mf:
        return None
    try:
        return json.loads(mf["value"])
    except Exception:
        return None


def schreiben(name, daten):
    d = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}',
            {"m": [{"ownerId": SHOP_GID, "namespace": NS, "key": name,
                    "type": "json", "value": json.dumps(daten)}]})
    ue = ((d.get("data") or {}).get("metafieldsSet") or {}).get("userErrors") or []
    if ue or "errors" in d:
        print("FEHLER:", str(ue or d["errors"])[:200], file=sys.stderr)
        return False
    return True


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    befehl = sys.argv[1]

    if befehl == "setzen":
        name = sys.argv[2]
        # ⚠️ NICHT «lesen(name) or {}»: schlaegt das Lesen fehl, wuerde das Fach mit einem
        # einzigen Schluessel ueberschrieben und alle uebrigen Geheimnisse waeren weg.
        daten = lesen(name)
        if daten is None:
            daten = {}
        for paar in sys.argv[3:]:
            if "=" not in paar:
                print("erwartet SCHLUESSEL=WERT, bekam:", paar, file=sys.stderr); return 1
            k, _, w = paar.partition("=")
            daten[k] = w
        if not schreiben(name, daten):
            return 1
        # Gegenprobe: zurücklesen, aber NUR die Schlüsselnamen zeigen.
        zurueck = lesen(name) or {}
        print(f"gespeichert unter «{name}»: {len(zurueck)} Schlüssel ({', '.join(sorted(zurueck))})")
        return 0

    if befehl == "loeschen":
        # ⚠️ Die Mutation heisst metafieldsDelete und nimmt MetafieldIdentifierInput —
        # metafieldDelete und MetafieldsDeleteInput gibt es nicht (teuer gesucht 28.08.).
        name = sys.argv[2]
        d = gql('mutation($m:[MetafieldIdentifierInput!]!)'
                '{metafieldsDelete(metafields:$m){userErrors{field message}}}',
                {"m": [{"ownerId": SHOP_GID, "namespace": NS, "key": name}]})
        ue = ((d.get("data") or {}).get("metafieldsDelete") or {}).get("userErrors") or []
        if ue or "errors" in d:
            print("FEHLER:", str(ue or d["errors"])[:200], file=sys.stderr)
            sys.exit(1)
        print(f"«{name}» aus dem Tresor entfernt.")
        return

    if befehl == "holen":
        daten = lesen(sys.argv[2])
        if daten is None:
            print("nichts gespeichert", file=sys.stderr); return 1
        for k, w in daten.items():
            print(f"{k}={w}")
        return 0

    if befehl == "env":
        name, ziel = sys.argv[2], sys.argv[3]
        daten = lesen(name)
        if daten is None:
            print("nichts gespeichert", file=sys.stderr); return 1
        # ⚠️ Erst mit engen Rechten anlegen, DANN schreiben — sonst steht der Inhalt
        # für einen Moment mit umask-Standardrechten da.
        fd = os.open(ziel, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            for k, w in daten.items():
                # 06.12.2026 (Gegenlesung SEC-6): shlex.quote — roh geschrieben behielt ein Wert mit Komma/Leerzeichen nur den ersten Teil, bei «;» oder «$(…)» wurde der Rest beim `source` als Befehl ausgeführt
                f.write(env_zeile(k, w))
        print(f"{ziel} geschrieben ({len(daten)} Schlüssel, Rechte 600)")
        return 0

    if befehl == "selbsttest":
        return selbsttest()

    if befehl == "liste":
        d = gql('query($ns:String!){shop{metafields(first:25,namespace:$ns){nodes{key updatedAt}}}}',
                {"ns": NS})
        n = (((d.get("data") or {}).get("shop") or {}).get("metafields") or {}).get("nodes") or []
        if not n:
            print("Tresor ist LEER (lesbar, aber ohne Faecher) — das ist etwas anderes "
                  "als «nicht erreichbar».")
            return 0
        print(f"{len(n)} Einträge im Tresor:")
        for x in n:
            print(f"   {x['key']:20s} zuletzt {x['updatedAt'][:16]}")
        return 0

    print("unbekannter Befehl:", befehl, file=sys.stderr)
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except TresorFehler as e:
        # Laut scheitern statt still «nichts gefunden» melden.
        print(f"TRESOR NICHT LESBAR: {e}", file=sys.stderr)
        sys.exit(2)
