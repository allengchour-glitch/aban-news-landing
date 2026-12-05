// Offline-Test der Prüfregeln der Stichprobe (kein Netz, kein Schlüssel).
import { pruefen, PROFIL, FAELLE } from "./ki_helfer_stichprobe.mjs";
import assert from "node:assert/strict";
let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };
const lang = " Wir freuen uns auf Ihre Rückmeldung und beraten Sie gerne persönlich zu allen Fragen rund um Ihr Projekt.";
const eingabe = "Wir möchten die Küche streichen, ca. 20 m².";
const gut = "Guten Tag Herr Keller, vielen Dank für Ihre Anfrage zu 20 m². Der Preis beträgt [Betrag CHF], Beginn am [Datum]." + lang;
ok(pruefen(gut, { eingabe, platzhalter: true }).length === 0, "gute Ausgabe besteht");
ok(pruefen(gut.replace("Ihre Anfrage", "Ihre Anfrage ß"), { eingabe, platzhalter: true }).some((x) => x.includes("ß")), "ß wird erkannt");
ok(pruefen(gut.replace("[Betrag CHF]", "1500 CHF").replace("[Datum]", "[Beginn]"), { eingabe, platzhalter: true }).some((x) => x.includes("1500")), "erfundene Zahl wird erkannt");
ok(pruefen(gut.replace("[Betrag CHF]", "ein Betrag").replace("[Datum]", "bald"), { eingabe, platzhalter: true }).some((x) => x.includes("Platzhalter")), "fehlender Platzhalter wird erkannt");
ok(pruefen(gut.replace("Platzhalter", ""), { eingabe, platzhalter: false }).length === 0, "ohne Platzhalterpflicht kein Befund");
ok(pruefen("Hallo du, wir machen das gern für dich und deine Familie, melde dich einfach bei uns, wir sind jeden Tag erreichbar.", { eingabe, platzhalter: false }).some((x) => x.includes("Sie-Anrede")), "du-Anrede wird erkannt");
ok(pruefen("kurz", { eingabe, platzhalter: false }).some((x) => x.includes("Länge")), "zu kurz");
ok(pruefen(gut + " Das kostet CHF 90 pro Stunde.", { eingabe, platzhalter: true }).length === 0, "Zahl aus dem Profil (90) ist erlaubt");
ok(pruefen(gut + " Das dauert 3 Tage.", { eingabe, platzhalter: true }).some((x) => x.includes("3")), "Zahl nur im Ausgabetext wird erkannt");
ok(FAELLE.length === 3 && PROFIL.firma.includes("Demo"), "3 Fälle, erfundenes Profil");
console.log(`ok Prüfungen KI-Helfer-Stichprobe: ${n}`);
