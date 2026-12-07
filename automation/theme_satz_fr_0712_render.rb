# theme_satz_fr_0712_render.rb — rendert ein Liquid-Schnipsel für /de und /fr mit Attrappen (Ruby-Liquid 5.14), liest die Vorlage von stdin, druckt JSON.
# Zweck: Beweis, dass die deutsche Ausgabe des Mega-Menüs nach dem Einbau des französischen Zweigs BYTE FÜR BYTE gleich bleibt.
# Die Shopify-eigenen Blöcke {% doc %} und {% stylesheet %} kennt Standard-Liquid nicht; sie werden vor dem Rendern entfernt (sie erzeugen keine Ausgabe-Zeichen im Menü).
require 'liquid'
require 'json'

src = STDIN.read
src = src.gsub(/\{%-?\s*doc\s*-?%\}.*?\{%-?\s*enddoc\s*-?%\}/m, '')
src = src.gsub(/\{%-?\s*stylesheet\s*-?%\}.*?\{%-?\s*endstylesheet\s*-?%\}/m, '')

menu = {
  'title' => 'Mode', 'url' => '/collections/mode',
  'links' => [
    { 'title' => 'Damen', 'url' => '/collections/damen', 'links' => [{ 'title' => 'Blusen', 'url' => '/collections/blusen', 'links' => [] }] },
    { 'title' => 'Gürtel', 'url' => '/collections/guertel', 'links' => [] },
    { 'title' => 'Mützen', 'url' => '/collections/muetzen', 'links' => [] }
  ]
}

out = {}
%w[de fr].each do |loc|
  t = Liquid::Template.parse(src, error_mode: :strict)
  out[loc] = t.render('id' => 'm1', 'request' => { 'locale' => { 'iso_code' => loc } }, 'parent_link' => menu)
  raise "Liquid-Fehler (#{loc}): #{t.errors.map(&:to_s).join('; ')}" unless t.errors.empty?
end
puts JSON.generate(out)
