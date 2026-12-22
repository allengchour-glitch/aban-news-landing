# encoding: utf-8
# Offline-Beleg Wickel-Kombi: ruby test_offline.rb <ordner_alt> <ordner_neu>  (Dateien wie theme_backup, ohne Endung). Echte Vorlagen, Shopify-Filter als Attrappen.
# Zeigt: andere Produkte/Körbe = zeichengleiche Ausgabe, Wickel = Kombi in DE + FR, «noch X» hält auch mit −15 %.
require 'liquid'; require 'json'
module Attrappen
  def money(c) = format('CHF %.2f', c.to_i / 100.0)
  def money_without_currency(c) = format('%.2f', c.to_i / 100.0)
  def json(x) = x.to_json
  def image_url(i, *_) = i.to_s
  def image_tag(u, *_) = u.to_s
end
Liquid::Template.register_filter(Attrappen)
ALT, NEU = ARGV
def les(o, n) = File.read(File.join(o, n), encoding: 'UTF-8')
def pdp(o)
  s = les(o, 'templates__product.json'); s = s[(s.index('*/') + 2)..] if s.lstrip.start_with?('/*')
  JSON.parse(s)['sections']['main']['blocks']['product-details']['blocks']['lux_mengenrabatt']['settings']['custom_liquid']
end
def block(o)
  s = les(o, 'snippets__cart-summary.liquid'); a = s.rindex("\n", s.index('LUX-GRATISVERSAND-HINWEIS')) + 1
  e = s.index("\n    {%- endunless -%}\n", a); s[a..(e + "\n    {%- endunless -%}\n".size - 1)]
end
def erg(o) = les(o, 'snippets__lx-warenkorb-ergaenzung.liquid')
def chl(o) = les(o, 'templates__cart.lux-chlager.liquid').sub('{%- layout none -%}', '')
def r(src, env) = Liquid::Template.parse(src, error_mode: :strict).render!(env)
F = []; $n = 0
def ok(name, c) = ($n += 1; F << name unless c)
WK = 16592643817863
def prod(id, tags, preis = 1690) = { 'id' => id, 'tags' => tags, 'variants' => [{ 'id' => 66048961577351, 'price' => preis }], 'selected_or_first_available_variant' => { 'id' => 7, 'available' => true } }
ROU = { 'cart_add_url' => '/cart/add', 'cart_url' => '/cart' }
%w[de fr].each do |l|
  q = { 'request' => { 'locale' => { 'iso_code' => l } }, 'routes' => ROU }
  { 'A' => prod(1, ['mengenrabatt-a']), 'B' => prod(2, ['mengenrabatt-b']), 'ohne' => prod(3, []), 'A mit kopiertem Tag' => prod(4, %w[mengenrabatt-a wickel-kombi]), 'Wickel ohne Tag' => prod(WK, ['mengenrabatt-a']) }.each do |n, p|
    ok("PDP #{l} #{n} zeichengleich", r(pdp(ALT), q.merge('closest' => { 'product' => p })) == r(pdp(NEU), q.merge('closest' => { 'product' => p })))
  end
  h = r(pdp(NEU), q.merge('closest' => { 'product' => prod(WK, %w[mengenrabatt-a wickel-kombi]) }))
  ok("PDP #{l} Beispiel 30.42/33.80", h.include?('30.42') && h.include?('33.80') && !h.include?('Mengenvorteil') && !h.include?('Avantage'))
  ok("PDP #{l} Sprache", l == 'de' ? h.include?('nach Wahl') && h.include?('in den Warenkorb') : h.include?('au choix') && h.include?('au panier') && h.include?('au lieu de') && !(h =~ /Stück|statt|Wickel-Kombi:|gewählte/))
  h2 = r(pdp(NEU), q.merge('closest' => { 'product' => prod(WK, %w[wickel-kombi], 2000) }))
  ok("PDP #{l} Preisänderung 20.00 → 36.00/40.00", h2.include?('36.00') && h2.include?('40.00'))
  puts h if ENV['ZEIG']
end
KOLL = (1..6).map { |i| { 'id' => 100 + i, 'title' => "K#{i}", 'url' => "/p#{i}", 'price' => 1490 + i * 80, 'available' => true, 'gift_card?' => false, 'media' => [1, 2], 'featured_image' => 'b', 'tags' => [], 'selected_or_first_available_variant' => { 'id' => i, 'price' => 1500, 'requires_shipping' => true } } }
# wie der echte Korb (gemessen 22.12.): items_subtotal_price ist NACH Zeilenrabatt = total_price, der volle Warenwert steht nur in original_total_price
def korb(pos, sub, tot) = { 'item_count' => pos.size, 'requires_shipping' => true, 'total_price' => tot, 'items_subtotal_price' => tot, 'original_total_price' => sub, 'items' => pos.map { |t| { 'product_id' => 9, 'final_line_price' => tot / pos.size, 'requires_shipping' => true, 'product' => { 'tags' => t } } } }
W = %w[mengenrabatt-a wickel-kombi]
%w[de fr].each do |l|
  env = ->(k) { { 'cart' => k, 'request' => { 'locale' => { 'iso_code' => l } }, 'routes' => ROU, 'localization' => { 'country' => { 'iso_code' => 'CH' } }, 'collections' => { 'warenkorb-ergaenzung' => { 'products_count' => 6, 'products' => KOLL } } } }
  [[[['mengenrabatt-a']], 1690, 1690], [[['mengenrabatt-b'], []], 4000, 4000], [[[]], 4190, 4190], [[['profil-ch-lager']], 2000, 2000], [[['mengenrabatt-a']] * 3, 5070, 4563], [[[]], 6000, 6000]].each_with_index do |(p, s, t), i|
    k = env.(korb(p, s, t))
    ok("Korb #{l} #{i} zeichengleich (Hinweis)", r(block(ALT), k) == r(block(NEU), k))
    ok("Korb #{l} #{i} zeichengleich (Reihe)", r(erg(ALT), k) == r(erg(NEU), k))
    ok("Korb #{l} #{i} zeichengleich (JSON)", r(chl(ALT), k) == r(chl(NEU), k))
  end
  k = env.(korb([W], 1690, 1690)); h = r(block(NEU), k)
  ok("1 Wickel #{l}: noch 41.93 (alt 38.66)", h.include?('CHF 41.93') && r(block(ALT), k).include?('CHF 38.66') && h.include?('data-lux-wickel="1"'))
  ok("Reihe #{l} gleich wie Hinweis", r(erg(NEU), k).include?('CHF 41.93'))
  ok("JSON gültig + wickel", JSON.parse(r(chl(NEU), k))['wickel'] == true && JSON.parse(r(chl(NEU), k))['original_total_price'] == 1690 && !JSON.parse(r(chl(NEU), env.(korb([[]], 100, 100)))).key?('wickel'))
  k = env.(korb([W, W], 3380, 3042)); ok("2 Wickel #{l}: noch 25.03", r(block(NEU), k).include?('CHF 25.03'))
  k = env.(korb([W] * 3, 5770, 4906)); ok("3 Wickel 57.70 → 49.06 #{l}: noch 1.13 (max 58.83−57.70, 0.94/0.85)", r(block(NEU), k).include?('CHF 1.13'))
  k = env.(korb([W] * 4, 7360, 6256)); ok("4 Wickel #{l}: gratis", r(block(NEU), k) =~ /Gratisversand inklusive|gratuite incluse/)
end
puts F.empty? ? "OK #{$n}/#{$n}" : "FEHLER #{F.size}/#{$n}: #{F.join(' | ')}"
exit(F.empty? ? 0 : 1)
