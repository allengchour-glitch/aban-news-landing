#!/usr/bin/env python3
"""reel_hook.py — Hook-Pruefung des Reel-Motors fuer Python (21.12.2026).

WARUM: Der Neu-Render-Pfad (automation/reel/reel_neu_rendern.py, MODUS=hook/preis/fenster) nahm den Hook unbesehen aus der
alten Caption (reels_seed.csv). Gemessen vom Pruefer am 21.12.: pid 1590231024234147840 «Haltungskorrektur Yoga-Rueckenstab»
waere mit «10 Minuten, jeden Tag» neu gerendert worden — eine unbelegte Zahl, die der Motor seit 20.12. verbietet
(cj_video_reel_engine.mjs hookPruefen/HOOK_PASST/hookFuer). Jetzt laufen BEIDE Pfade durch DIESELBE Pruefung:
  · hook_pruefen()  = Port von hookPruefen()  (Laenge <= 40, keine Zahl ohne Beleg im Titel ausser dem Anlass-Preis,
                      keine Trend-/Verknappungs-/Wirkversprechen, keine Heilwoerter, Warengruppe passt zum Titel)
  · hook_fuer()     = Port von hookFuer() mit hookVarianten()/szenenHooks()/anlassHook() und denselben Vorlagen
                      (HOOKS, SZENEN) — produkt_hook()/thema()/num() kommen aus bild_reel_auswahl.py (dort schon im Gleichlauf
                      mit dem Motor geprueft), NICHT ein drittes Mal kopiert.
  · hook_neurender() = alter Hook besteht → bleibt; sonst Ersatz aus den Motor-Familien; besteht auch der nicht → leer.
QUELLE DER WAHRHEIT bleibt der Motor. `python3 automation/reel/reel_hook.py --selbsttest` vergleicht diesen Port gegen die
ECHTEN Motor-Funktionen (Quelltext-Ausschnitt «Text»-Block, in node ausgefuehrt) ueber alle Hooks/Titel der Queue plus die
Vorlagen — Abweichung = rot. Aendert jemand HOOKS/SZENEN/HOOK_PASST/VERSPRECHEN im Motor, faellt der Gleichlauf um.
"""
import json, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from bild_reel_auswahl import jsre as _jsre_b, thema, produkt_hook, num, HEIL, HOOK_HEIL, RAUM_FREMD, HOOK_MAX  # noqa: E402

NODE = "/opt/node22/bin/node"
MOTOR = os.path.join(REPO, "automation", "cj_video_reel_engine.mjs")
LERNEN = os.path.join(REPO, "social", "_lernen.json")
HOOK_HART = 40


def jsre(muster, flags=0):
    """JS-Regex ohne u-Flag: \\b UND \\w sind ASCII (Python: Unicode)."""
    return _jsre_b(muster.replace(r"\w", "[A-Za-z0-9_]"), flags)


def jslen(s):
    """String.length in JS = UTF-16-Einheiten (Emoji zaehlen doppelt)."""
    return len(s.encode("utf-16-le")) // 2


