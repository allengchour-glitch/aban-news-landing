// Korrekturen im Shop-Design vom 27.12.2026, reine Textersetzung ohne Netz (Anwenden: apply.mjs, Prüfen: patch_test.mjs).
//
// 1) Gratisversand-Betrag: Leiste (layout/theme.liquid), Zeile (snippets/cart-summary.liquid) und Reihe «mehr dazulegen»
//    (snippets/lx-warenkorb-ergaenzung.liquid) rechneten einen Rabatt von 10 bzw. 15 % auf den ganzen Korb voraus. Den gibt es so
//    nicht mehr. Gemessen 27.12.: Korb 44.80 zeigte «noch CHF 14.03», bis CHF 50 fehlen 5.20.
// 2) Französische Seiten, deren Übersetzung fertig ist (Metafeld luxestyle.fr_fertig = «ja»), dürfen in den Google-Index.
//
// Jede Fundstelle muss genau einmal vorkommen, sonst Abbruch. Marken der bestehenden Wächter bleiben stehen.
export const DATEIEN = ['layout/theme.liquid', 'snippets/cart-summary.liquid', 'snippets/lx-warenkorb-ergaenzung.liquid'];

const T = {
  'layout/theme.liquid': [
    [
      `var gratis=chl||tot>=5000, rest=gratis?0:(keinMr?Math.max(0,5000-tot):Math.max(5556-sub, Math.floor(((5000-tot)*10+8)/9)));`,
      `var gratis=chl||tot>=5000, rest=gratis?0:Math.max(0,5000-tot); /* LX-BALKEN-2712: der echte Abstand zu CHF 50 nach Rabatt. Vorher wurde ein Rabatt von 10 bzw. 15 % auf den ganzen Korb vorausgerechnet: bei 44.80 stand «noch 14.03» statt 5.20. */`,
    ],
    [
      `    if(!gratis&&(cart.kein_mr!==undefined?cart.wickel===true:!!document.querySelector('.lux-gratisversand[data-lux-wickel="1"]')))rest=Math.max(5883-(cart.original_total_price||sub),Math.floor(((5000-tot)*20+16)/17)); /* LX-WICKEL-KOMBI-2212: Rizinusoel-Wickel im Korb = bis 15 % statt 10 % */\n`,
      `    /* LX-WICKEL-KOMBI-2212: Sonderrechnung fuer Wickel entfallen, siehe LX-BALKEN-2712 */\n`,
    ],
    [
      `'<div class="track"><div class="fill" style="width:'+Math.min(100,Math.round(totS/5000*100))+'%"></div></div>'+`,
      `'<div class="track"><div class="fill" style="width:'+Math.max(0,Math.min(99,Math.floor(totS/50)))+'%"></div></div>'+`,
    ],
    [
      `'<div class="track"><div class="fill" style="width:'+Math.min(100,Math.round(sub/5000*100))+'%"></div></div>'+`,
      `'<div class="track"><div class="fill" style="width:'+Math.max(0,Math.min(99,Math.floor(tot/50)))+'%"></div></div>'+`,
    ],
    [
      `      {%- unless lx_nonprimary_indexable -%}\n        <meta name="robots" content="noindex, follow">`,
      `      {%- comment -%} LX-FR-FERTIG-2712: Seiten mit fertiger Übersetzung (Metafeld luxestyle.fr_fertig = «ja») dürfen in den Index. Rücknahme: diesen Block löschen. {%- endcomment -%}
      {%- if request.locale.iso_code == 'fr' -%}
        {%- assign lx_fr_fertig = '' -%}
        {%- case template.name -%}
          {%- when 'product' -%}{%- assign lx_fr_fertig = product.metafields.luxestyle.fr_fertig.value -%}
          {%- when 'collection' -%}{%- assign lx_fr_fertig = collection.metafields.luxestyle.fr_fertig.value -%}
          {%- when 'article' -%}{%- assign lx_fr_fertig = article.metafields.luxestyle.fr_fertig.value -%}
        {%- endcase -%}
        {%- if lx_fr_fertig == 'ja' -%}{%- assign lx_nonprimary_indexable = true -%}{%- endif -%}
      {%- endif -%}
      {%- unless lx_nonprimary_indexable -%}\n        <meta name="robots" content="noindex, follow">`,
    ],
  ],
  'snippets/cart-summary.liquid': [
    [
      `          {%- if lux_kein_mr -%}{%- assign lux_gv_rest = 5000 | minus: cart.total_price -%}{%- else -%}
          {%- assign lux_gv_rest = 5556 | minus: cart.items_subtotal_price -%}
          {%- assign lux_gv_rest2 = 5000 | minus: cart.total_price | times: 10 | plus: 8 | divided_by: 9 -%}
          {%- if lux_gv_rest2 > lux_gv_rest -%}{%- assign lux_gv_rest = lux_gv_rest2 -%}{%- endif -%}{%- if lux_wickel -%}{%- assign lux_gv_rest = 5883 | minus: cart.original_total_price -%}{%- assign lux_gv_rest4 = 5000 | minus: cart.total_price | times: 20 | plus: 16 | divided_by: 17 -%}{%- if lux_gv_rest4 > lux_gv_rest -%}{%- assign lux_gv_rest = lux_gv_rest4 -%}{%- endif -%}{%- endif -%}{%- endif -%}\n`,
      `          {%- comment -%} LX-BALKEN-2712: der echte Abstand zu CHF 50 nach Rabatt, wie in der Leiste (layout/theme.liquid). {%- endcomment -%}
          {%- assign lux_gv_rest = 5000 | minus: cart.total_price -%}\n`,
    ],
  ],
  'snippets/lx-warenkorb-ergaenzung.liquid': [
    [
      `  {%- elsif lx_wke_mr -%}
    {%- assign lx_wke_rest = 5556 | minus: cart.items_subtotal_price -%}
    {%- assign lx_wke_rest2 = 5000 | minus: cart.total_price | times: 10 | plus: 8 | divided_by: 9 -%}
    {%- if lx_wke_rest2 > lx_wke_rest -%}{%- assign lx_wke_rest = lx_wke_rest2 -%}{%- endif -%}
    {%- if lx_wke_wk -%}{%- assign lx_wke_rest = 5883 | minus: cart.original_total_price -%}{%- assign lx_wke_rest4 = 5000 | minus: cart.total_price | times: 20 | plus: 16 | divided_by: 17 -%}{%- if lx_wke_rest4 > lx_wke_rest -%}{%- assign lx_wke_rest = lx_wke_rest4 -%}{%- endif -%}{%- endif -%}
  {%- else -%}\n`,
      `  {%- else -%}{%- comment -%} LX-BALKEN-2712: echter Abstand; Artikel mit Mengenrabatt kommen nicht in die Reihe (siehe unten), darum bleibt die Rechnung nach dem Dazulegen richtig. {%- endcomment -%}\n`,
    ],
    [
      `    {%- if p.available and p.gift_card? == false and p.price >= lx_wke_rest and p.price >= 500 and p.price <= 1990 and p.media.size >= 2 and p.selected_or_first_available_variant.requires_shipping -%}\n`,
      `    {%- if p.tags contains 'mengenrabatt-a' or p.tags contains 'mengenrabatt-b' or p.tags contains 'wickel-kombi' -%}{%- continue -%}{%- endif -%}
    {%- if p.available and p.gift_card? == false and p.price >= lx_wke_rest and p.price >= 500 and p.price <= 2290 and p.media.size >= 2 and p.selected_or_first_available_variant.requires_shipping -%}\n`,
    ],
    [
      `  {%- if lx_wke_n < 3 -%}\n`,
      `  {%- assign lx_wke_reicht = false -%}{%- if lx_wke_n > 0 -%}{%- assign lx_wke_reicht = true -%}{%- endif -%}{%- comment -%} LX-BALKEN-2712: entweder nur Artikel, die allein reichen, oder nur kleinere; nie gemischt. {%- endcomment -%}
  {%- if lx_wke_n < 1 -%}\n`,
    ],
    [
      `        {%- if request.locale.iso_code == 'fr' -%}
          🎁 Livraison gratuite pour <strong>{{ lx_wke_rest | money }}</strong> de plus
        {%- else -%}
          🎁 Für <strong>{{ lx_wke_rest | money }}</strong> mehr gratis liefern
        {%- endif -%}\n`,
      `        {%- if request.locale.iso_code == 'fr' -%}
          {%- if lx_wke_reicht -%}🎁 Avec <strong>un de ces articles</strong>, la livraison est gratuite{%- else -%}🎁 Petits articles à ajouter{%- endif -%}
        {%- else -%}
          {%- if lx_wke_reicht -%}🎁 Mit <strong>einem dieser Artikel</strong> liefern wir gratis{%- else -%}🎁 Kleine Artikel zum Dazulegen{%- endif -%}
        {%- endif -%}\n`,
    ],
  ],
};

export function patch(name, text) {
  let s = text;
  for (const [alt, neu] of T[name]) {
    const n = s.split(alt).length - 1;
    if (n !== 1) throw new Error(`${name}: Stelle ${n}-mal gefunden statt einmal: ${alt.trim().slice(0, 90)}`);
    s = s.replace(alt, () => neu);
  }
  return s;
}
export const istGepatcht = (name, text) => T[name].every(([, neu]) => text.includes(neu));
