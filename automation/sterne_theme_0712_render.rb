# sterne_theme_0712_render.rb — rendert zwei Liquid-Schnipsel mit Attrappen (Ruby-Liquid 5.14); liest ein JSON von stdin, druckt JSON. 07.12.2026.
#
# Zweck (Beweis vor und nach dem Schreiben, automation/sterne_theme_0712.py):
#   modus "hinweis": der Block `luxe_review_empty` (custom_liquid der drei Produktvorlagen) vor und nach dem Herkunftshinweis, für Deutsch und Französisch und für
#                    «keine Bewertungen» (nil und 0) und «6 Bewertungen». Bei keiner Bewertung muss die Ausgabe BYTE FÜR BYTE die alte sein (97 % der Produkte).
#   modus "jsonld":  das Bewertungs-Stück aus sections/product-information.liquid (aggregateRating im Product-JSON-LD) vor und nach «if false and».
# Die Shopify-eigenen Filter json / asset_url / t kennt Standard-Liquid nicht; sie sind unten als Attrappen eingehängt, `render` bekommt ein Dateisystem, das jedes Snippet als
# kurzes JSON liefert. Eingabe: {"modus": "hinweis"|"jsonld", "alt": "...", "neu": "..."}; Ausgabe: {"<fall>": {"alt": "...", "neu": "..."}, ...}.
require 'liquid'
require 'json'

module LxAttrappen
  def json(x)
    JSON.generate(x)
  end

  def asset_url(x)
    "/assets/#{x}"
  end

  def t(x)
    x.to_s
  end
end
Liquid::Template.register_filter(LxAttrappen)

class LxDateien < Liquid::BlankFileSystem
  def read_template_file(name)
    "{\"snippet\":\"#{name}\"}"
  end
end
Liquid::Template.file_system = LxDateien.new

eingabe = JSON.parse(STDIN.read)
modus = eingabe.fetch('modus')

def rendere(quelle, variablen)
  t = Liquid::Template.parse(quelle, error_mode: :strict)
  aus = t.render(variablen)
  raise "Liquid-Fehler: #{t.errors.map(&:to_s).join('; ')}" unless t.errors.empty?
  aus
end

def produkt(anzahl)
  mf = anzahl.nil? ? {} : { 'reviews' => { 'rating_count' => { 'value' => anzahl }, 'rating' => { 'value' => { 'rating' => 5.0, 'scale_max' => 5.0, 'scale_min' => 1.0 } } } }
  { 'id' => 15450836566401, 'metafields' => mf }
end

erg = {}
if modus == 'hinweis'
  [['de', nil], ['de', 0], ['de', 6], ['fr', nil], ['fr', 0], ['fr', 6]].each do |loc, n|
    v = { 'closest' => { 'product' => produkt(n) }, 'request' => { 'locale' => { 'iso_code' => loc } } }
    erg["#{loc}-#{n.nil? ? 'nil' : n}"] = { 'alt' => rendere(eingabe['alt'], v), 'neu' => rendere(eingabe['neu'], v) }
  end
elsif modus == 'jsonld'
  sd = '{"@context":"http://schema.org/","@type":"ProductGroup","name":"X","hasVariant":[{"@id":"/products/x?variant=1#variant","@type":"Product","name":"X - A","offers":{"@type":"Offer"}}]}'
  [0, 6].each do |n|
    v = { 'luxe_sd' => sd, 'closest' => { 'product' => produkt(n) } }
    erg["anzahl-#{n}"] = { 'alt' => rendere(eingabe['alt'], v), 'neu' => rendere(eingabe['neu'], v) }
  end
else
  raise "unbekannter Modus #{modus}"
end
puts JSON.generate(erg)