# ---------------------------------------------------------------- Vorlagen (Port aus cj_video_reel_engine.mjs, Stand 20.12.2026)
HOOKS = {
    "haustier": ["Was sagt dein Hund dazu?", "Was sagt die Katze dazu?", "Endlich Ruhe beim Gassi?"],
    "fitness": ["Training ohne Studio?", "Bewegung im Alltag?", "Heute schon bewegt?"],
    "kueche": ["Küche, aber einfacher", "Fehlt das in der Küche?", "Kochst du gern?"],
    "kinder": ["Für kleine Entdecker", "Was spielen wir heute?", "Ruhe im Kinderzimmer?"],
    "home": ["Dein Zuhause, gemütlicher", "Licht an, Stimmung an", "Feierabend auf dem Sofa?"],
    "gadget": ["Kennst du das schon?", "Schon gesehen?", "Wusstest du das schon?"],
    "beauty": ["Dein Abendritual?", "Kurze Pause für dich?", "Zeit für dich?"],
    "schmuck": ["Dein Look fürs Apéro", "Alltag, aber glänzender", "Das Detail zum Look"],
    "mode": ["Dein neues Lieblingsteil?", "Dein Look fürs Apéro", "Bereit für kalte Tage?"],
    "allgemein": ["Schon gesehen?", "Genau das hat gefehlt", "Wusstest du das schon?"],
}
# [Titel-Muster, Ausschluss oder None, Hooks — der erste <= 24 Zeichen wird bevorzugt]
SZENEN = [
    (jsre(r"kabel(halter|clip|organi[sz]er|management|box|kanal|binder|schlauch|wickler|aufbewahrung)|kabelsalat", re.I), None, ['Kabelsalat auf dem Pult?', 'Wohin mit den Kabeln?']),
    (jsre(r"(handy|smartphone|telefon)[-\s]?(halter|halterung|ständer)", re.I), jsre(r"fahrrad|velo|bike|tisch|bett|selfie|stativ", re.I), ['Wohin mit dem Handy?', 'Wohin mit dem Handy im Auto?']),
    (jsre(r"(hunde|leine|gassi).*(leine|geschirr|halsband)|hundeleine|führleine|hundegeschirr", re.I), jsre(r"katze", re.I), ['Endlich Ruhe beim Gassi?']),
    (jsre(r"hundespielzeug|kauspielzeug|(spielzeug|ball|kauknochen).*(hund|welpe)", re.I), jsre(r"katze", re.I), ['Langeweile beim Hund?', 'Was sagt dein Hund dazu?']),
    (jsre(r"katzenspielzeug|kratzbaum|kratzbrett|(spielzeug|angel).*(katze|kitten)", re.I), jsre(r"hund", re.I), ['Langeweile bei Katzen?', 'Was sagt die Katze dazu?']),
    (jsre(r"abtropf|salatschleuder|seiher|\bsieb\b", re.I), jsre(r"flasche|becher|kanne|tee|kaffee|thermos", re.I), ['Nasses Gemüse überall?', 'Wohin zum Abtropfen?']),
    (jsre(r"gewürz.*(regal|organi|halter|ständer|box)|küchen[-\s]?(organi|regal|aufbewahrung)", re.I), None, ['Chaos in der Küche?', 'Mehr Platz in der Küche?']),
    (jsre(r"(organi[sz]er|aufbewahrung|ablage|sortierbox|schubladeneinsatz).*(bad|kosmetik|make-?up|schmink)|(kosmetik|make-?up|schmink).*(organi|aufbewahrung|box|ständer)", re.I), None, ['Chaos im Badezimmer?']),
    (jsre(r"(schreibtisch|büro|desk).*(organi|ablage|halter|ständer|aufbewahrung)|(organi[sz]er|ablage|stifte?halter).*(schreibtisch|büro|desk)", re.I), None, ['Chaos auf dem Pult?']),
    (jsre(r"(kleider|schuh|schrank|hänge).*(organi|aufbewahrung|regal|box|ständer)|kleiderbügel", re.I), None, ['Chaos im Schrank?']),
    (jsre(r"(auto|kfz|kofferraum|rücksitz).*(organi|aufbewahrung|tasche|box|ablage)", re.I), None, ['Ordnung im Auto?', 'Chaos im Kofferraum?']),
    (jsre(r"\bregal\b|organi[sz]er|aufbewahrungsbox|sortierbox", re.I), jsre(r"auto|kfz|reise|outdoor|camping|spielzeug|bausteine|kugelbahn|puzzle", re.I), ['Wohin mit dem Kleinkram?']),
    (jsre(r"(lampe|leuchte|licht).*(dimmbar|dimmer|stufen|warmweiss|warmweiß)|(dimmbar|dimmer).*(lampe|leuchte|licht)", re.I), jsre(r"taschenlampe|stirnlampe|fahrrad|velo|spiegel|make-?up|luftbefeuchter|diffuser|ventilator", re.I), ['Zu grelles Licht am Abend?', 'Licht an, Stimmung an']),
    (jsre(r"tischlampe|stehlampe|nachttischlampe|lichterkette|stimmungslicht|nachtlicht", re.I), jsre(r"taschenlampe|stirnlampe|spiegel|make-?up|luftbefeuchter|diffuser|ventilator", re.I), ['Licht an, Stimmung an']),
    (jsre(r"(armband|damen|herren|sport|quarz|digital|automatik|taschen)?uhr\b|uhren?(?=\s|$)", re.I), jsre(r"uhren?(box|armband|ständer|kissen|beweger)|wecker|wanduhr|tischuhr|küchenuhr|standuhr|smart|bluetooth|headset|fitness[-\s]?tracker|kinder", re.I), ['Dein Look fürs Apéro']),
    (jsre(r"(hals)?kette|ohrring|ohrstecker|ohrhänger|armreif|armband|\bring\b|anhänger|brosche", re.I), jsre(r"schlüssel|hund|katze|uhr|schmuckkästchen|schmuckbox|smart|fitness|tracker|bluetooth|kabel|ladekabel|handy|kinder", re.I), ['Dein Look fürs Apéro', 'Das Detail zum Look']),
    (jsre(r"kleid|bluse|\brock\b|jumpsuit|blazer", re.I), jsre(r"kinder|baby|puppe|kostüm", re.I), ['Dein Look fürs Apéro', 'Dein neues Lieblingsteil?']),
    (jsre(r"(?<!hand)schuh|stiefel|sneaker|sandale|ballerina", re.I), jsre(r"kinder|baby|schuhregal|schuhschrank|schuhanzieher", re.I), ['Dein neues Lieblingsteil?']),
    (jsre(r"(winter|ski|thermo|touchscreen|leder|strick|fleece|wärme)[-\s]?handschuh|handwärmer", re.I), None, ['Kalte Hände am Morgen?']),
    (jsre(r"mütze|stirnband|ohrenschützer|ohrwärmer", re.I), jsre(r"baby|kinder|hund|katze|haustier", re.I), ['Kalte Ohren draussen?']),
    (jsre(r"\bschal\b|loop[-\s]?schal|halswärmer|schlauchschal", re.I), None, ['Kalter Wind am Hals?']),
    (jsre(r"jacke|mantel|parka|daunen|winterpullover|strickpullover|fleece", re.I), jsre(r"kinder|baby|hund|katze", re.I), ['Bereit für kalte Tage?']),
    (jsre(r"reisetasche|\bkoffer\b|reisekoffer|kulturbeutel|reise[-\s]?(organi|tasche|set)", re.I), jsre(r"design|drohne|spielzeug|kinder", re.I), ['Was kommt mit auf Reisen?', 'Bereit für die Reise?']),
    (jsre(r"rucksack|wanderrucksack|daypack", re.I), jsre(r"kinder|baby", re.I), ['Bereit für den Ausflug?']),
    (jsre(r"garten(schere|werkzeug|gerät|handschuh|schlauch)|astschere|heckenschere|rosenschere|pflanz(kübel|topf)|gießkanne|giesskanne", re.I), None, ['Bereit für den Garten?']),
    (jsre(r"yoga|hantel|widerstandsband|fitnessband|springseil|faszienrolle|trainingsmatte", re.I), None, ['Training ohne Studio?', 'Heute schon bewegt?']),
    (jsre(r"gua[-\s]?sha|gesichtsroller|massageroller|jade[-\s]?roller|gesichtsmassage", re.I), None, ['Dein Abendritual?']),
    (jsre(r"fusselrasierer|fusselentferner|fusselbürste", re.I), None, ['Fusseln auf dem Pulli?']),
    (jsre(r"staubwedel|reinigungsbürste|fugenbürste|putzbürste|staubsauger", re.I), jsre(r"auto|kfz", re.I), ['Staub in jeder Ecke?']),
    (jsre(r"kuscheldecke|wohndecke|sofadecke|kissenbezug|zierkissen", re.I), None, ['Feierabend auf dem Sofa?']),
    (jsre(r"spielzeug|puzzle|bausteine|lernspiel", re.I), jsre(r"hund|katze|haustier|erwachsene|sex", re.I), ['Was spielen wir heute?', 'Für kleine Entdecker']),
    (jsre(r"topfregal|deckel(halter|ständer|regal)|pfannen(regal|halter|ständer|organi)|topf(halter|organi)", re.I), None, ['Chaos im Küchenschrank?']),
    (jsre(r"(koch|grill|brat|fleisch|küchen)[-\s]?thermometer|bratenthermometer", re.I), None, ['Fleisch auf den Punkt?']),
    (jsre(r"(elektro|elektrischer|tisch|kontakt|innen)[-\s]?grill|grillplatte", re.I), jsre(r"kohle|gas|holz|camping", re.I), ['Grillen auch im Winter?']),
    (jsre(r"fischschupp|fisch(entschupper|schuppen)", re.I), None, ['Fisch selbst zubereiten?']),
    (jsre(r"knoblauch|gemüseschäler|sparschäler|reibe\b|gemüsehobel|zerkleinerer|kräuterschere", re.I), None, ['Kochst du gern?']),
    (jsre(r"sofabezug|sofaüberwurf|sofaschoner|couchbezug|sesselbezug", re.I), None, ['Feierabend auf dem Sofa?']),
    (jsre(r"smartwatch|fitness[-\s]?tracker|fitnessuhr|aktivitätstracker", re.I), None, ['Alles am Handgelenk?']),
]
ANLASS_THEMEN = {"schmuck", "beauty", "mode", "gadget", "kinder", "home"}
VERSPRECHEN = jsre(r"\b(jeder|alle(?!\s+(tage?|jahreszeiten))|niemand|immer|nie wieder|nur heute|heute nur|sofort|garantiert|beste[rsnm]?|bestseller|viral|trend\w*|ausverkauft|limitiert|letzte chance|gratis|rabatt|sale|günstigste[rsnm]?|perfekt\w*)\b|%", re.I)


