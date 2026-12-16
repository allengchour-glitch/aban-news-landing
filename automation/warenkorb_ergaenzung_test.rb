# Offline-Test des Snippets LX-WK-ERGAENZUNG-1612 mit dem Ruby-Gem liquid (Shopify-Filter als Attrappen).
# encoding: utf-8
# ruby automation/warenkorb_ergaenzung_test.rb  → «OK n/n» oder Fehlerliste, Exit 1
require 'liquid'
module Attrappen
  def money(c) = format('CHF %.2f', c.to_i / 100.0)
  def image_url(img, *_) = "https://cdn.test/#{img}"
  def image_tag(url, *_) = "<img src=\"#{url}\">"
end
Liquid::Template.register_filter(Attrappen)
SRC = File.read(File.join(__dir__, 'warenkorb_ergaenzung_snippet.liquid'), encoding: 'UTF-8')
TPL = Liquid::Template.parse(SRC, error_mode: :strict)
def prod(id, price, tags: [], ship: true, gift: false, imgs: 3, avail: true)
  { 'id' => id, 'title' => "Artikel #{id}", 'url' => "/products/a#{id}", 'price' => price, 'available' => avail, 'gift_card?' => gift,
    'media' => Array.new(imgs) { |i| i }, 'featured_image' => "a#{id}.jpg", 'tags' => tags,
    'selected_or_first_available_variant' => { 'id' => id * 10, 'price' => price, 'requires_shipping' => ship } }
end
KOLL = [prod(1, 1490), prod(2, 1590), prod(3, 1590), prod(4, 1690, imgs: 1), prod(5, 1690, avail: false), prod(6, 1790), prod(7, 1990), prod(8, 1990)]
def korb(items, total: nil, sub: nil)
  t = total || items.sum { |i| i['final_line_price'] }
  { 'item_count' => items.size, 'requires_shipping' => items.any? { |i| i['requires_shipping'] }, 'total_price' => t,
    'items_subtotal_price' => sub || t, 'items' => items }
end
def pos(pid, preis, tags: [], ship: true) = { 'product_id' => pid, 'final_line_price' => preis, 'requires_shipping' => ship, 'product' => { 'tags' => tags } }
def run(cart, land: 'CH', loc: 'de')
  TPL.render!({ 'cart' => cart, 'collections' => { 'warenkorb-ergaenzung' => { 'products_count' => KOLL.size, 'products' => KOLL } },
               'localization' => { 'country' => { 'iso_code' => land } }, 'request' => { 'locale' => { 'iso_code' => loc } },
               'routes' => { 'cart_add_url' => (loc == 'fr' ? '/fr/cart/add' : '/cart/add'), 'cart_url' => (loc == 'fr' ? '/fr/cart' : '/cart') } },
              { strict_variables: false })
end
def ids(html) = html.scan(%r{name="id" value="(\d+)"}).flatten.map { |x| x.to_i / 10 }
F = []
def ok(name, cond) = (F << name unless cond)
h = run(korb([pos(99, 4880)]))
ok('48.80: Kopf CHF 1.20', h.include?('Für <strong>CHF 1.20</strong> mehr gratis liefern'))
ok('48.80: drei günstigste schliessende [1,2,3]', ids(h) == [1, 2, 3])
ok('48.80: Formular nach /cart/add + JS .js', h.include?('action="/cart/add"') && h.include?("'.js'") && h.include?("fetch('/cart.js'"))
h = run(korb([pos(99, 2000)]))
ok('20.00: Rest 30.00, keine schliesst → die teuersten 3 [6,7,8] in Kollektionsreihenfolge', ids(h) == [6, 7, 8] && h.include?('CHF 30.00'))
h = run(korb([pos(99, 3300)]))
ok('33.00: Rest 17.00 → 7,8 schliessen, dazu 6 (teuerster darunter)', ids(h).sort == [6, 7, 8])
ok('50.00: keine Reihe', !run(korb([pos(99, 5000)])).include?('lx-wke__item'))
ok('leer: keine Reihe', !run(korb([])).include?('lx-wke__item'))
ok('LI: keine Reihe', !run(korb([pos(99, 4880)]), land: 'LI').include?('lx-wke__item'))
ok('Korb 48.80 mit Artikel 1: [2,3,6] statt 1', ids(run(korb([pos(1, 1490), pos(99, 3390)]))) == [2, 3, 6])
ok('nur CH-Lager: keine Reihe', !run(korb([pos(99, 3000, tags: ['profil-ch-lager'])])).include?('lx-wke__item'))
ok('nur Geschenkkarte: keine Reihe', !run(korb([pos(98, 5000, ship: false)])).include?('lx-wke__item'))
h = run(korb([pos(99, 3000), pos(98, 5000, ship: false)]))
ok('Ware 30 + Karte 50: Rest 20.00', h.include?('CHF 20.00'))
h = run(korb([pos(99, 2700, tags: ['mengenrabatt-a']), pos(97, 2160, tags: ['mengenrabatt-a'])], total: 4374, sub: 4860))
ok('Mengenrabatt: Rest = max(55.56−48.60, ⌈(50−43.74)·10/9⌉) = 6.96', h.include?('CHF 6.96'))
ok('Mischkorb MR 30 + normal 25 = 55.00 (Hinweis: gratis): keine Reihe', !run(korb([pos(99, 3000, tags: ['mengenrabatt-a']), pos(97, 2500)], total: 5500, sub: 5500)).include?('lx-wke__item'))
h = run(korb([pos(99, 4880)]), loc: 'fr')
ok('FR: Kopf + Knopf + /fr/cart/add', h.include?('Livraison gratuite pour <strong>CHF 1.20</strong> de plus') && h.include?('Ajouter') && h.include?('action="/fr/cart/add"') && !h.include?('Hinzufügen'))
ok('Bild-Bedingung: Artikel 4 (1 Bild) und 5 (ausverkauft) nie', [2000, 3300, 4880].none? { |t| (ids(run(korb([pos(99, t)]))) & [4, 5]).any? })
n = 16
puts F.empty? ? "OK #{n}/#{n}" : "FEHLER: #{F.join(' | ')}"
exit(F.empty? ? 0 : 1)
