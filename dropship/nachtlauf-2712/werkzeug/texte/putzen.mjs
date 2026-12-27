// Doppelte Bloecke aus Beschreibungen nehmen. Reine Rechnung, ohne Netz.
const klar=t=>t.replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
const norm=x=>klar(x).toLowerCase().replace(/[^\p{L}\d]+/gu,' ').trim();
export function putzen(h){let d=h;
 // <h3><h3>X</h3></h3>
 d=d.replace(/<(h[2-4])((?:\s[^>]*)?)>\s*<\1(?:\s[^>]*)?>([\s\S]*?)<\/\1>\s*<\/\1>/g,'<$1$2>$3</$1>');
 const m=d.match(/<h3>\s*Details auf einen Blick\s*<\/h3>\s*<ul>([\s\S]*?)<\/ul>\s*/);
 if(m){const vor=norm(d.slice(0,m.index));const L=[...m[1].matchAll(/<li[^>]*>([\s\S]*?)<\/li>/g)].map(x=>x[1].trim());const rest=L.filter(x=>{const n=norm(x);return n&&!vor.includes(n)&&!vor.includes(n.slice(0,70))});
  d=d.slice(0,m.index)+(rest.length?'<h3>Details auf einen Blick</h3><ul>'+rest.map(x=>`<li>${x}</li>`).join('')+'</ul>':'')+d.slice(m.index+m[0].length)}
 const box=/Sorglos shoppen/.test(d);
 if(box)d=d.replace(/<h3>\s*Versand (?:&amp;|&|und) Lieferung\s*<\/h3>\s*<p>\s*Lieferung 10[–-]20 Werktage\. 30 Tage Rückgaberecht gemäss Shop-Angaben\.\s*<\/p>\s*/g,'');
 d=d.replace(/30 Tage Rückgaberecht gemäss Shop-Angaben\./g,'30 Tage Rückgabe.');
 d=d.replace(/Nutze es nur wie vom Lieferanten beschrieben\./g,'Nutze es nur so, wie es in der Anleitung steht.').replace(/Angaben aus dem Datenblatt des Lieferanten\./g,'Angaben laut Hersteller.').replace(/((?:Bitte beachte|Beachte), dass asiatische Grössen (?:tendenziell|in der Regel) kleiner ausfallen); wählst du im Zweifelsfall die grössere Grösse\./g,'$1: Nimm im Zweifel die grössere Grösse.').replace(/atmungsactiv/g,'atmungsaktiv').replace(/Atmungsactiv/g,'Atmungsaktiv');
 for(let k=0;k<3;k++){const auf=(d.match(/<div\b/g)||[]).length,zu=(d.match(/<\/div>/g)||[]).length;if(auf>zu)d=d.replace(/<div class="ls-(?:produktdetails|feed-details)">\s*/,'');}
 return d.replace(/\s+$/,'')}