def _r(m):
    return jsre(m, re.I)


# HOOK_PASST: [Hook-Wort, Titel-Muster (alle muessen treffen), Titel darf kein RAUM_FREMD tragen]
HOOK_PASST = [
    (_r(r"gassi"), [_r(r"hund|welpe"), _r(r"leine|geschirr|halsband|gassi")], False),
    (_r(r"\bhund"), [_r(r"hund|welpe")], False),
    (_r(r"katze"), [_r(r"katze|kater|kitten")], False),
    (_r(r"küche|kochst|gemüse|abtropf|frühstück"), [_r(r"küche|kueche|koch|back|abtropf|sieb|seiher|gemüse|obst|salat|gewürz|kaffee|\btee\b|mixer|pfanne|topf|schneidebrett|geschirr|besteck|knoblauch|schäler|reibe|hobel|zerkleinerer|kräuter|grill|thermometer")], False),
    (_r(r"training|studio|bewegung|bewegt"), [_r(r"yoga|hantel|training|fitness|widerstand|faszien|matte|springseil|trainer|gymnastik")], False),
    (_r(r"abendritual|pause für dich|zeit für dich|glow|salon"), [_r(r"gua|roller|massage|gesicht|pflege|serum|creme|beauty|make-?up|bürste|maske|bad|wellness|kerze|duft|aroma")], False),
    (_r(r"look|apéro|lieblingsteil|glänzender|detail"), [_r(r"uhr|kette|ohrring|ohrstecker|ohrhänger|armreif|armband|\bring\b|anhänger|brosche|schmuck|kleid|bluse|rock|jacke|mantel|hose|pullover|shirt|hemd|schuh|stiefel|sneaker|sandale|tasche|gürtel|schal|mütze|cap|hut|sonnenbrille|blazer|jumpsuit|strick|cardigan|hoodie")], False),
    (_r(r"garten"), [_r(r"garten|pflanz|rasen|hecke|baum|rosen|astschere|gieß|giess|beet")], False),
    (_r(r"kabel"), [_r(r"kabel")], False),
    (_r(r"\bauto\b|kofferraum"), [_r(r"auto|kfz|fahrzeug|lüftung|kofferraum|armaturen|rücksitz|windschutz")], False),
    (_r(r"licht|stimmung"), [_r(r"lampe|leuchte|licht|\bled\b|kerze")], False),
    (_r(r"hände"), [_r(r"handschuh|handwärmer|stulpen")], False),
    (_r(r"ohren"), [_r(r"mütze|stirnband|ohrenschützer|ohrwärmer")], False),
    (_r(r"hals\?"), [_r(r"schal|loop|halswärmer|rollkragen")], False),
    (_r(r"kalte tage"), [_r(r"jacke|mantel|parka|daunen|pullover|winter|thermo|fleece|strick|cardigan|hoodie")], False),
    (_r(r"reise|ausflug|unterwegs"), [_r(r"rucksack|tasche|reise|koffer|kulturbeutel|camping|outdoor|wander|daypack")], False),
    (_r(r"kinder|spielen|entdecker"), [_r(r"kind|baby|spielzeug|puzzle|bausteine|lernspiel")], False),
    (_r(r"zuhause"), [], True),
    (_r(r"wohnzimmer|sofa\b|feierabend|gemütlich"), [_r(r"lampe|leuchte|licht|deko|vase|kerze|diffuser|aroma|kissen|decke|teppich|regal|organizer|vorhang|bettwäsche|wohn|sofa|couch")], True),
    (_r(r"staub|putz"), [_r(r"reinig|staub|putz|bürste|wisch|sauger")], False),
    (_r(r"fusseln"), [_r(r"fussel")], False),
    (_r(r"chaos|ordnung|kleinkram|mehr platz"), [_r(r"organi[sz]er|aufbewahrung|regal|box|halter|ablage|sortier|hänge|schublade|ständer|kleiderbügel")], False),
    (_r(r"pult|schreibtisch"), [_r(r"schreibtisch|büro|desk|kabel|monitor|laptop|stift")], False),
    (_r(r"schrank"), [_r(r"schrank|kleider|schuh|hänge|kleiderbügel")], False),
    (_r(r"badezimmer"), [_r(r"bad|dusch|kosmetik|make-?up|schmink|zahnbürst|seife")], False),
    (_r(r"handy"), [_r(r"handy|smartphone|telefon|iphone")], False),
    (_r(r"fleisch"), [_r(r"thermometer|grill|fleisch|braten")], False),
    (_r(r"grillen"), [_r(r"grill")], False),
    (_r(r"fisch"), [_r(r"fisch")], False),
    (_r(r"handgelenk"), [_r(r"uhr|watch|armband|tracker")], False),
]


