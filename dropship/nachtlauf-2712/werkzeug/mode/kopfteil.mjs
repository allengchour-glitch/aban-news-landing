// Alter Textkopf einer Produktseite: alles vor der ersten Überschrift, Liste, Tabelle oder dem ersten Kasten. Kommentare zählen nicht als Ende.
// Gibt [kopf, hinweise, rest] zurück; Hinweise (Sicherheit, Zubehör, Alter) bleiben erhalten.
const HIN=/⚠️|🔞|nicht für kinder|einverständnis|adapter|schuko|herzschritt|ab 18\b|powerbank|🧺|kein medizin|achtung|nicht dabei|prüfnorm|lieferumfang|abgebildet ist|foto zeigt/i;
export function kopfteil(d,ohne){const e=d.search(/<h[2-4]|<ul|<ol|<div|<table|<details/);const k=e<0?d:d.slice(0,e),rest=e<0?'':d.slice(e);
 const h=[...k.matchAll(/<p(?: [^>]*)?>((?:(?!<\/p>)[\s\S])*)<\/p>/g)].filter(m=>{const t=m[1].replace(/<[^>]+>/g,' ');return HIN.test(t)&&t.length<420&&!(ohne&&ohne.test(t))&&!/\b(ideal|perfekt|stilvoll|elegant|begleiter)\b/i.test(t)}).map(m=>m[0]);return [k,h.join('\n'),rest]}
