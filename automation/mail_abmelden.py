#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mail_abmelden.py — Werbe-/News-Mails an der QUELLE abbestellen (Betreiber 01.12.2026: «bekomme zu viele news, habe die schon gelöscht, kannst du die abstellen»).

Warum: Der Gmail-Connector hat weder Filter noch «Abbestellen». Spam-Markieren lehrt Gmail nur langsam und trifft bei Absendern mit gemischter Post
(Pinterest, Metricool, TikTok-Entwickler, Adspirer-Codes) auch Wichtiges. Wirksam ist der Abmeldelink aus der Mail selbst.

Ablauf (ein Absender nach dem anderen, kein Massenlauf):
  1. Mail mit get_message (messageFormat PLAIN_TEXT) LESEN — BEVOR sie als Spam markiert wird: eine Spam-Mail liefert «The caller does not have permission».
  2. Den Link GENAU so übergeben, wie er in der Mail steht (auch http://: SendGrid-Markendomains haben kein passendes https-Zertifikat — Prüfung bleibt an):
       python3 automation/mail_abmelden.py '<url>' ['<url>' …]
  3. Danach Spam-Markierung/Archiv; am Folgetag im Postfach prüfen, dass der Absender schweigt (Gmail-Suche `from:<absender> newer_than:1d`).
Kann: Customer.io (Seite mit POST-Formular «Unsubscribe»: Higgsfield, vidIQ …), SendGrid-ASM (der GET meldet schon ab: «Opt Out Successful»), jedes andere
POST-Formular, dessen Knopf «unsubscribe/abmelden/abbestellen» heisst. Kann NICHT: Pinterest (React-Seite, «Bestätigen» per Browser: tools/browser.mjs, GraphQL
v3DeleteEmailSubscriptionMutation — Rezept im Journal 01.12. 📬), LinkedIn (Anmeldung nötig).
Es folgt nie einem Link, dessen Pfad nicht nach Abmeldung aussieht, nie IP-Adressen/localhost, und sendet nur Formulare an denselben Host.

  python3 automation/mail_abmelden.py --selbsttest
"""
import html
import ipaddress
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36"
HINWEIS = re.compile(r"unsubscrib|opt-?out|abmeld|abbestell|asm/", re.I)
KNOPF = re.compile(r"unsubscrib|abmeld|abbestell|opt.?out", re.I)
ERFOLG = re.compile(r"successfully unsubscribed|opt out successful|erfolgreich abgemeldet|abbestellt|you(?:'|’)?ve been unsubscribed", re.I)


def url_ok(url):
    try:
        t = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    host = (t.hostname or "").lower()
    if t.scheme not in ("http", "https") or "." not in host or host == "localhost":
        return False
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    return bool(HINWEIS.search(t.path + "?" + t.query))


def sichtbar(body):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def erfolg(text):
    return bool(ERFOLG.search(text))


def finde_formular(body, final):
    """→ (ziel_url, [(name, wert, typ)]) des ersten POST-Formulars oder None."""
    for attrs, inner in re.findall(r"<form\b([^>]*)>(.*?)</form>", body, re.S | re.I):
        if not re.search(r"method=[\"']?post", attrs, re.I):
            continue
        act = re.search(r"action=[\"']([^\"']*)[\"']", attrs, re.I)
        ziel = urllib.parse.urljoin(final, html.unescape(act.group(1))) if act else final
        felder = []
        for tag in re.findall(r"<input\b[^>]*>", inner, re.I):
            n = re.search(r"name=[\"']([^\"']+)[\"']", tag, re.I)
            v = re.search(r"value=[\"']([^\"']*)[\"']", tag, re.I)
            t = re.search(r"type=[\"']?(\w+)", tag, re.I)
            typ = t.group(1).lower() if t else "text"
            if not n or (typ in ("checkbox", "radio") and "checked" not in tag.lower()):
                continue
            felder.append((n.group(1), html.unescape(v.group(1)) if v else "", typ))
        return ziel, felder
    return None


def darf_senden(felder):
    """Nur wenn der Knopf nach Abmeldung heisst (nie ein «Konto löschen»)."""
    knoepfe = [v for _, v, t in felder if t == "submit"]
    return bool(knoepfe) and bool(KNOPF.search(knoepfe[0]))


def _ctx():
    ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
    return ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()


def _lies(url, daten=None):
    req = urllib.request.Request(url, data=daten, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=40, context=_ctx()) as r:
        return r.geturl(), r.read().decode("utf-8", "replace")


def abmelden(url):
    """→ (ok: bool, Meldung)"""
    if not url_ok(url):
        return False, "Link abgelehnt (kein http/https-Abmeldelink oder IP/localhost)"
    try:
        final, body = _lies(url)
    except Exception as e:  # noqa: BLE001
        return False, f"GET fehlgeschlagen: {type(e).__name__} {str(e)[:90]}"
    text = sichtbar(body)
    host = urllib.parse.urlsplit(final).hostname
    if erfolg(text):
        return True, f"{host}: schon beim ersten Aufruf abgemeldet — «{text[-110:]}»"
    f = finde_formular(body, final)
    if not f:
        return False, f"{host}: kein POST-Formular (JS-Seite? dann im Browser bestätigen) — «{text[-110:]}»"
    ziel, felder = f
    if urllib.parse.urlsplit(ziel).hostname != host:
        return False, f"{host}: Formular zeigt auf anderen Host ({urllib.parse.urlsplit(ziel).hostname}) — nicht gesendet"
    if not darf_senden(felder):
        return False, f"{host}: Knopf heisst nicht nach Abmeldung — nicht gesendet"
    try:
        _, nach = _lies(ziel, urllib.parse.urlencode([(n, v) for n, v, _t in felder]).encode())
    except Exception as e:  # noqa: BLE001
        return False, f"{host}: POST fehlgeschlagen: {type(e).__name__} {str(e)[:90]}"
    t2 = sichtbar(nach)
    return erfolg(t2), f"{host}: {'abgemeldet' if erfolg(t2) else 'Antwort ohne Erfolgsmeldung'} — «{t2[-110:]}»"


def selbsttest():
    f = []

    def ok(b, was):
        if not b:
            f.append(was)
    cio = ('<html><form><input name="q"></form><form action="/unsubscribe/abc==/en" method="post"><input type="hidden" name="sig" value="s1">'
           '<input type="hidden" name="unsubscribe" value="true"><input type="submit" name=\'submit\' value="Unsubscribe" class="x" /></form></html>')
    z, fe = finde_formular(cio, "https://track.customer.io/unsubscribe/abc==?sig=s1")
    ok(z == "https://track.customer.io/unsubscribe/abc==/en", f"Formularziel: {z}")
    ok(fe == [("sig", "s1", "hidden"), ("unsubscribe", "true", "hidden"), ("submit", "Unsubscribe", "submit")], f"Felder: {fe}")
    ok(darf_senden(fe), "Knopf «Unsubscribe» darf gesendet werden")
    ok(not darf_senden([("a", "1", "hidden"), ("submit", "Konto löschen", "submit")]), "«Konto löschen» nie senden")
    ok(not darf_senden([("a", "1", "hidden")]), "ohne Knopf nie senden")
    ok(finde_formular("<form method='get'><input name=a></form>", "https://x.ch/") is None, "GET-Formular ignorieren")
    ok(erfolg("You have successfully unsubscribed Subscribe to Promotions"), "Customer.io-Erfolg")
    ok(erfolg("Opt Out Successful! You'll no longer receive"), "SendGrid-Erfolg")
    ok(not erfolg("Do you want to unsubscribe from our messages?"), "Frage ist kein Erfolg")
    ok(url_ok("https://e.customeriomail.com/unsubscribe/dgTov==?sig=607d"), "Customer.io-Link ok")
    ok(url_ok("http://url8637.adspirer.com/asm/unsubscribe/?user_id=1&data=x"), "SendGrid-http-Link ok")
    ok(not url_ok("http://127.0.0.1/unsubscribe"), "IP abgelehnt")
    ok(not url_ok("https://localhost/unsubscribe"), "localhost abgelehnt")
    ok(not url_ok("ftp://x.com/unsubscribe"), "ftp abgelehnt")
    ok(not url_ok("https://shop.example.com/checkout?x=1"), "Link ohne Abmelde-Hinweis abgelehnt")
    ok(abmelden("https://shop.example.com/checkout")[0] is False, "abmelden() lehnt fremden Link ohne Netz ab")
    if f:
        print("SELBSTTEST FEHLER:\n - " + "\n - ".join(f))
        return 1
    print("SELBSTTEST OK: mail_abmelden.py (16 Fälle)")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv or len(sys.argv) < 2:
        sys.exit(selbsttest())
    rc = 0
    for u in sys.argv[1:]:
        ok_, msg = abmelden(u)
        print(("✅ " if ok_ else "⚠️ ") + msg)
        rc |= 0 if ok_ else 1
    sys.exit(rc)