def _passt(muster, raum_frei, t):
    return (not raum_frei or not RAUM_FREMD.search(t)) and all(m.search(t) for m in muster)


def anlass_hook(th, title, preis):
    try:
        p = float(preis)
    except (TypeError, ValueError):
        return ""
    if th not in ANLASS_THEMEN or not p > 0:
        return ""
    if RAUM_FREMD.search(title) and th == "home":
        return ""
    grenze = next((g for g in (20, 30, 50, 100) if p < g - 0.005), None)
    return f"Geschenk unter CHF {grenze}" if grenze else ""


def _zahl_gruende(h, t, preis):
    """Zahl nur mit Beleg im Titel; einzige Ausnahme der Anlass-Hook «Geschenk unter CHF N» mit passendem Live-Preis."""
    anlass = re.match(r"^Geschenk unter CHF ([0-9]+)$", h)
    if anlass:
        try:
            p = float(preis)
        except (TypeError, ValueError):
            p = 0
        return [] if (p > 0 and p < float(anlass.group(1))) else ["Anlass-Preis stimmt nicht"]
    return [f"Zahl «{z}» steht nicht im Titel" for z in re.findall(r"[0-9]+", h)
            if not re.search(rf"(^|[^0-9]){z}([^0-9]|$)", t)]


def hook_pruefen(hook, th, title, preis):
    """Port von hookPruefen(): {ok, gruende, ziel24}."""
    h, t, g = str(hook or "").strip(), str(title or ""), []
    if not h:
        return {"ok": False, "gruende": ["leer"]}
    if jslen(h) > HOOK_HART:
        g.append(f"zu lang ({jslen(h)} > {HOOK_HART})")
    g += _zahl_gruende(h, t, preis)
    if VERSPRECHEN.search(h):
        g.append("Trend-/Verknappungs-/Wirkversprechen")
    if HEIL.search(h) or HOOK_HEIL.search(h):
        g.append("Heilwort")
    for wort, muster, raum_frei in HOOK_PASST:
        m = wort.search(h)
        if m and not _passt(muster, raum_frei, t) and not wort.search(t):
            g.append(f"passt nicht zur Ware («{m.group(0)}»)")
    return {"ok": not g, "gruende": g, "ziel24": jslen(h) <= HOOK_MAX}


def szenen_hooks(title):
    for muster, aus, hooks in SZENEN:
        if muster.search(title) and not (aus and aus.search(title)):
            return hooks
    return []


def hook_varianten(th, title, preis):
    ok = lambda h: bool(h) and hook_pruefen(h, th, title, preis)["ok"]   # noqa: E731
    sz = sorted([h for h in szenen_hooks(title) if ok(h)], key=lambda h: 0 if jslen(h) <= HOOK_MAX else 1)
    szene = sz[0] if sz else ""
    ph = produkt_hook(th, title)
    produkt = ph if ok(ph) else ""
    ah = anlass_hook(th, title, preis)
    anlass = ah if ok(ah) else ""
    return [(f, h) for f, h in (("szene", szene), ("produkt", produkt), ("anlass", anlass)) if h]


def lernen(pfad=LERNEN):
    try:
        return json.load(open(pfad, encoding="utf-8"))
    except Exception:  # noqa: BLE001 — wie der Motor: fehlt/kaputt → {}
        return {}


def hook_fuer(th, pid, title="", preis=0, gew=None):
    """Port von hookFuer(): Familien-Wahl stabil je pid; Rueckfall Themenliste mit Lern-Gewichten (social/_lernen.json hooks)."""
    v = hook_varianten(th, title, preis)
    if v:
        r = num("hook:" + str(pid)) % 3
        sz = next((x for x in v if x[0] == "szene"), None)
        rest = [x for x in v if x[0] != "szene"]
        if sz and (r < 2 or not rest):
            return sz[1]
        pool = rest or v
        return pool[num("hookf:" + str(pid)) % len(pool)][1]
    if gew is None:
        gew = lernen().get("hooks") or {}
    liste = [h for h in HOOKS.get(th) or HOOKS["allgemein"] if hook_pruefen(h, th, title, preis)["ok"]]
    if not liste:
        liste = [h for h in HOOKS["allgemein"] if hook_pruefen(h, th, title, preis)["ok"]]
    if not liste:
        liste = ["Schon gesehen?"]
    best = sorted(liste, key=lambda h: -(gew.get(h) or 0))
    top = best[:2]
    n = num(pid) % 3
    return liste[num(pid) % len(liste)] if n == 2 else top[n % len(top)]


def hook_neurender(alt, titel, preis, pid):
    """Neu-Render (reel_neu_rendern.py): (hook, grund). Alter Hook besteht die Motor-Pruefung → bleibt. Sonst Ersatz aus den
    Motor-Familien (gleiche Vorlagen, gleiche Wahl je pid). Besteht auch der nicht → '' (make_reel.sh/overlay.py zeigen dann
    keinen Hook) — nichts erfinden."""
    th = thema(titel or "")
    alt = re.sub(r"\s*👀\s*$", "", str(alt or "")).strip()
    pa = hook_pruefen(alt, th, titel, preis)
    if pa["ok"]:
        return alt, "alt besteht"
    neu = hook_fuer(th, pid, titel, preis)
    pn = hook_pruefen(neu, th, titel, preis)
    if pn["ok"]:
        return neu, "ersetzt: " + "; ".join(pa["gruende"])
    return "", "kein Hook besteht: alt " + "; ".join(pa["gruende"]) + " · Ersatz " + "; ".join(pn["gruende"])


# ---------------------------------------------------------------- Gleichlauf gegen den ECHTEN Motor
def motor_js(faelle, lernen_pfad=LERNEN):
    """faelle = [{hook, th?, title, preis, pid}] → Motor-Ergebnisse {pruef:[{ok,gruende}], fuer:[hook]} ueber node.
    Der «Text»-Block des Motors (VERBOTEN … hookFuer) wird mit num/HEIL und reel_titel.mjs ausgefuehrt — nur fuer den Test."""
    js = r"""
const fs=require('fs');
const src=fs.readFileSync(process.argv[1],'utf8');
const a=src.indexOf('// ---------------------------------------------------------------- Text'), b=src.indexOf('\nfunction nutzen(desc)');
if(a<0||b<0) throw new Error('Text-Block im Motor nicht gefunden');
const kopf=/const num = [^\n]*\n/.exec(src)[0]+/const HEIL = [^\n]*\n/.exec(src)[0];
const LP=process.argv[2];
import('./automation/lib/reel_titel.mjs').then(m=>{
  const body=kopf+src.slice(a,b).replace("'social/_lernen.json'",'LP_')+'\n;return {hookPruefen,hookFuer,thema,HOOKS,SZENEN,HOOK_PASST,VERSPRECHEN,ANLASS_THEMEN,RAUM_FREMD,HOOK_HEIL,HEIL,HOOK_MAX};';
  const E=new Function('PRAEP','kurzTitel','zeilen','fs','LP_',body)(m.PRAEP,m.kurzTitel,m.zeilen,fs,LP);
  const F=JSON.parse(fs.readFileSync(0,'utf8'));
  console.log(JSON.stringify({
    pruef:F.map(x=>{const r=E.hookPruefen(x.hook,x.th||E.thema(x.title),x.title,x.preis);return {ok:r.ok,gruende:r.gruende};}),
    fuer:F.map(x=>E.hookFuer(x.th||E.thema(x.title),x.pid,x.title,x.preis)),
    thema:F.map(x=>E.thema(x.title)),
    daten:{hooks:E.HOOKS, szenen:E.SZENEN.map(([m,a,h])=>[m.source,a?a.source:null,h]),
           passt:E.HOOK_PASST.map(([w,f])=>[w.source,String(f)]), versprechen:E.VERSPRECHEN.source, anlass:[...E.ANLASS_THEMEN].sort(),
           raum:E.RAUM_FREMD.source, hookheil:E.HOOK_HEIL.source, heil:E.HEIL.source, max:E.HOOK_MAX,
           flags:[...E.SZENEN.flatMap(([m,a])=>[m,a].filter(Boolean)),...E.HOOK_PASST.map(([w])=>w),E.VERSPRECHEN].map(r=>r.flags)}}));
});
"""
    r = subprocess.run([NODE, "-e", js, MOTOR, lernen_pfad], input=json.dumps(faelle), capture_output=True, text=True, cwd=REPO,
                       timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-400:])
    return json.loads(r.stdout.strip().split("\n")[-1])


# ---------------------------------------------------------------- Queue lesen (Korpus) + Neu-Render-Hilfen
def caption_teile(cap):
    """(hook, titel, preis_fuer_hook) aus einer Queue-Caption. «ab CHF» = Variantenspanne → Preis 0 (der Anlass-Hook braucht den
    hoechsten Preis, den die Caption nicht traegt — wie hookPreis() im Motor; ohne ihn kein «Geschenk unter CHF …»)."""
    cap = cap or ""
    hook = re.sub(r"\s*👀\s*$", "", cap.split("\n")[0]).strip()
    m = re.search(r"«([^»]+)»", cap)
    p = re.search(r"CHF (\d+\.\d\d)", cap)
    preis = 0 if re.search(r"\bab CHF", cap) else (float(p.group(1)) if p else 0)
    return hook, (m.group(1) if m else ""), preis


def caption_hook_setzen(cap, neu):
    """Erste Caption-Zeile = Hook (+ « 👀», wie der Motor). Leerer Hook → Zeile ganz weg (nicht ein nacktes «👀»)."""
    zeilen = (cap or "").split("\n")
    if not zeilen or "«" in zeilen[0]:
        return cap                  # Altformat: erste Zeile ist der Titel («…» ✨), kein Hook → Caption bleibt, Titel bleibt lesbar
    auge = " 👀" if zeilen[0].rstrip().endswith("👀") else ""
    if neu:
        zeilen[0] = neu + auge
    else:
        zeilen = zeilen[1:]
    return "\n".join(zeilen)


def korpus(csv_pfad=None):
    import csv
    csv_pfad = csv_pfad or os.path.join(REPO, "automation", "reels_seed.csv")
    out = []
    for r in csv.DictReader(open(csv_pfad, encoding="utf-8")):
        if not r.get("id", "").startswith("cjreel-"):
            continue
        hook, titel, preis = caption_teile(r.get("caption", ""))
        if hook and titel:
            out.append(dict(hook=hook, title=titel, preis=preis, pid=r["id"][len("cjreel-"):], status=r.get("status", "")))
    return out


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    fehler = 0

    def pr(name, ok):
        nonlocal fehler
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} {name}")
    mod = sys.modules[__name__]
    # 1. Kanarien (Befund 21.12.)
    yoga = ("10 Minuten, jeden Tag 👀", "Haltungskorrektur Yoga-Rückenstab", 29.90, "1590231024234147840")
    h, grund = hook_neurender(*yoga)
    pr(f"Befund 21.12.: Yoga-Rückenstab «10 Minuten, jeden Tag» → «{h}» ({grund})",
       h != "10 Minuten, jeden Tag" and "10" not in h and hook_pruefen(h, thema(yoga[1]), yoga[1], yoga[2])["ok"])
    pr("guter alter Hook bleibt («Training ohne Studio?» auf Yoga-Matte)",
       hook_neurender("Training ohne Studio? 👀", "Yoga-Matte rutschfest", 24.9, "x1") == ("Training ohne Studio?", "alt besteht"))
    pr("Zahl MIT Beleg im Titel bleibt («6 Kabelhalter» auf «Kabelhalter Set zu 6 Stück»)",
       hook_neurender("6 Kabelhalter fürs Pult", "Kabelhalter Set zu 6 Stück", 12.9, "x2")[1] == "alt besteht")
    pr("Anlass nur mit passendem Preis (24.90 < 30 ja, 34.90 nein, Spanne/0 nein)",
       hook_pruefen("Geschenk unter CHF 30", "schmuck", "Halskette Herz", 24.9)["ok"]
       and not hook_pruefen("Geschenk unter CHF 30", "schmuck", "Halskette Herz", 34.9)["ok"]
       and not hook_pruefen("Geschenk unter CHF 30", "schmuck", "Halskette Herz", 0)["ok"])
    pr("caption_teile: «ab CHF» → Preis 0 (kein Anlass ohne Hoechstpreis)",
       caption_teile("X 👀\n«T»\n\nab CHF 20.90 · Gratis")[2] == 0 and caption_teile("X 👀\n«T»\n\nCHF 20.90 ·")[2] == 20.9)
    pr("caption_hook_setzen: erste Zeile ersetzt, 👀 bleibt; leer → Zeile weg; Altformat-Titelzeile bleibt",
       caption_hook_setzen("Alt 👀\n«T»", "Neu") == "Neu 👀\n«T»" and caption_hook_setzen("Alt 👀\n«T»", "") == "«T»"
       and caption_hook_setzen("«Titel» ✨ Jetzt\nCHF 9.90", "Neu") == "«Titel» ✨ Jetzt\nCHF 9.90")
    # 2. Mutationsprobe je Schutzbedingung: jeder Fall ist rot; schaltet man genau diese Bedingung im Port ab, wird er gruen.
    #    Gruen nach der Mutation beweist, dass der Fall an DIESER Bedingung haengt (nicht zufaellig an einer anderen).
    faelle = [
        ("Laenge > 40", "Ein sehr langer Satz, der gar nicht mehr aufhört zu reden", "allgemein", "Glas Vase", 20,
         "HOOK_HART", 10 ** 6),
        ("Zahl ohne Beleg", "10 Minuten, jeden Tag", "fitness", "Haltungskorrektur Yoga-Rückenstab", 29.9,
         "_zahl_gruende", lambda h, t, p: []),
        ("Anlass-Preis falsch", "Geschenk unter CHF 20", "schmuck", "Halskette Herz", 24.9, "_zahl_gruende", lambda h, t, p: []),
        ("Versprechen", "Das will jetzt jeder", "allgemein", "Glas Vase", 20, "VERSPRECHEN", re.compile(r"(?!x)x")),
        ("Heilwort", "Endlich ohne Schmerz?", "allgemein", "Glas Vase", 20, "HEIL", re.compile(r"(?!x)x")),
        ("Heilwort (Hook-Liste)", "Kleine Therapie für dich", "allgemein", "Glas Vase", 20, "HOOK_HEIL", re.compile(r"(?!x)x")),
        ("Warengruppe (Gassi auf Katzennapf)", "Endlich Ruhe beim Gassi?", "haustier", "Katzennapf aus Keramik", 20, "HOOK_PASST", []),
        ("Raum fremd (Zuhause auf Auto-Organizer)", "Dein Zuhause, gemütlicher", "home", "Auto Organizer Rücksitz", 20,
         "HOOK_PASST", []),
    ]
    for name, hook, th, titel, preis, attr, ersatz in faelle:
        vor = hook_pruefen(hook, th, titel, preis)
        alt = getattr(mod, attr)
        setattr(mod, attr, ersatz)
        try:
            nach = hook_pruefen(hook, th, titel, preis)
        finally:
            setattr(mod, attr, alt)
        pr(f"Mutation «{name}»: rot ({'; '.join(vor['gruende'])}) → ohne {attr} gruen", not vor["ok"] and nach["ok"])
    # 3. Gleichlauf Port = Motor: alle Queue-Hooks mit ihrem Titel, dazu jede Vorlage (HOOKS/SZENEN/Anlass) an jedem 7. Titel
    k = korpus()
    pr(f"Korpus gelesen ({len(k)} Queue-Reels mit Hook und Titel)", len(k) >= 100)
    vorlagen = sorted({h for l in HOOKS.values() for h in l} | {h for _, _, l in SZENEN for h in l}
                      | {"Geschenk unter CHF 20", "Geschenk unter CHF 30", "Geschenk unter CHF 50"})
    extra = [dict(hook=v, title=x["title"], preis=x["preis"] or 24.9, pid=x["pid"]) for i, x in enumerate(k[::7]) for v in vorlagen[i % 5::5]]
    alle = [dict(hook=x["hook"], title=x["title"], preis=x["preis"], pid=x["pid"]) for x in k] + extra
    try:
        js = motor_js(alle)
        py_p = [hook_pruefen(x["hook"], thema(x["title"]), x["title"], x["preis"]) for x in alle]
        ab_p = [i for i, (a, b) in enumerate(zip(py_p, js["pruef"])) if a["ok"] != b["ok"] or a["gruende"] != b["gruende"]]
        ab_t = [i for i, x in enumerate(alle) if thema(x["title"]) != js["thema"][i]]
        py_f = [hook_fuer(thema(x["title"]), x["pid"], x["title"], x["preis"]) for x in alle]
        ab_f = [i for i, (a, b) in enumerate(zip(py_f, js["fuer"])) if a != b]
        for i in (ab_p + ab_f)[:6]:
            print(f"     Abweichung: {alle[i]['hook']!r} / {alle[i]['title'][:50]!r} → py {py_p[i]['gruende']}/{py_f[i]!r} · "
                  f"js {js['pruef'][i]['gruende']}/{js['fuer'][i]!r}")
        pr(f"Gleichlauf hookPruefen py = js ({len(alle)} Faelle, {len(ab_p)} Abweichungen)", not ab_p and len(alle) >= 300)
        pr(f"Gleichlauf hookFuer py = js ({len(ab_f)} Abweichungen)", not ab_f)
        pr(f"Gleichlauf thema py = js ({len(ab_t)} Abweichungen)", not ab_t)
        # Daten-Gleichlauf: Vorlagen und Regeln Zeichen fuer Zeichen (Faelle allein sehen eine geaenderte Vorlage nur, wenn ein
        # Korpus-Titel genau dort landet — gemessen 21.12.: «Training ohne Studio?» im Motor umbenannt fiel in 2'380 Faellen nicht auf)
        d = js["daten"]
        pr("Daten: HOOKS (Themen-Rueckfall) = Motor", d["hooks"] == HOOKS)
        pr(f"Daten: SZENEN ({len(SZENEN)}) Muster/Ausschluss/Hooks = Motor",
           len(d["szenen"]) == len(SZENEN) and all(jsre(m, re.I).pattern == pm.pattern and ((a is None and pa is None) or
                                                   (a is not None and pa is not None and jsre(a, re.I).pattern == pa.pattern)) and h == ph
                                                   for (m, a, h), (pm, pa, ph) in zip(d["szenen"], SZENEN)))
        def passt_js(w, f):
            lits = re.findall(r"/((?:\\/|[^/\n])+)/i\.test\(t\)", f)
            return (jsre(w, re.I).pattern, [jsre(x, re.I).pattern for x in lits], "!RAUM_FREMD.test(t)" in f)
        pr(f"Daten: HOOK_PASST ({len(HOOK_PASST)}) Wort/Titel-Muster/Raum = Motor",
           [passt_js(w, f) for w, f in d["passt"]] == [(w.pattern, [m.pattern for m in ms], rf) for w, ms, rf in HOOK_PASST])
        pr("Daten: VERSPRECHEN/RAUM_FREMD/HOOK_HEIL/HEIL/HOOK_MAX/ANLASS_THEMEN = Motor",
           jsre(d["versprechen"], re.I).pattern == VERSPRECHEN.pattern and d["raum"] == RAUM_FREMD.pattern
           and d["hookheil"] == HOOK_HEIL.pattern and d["heil"] == HEIL.pattern and d["max"] == HOOK_MAX
           and d["anlass"] == sorted(ANLASS_THEMEN))
        pr("Daten: alle Motor-Muster nur mit Flag i (sonst passt der Port-Flag re.I nicht)", set(d["flags"]) == {"i"})
        # Mutationsprobe des Gleichlaufs: veraendert man den Port, MUSS er abweichen (sonst vergleicht er nichts)
        for attr, ersatz, was in (("VERSPRECHEN", re.compile(r"(?!x)x"), "pruef"), ("SZENEN", SZENEN[1:], "fuer"),
                                  ("HOOK_PASST", [x for x in HOOK_PASST if x[0].pattern != "gassi"], "pruef")):
            alt = getattr(mod, attr)
            setattr(mod, attr, ersatz)
            try:
                if was == "pruef":
                    n = sum(1 for i, x in enumerate(alle) if hook_pruefen(x["hook"], thema(x["title"]), x["title"], x["preis"])["gruende"]
                            != js["pruef"][i]["gruende"])
                else:
                    n = sum(1 for i, x in enumerate(alle) if hook_fuer(thema(x["title"]), x["pid"], x["title"], x["preis"]) != js["fuer"][i])
            finally:
                setattr(mod, attr, alt)
            pr(f"Gleichlauf-Mutation: Port ohne {attr}-Teil → {n} Abweichungen ({was})", n > 0)
        rot = sum(1 for p in py_p if not p["ok"])
        pr(f"Gegenprobe: Gleichlauf sieht rote UND gruene Faelle ({rot} rot / {len(py_p) - rot} gruen)", 0 < rot < len(py_p))
    except Exception as e:  # noqa: BLE001
        pr(f"Gleichlauf gegen den Motor ({type(e).__name__}: {str(e)[:160]})", False)
    # 4. Der Motor definiert die Funktionen, die hier portiert sind, noch an derselben Stelle (sonst greift der Gleichlauf ins Leere)
    src = open(MOTOR, encoding="utf-8").read()
    pr("Motor: hookPruefen/hookFuer/HOOK_PASST/SZENEN/HOOKS im «Text»-Block",
       all(x in src for x in ("function hookPruefen(", "function hookFuer(", "const HOOK_PASST = [", "const SZENEN = [", "const HOOKS = {")))
    print(f"SELBSTTEST {'OK' if not fehler else f'ROT ({fehler})'}")
    return 1 if fehler else 0


def korpus_probe(stichprobe=12):
    """Wie viele Queue-Hooks fallen durch die Motor-Pruefung? (nur lesen)"""
    import collections
    k = korpus()
    rot = [(x, hook_pruefen(x["hook"], thema(x["title"]), x["title"], x["preis"])) for x in k]
    rot = [(x, p) for x, p in rot if not p["ok"]]
    st = collections.Counter(x["status"] for x, _ in rot)
    gr = collections.Counter(re.sub(r"\s*[(«].*", "", g).strip() for _, p in rot for g in p["gruende"])
    neu = [x for x, _ in rot if x["status"] in ("meisterwerk-tor-skip", "preis-veraltet-skip", "ready")]
    print(f"KORPUS: {len(k)} Queue-Reels mit Hook · {len(rot)} rot · davon im Neu-Render-Bereich (ready/meisterwerk-tor-skip/"
          f"preis-veraltet-skip): {len(neu)}")
    print("  nach Status:", dict(st.most_common()))
    print("  nach Grund:", dict(gr.most_common()))
    for x in neu[:stichprobe]:
        h, g = hook_neurender(x["hook"], x["title"], x["preis"], x["pid"])
        print(f"  [{x['status']}] {x['pid']}: «{x['hook']}» → «{h}» · {x['title'][:48]} · {g}")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--korpus" in sys.argv:
        sys.exit(korpus_probe(int(sys.argv[sys.argv.index("--korpus") + 1]) if len(sys.argv) > sys.argv.index("--korpus") + 1 else 12))
    print(__doc__)
