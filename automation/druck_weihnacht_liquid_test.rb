# druck_weihnacht_liquid_test.rb — Offline-Test der Druck-Variante des Weihnachtshinweises (Marke LX-DRUCK-WEIHNACHT-0612, 06.12.2026). Schreibt NIE nach Shopify.
# Nutzt die Ruby-Gem «liquid» (Shopifys eigene Liquid-Implementierung; falls nötig: gem install liquid --no-document) und setzt die Uhr per Time.now-Ersatz.
#   ruby automation/druck_weihnacht_liquid_test.rb ALT.liquid NEU.liquid
# ALT.liquid = vollständige Einstellung custom_liquid des Blocks lux_anlass_hinweis VOR dem Einbau, NEU.liquid = danach (beide inkl. FR-Hülle LX-FR-ANLASS-0312).
# Prüft (1) Regression: für alle Nicht-Druck-Fälle ist die Ausgabe Byte für Byte die alte (Deutsch und Französisch, 8 Zeitpunkte), (2) die neuen Druck-Fälle samt 12-Uhr-Grenze, Wochenende,
# Druck-Profil und Fenster, (3) Mutationsprobe: sechs absichtlich kaputte Fassungen MÜSSEN auffallen. Exit 0 = alles grün, sonst 1.
require 'liquid'
ENV['TZ'] = 'Europe/Zurich'
Encoding.default_external = Encoding::UTF_8
class << Time
  alias_method :__orig_now, :now
  def now; $FAKE_NOW || __orig_now; end
end

abort 'Aufruf: ruby druck_weihnacht_liquid_test.rb ALT.liquid NEU.liquid' unless ARGV.size == 2
ALT_SRC = File.read(ARGV[0], encoding: 'UTF-8')
NEU_SRC = File.read(ARGV[1], encoding: 'UTF-8')

MODUS = {}
def parse(src, name)
  MODUS[name] = :strict
  Liquid::Template.parse(src, error_mode: :strict)
rescue Liquid::SyntaxError
  MODUS[name] = :lax
  Liquid::Template.parse(src, error_mode: :lax)
end

def eintrag(tag, link, text)
  { 'tag' => tag, 'anlass' => 'Weihnachten', 'datum' => '20261224', 'datum_text' => 'Do, 24. Dez.', 'ab' => '20261126', 'kipptag' => '20261209', 'schnell_bis' => '20261215',
    'schnell_bis_text' => 'Di, 15. Dez.', 'link' => link, 'link_text' => text, 'mit_datum' => false }
end
META = { 'stand' => '2026-12-05', 'hinweise' => [
  eintrag('weihnachten', '/collections/spielzeug-ch-lager', 'Spielzeug ab Schweizer Lager'),
  eintrag('geschenkwelt-sie', '/collections/blitzversand-highlights', 'Taschen & Halsketten ab Schweizer Lager'),
  eintrag('geschenkwelt-alle', '/collections/blitzversand-highlights', 'Taschen & Halsketten ab Schweizer Lager')
] }

def t(y, m, d, h = 10, mi = 0)
  Time.new(y, m, d, h, mi, 0)
end

def render(tpl, tags:, now:, locale: 'de', gift: false, druck_ids: ',999,', id: 111)
  $FAKE_NOW = now
  ctx = { 'closest' => { 'product' => { 'tags' => tags, 'id' => id, 'gift_card?' => gift } },
          'shop' => { 'metafields' => { 'luxe' => { 'anlass_hinweis' => { 'value' => META }, 'druck_profil_ids' => { 'value' => druck_ids } } } },
          'request' => { 'locale' => { 'iso_code' => locale } } }
  out = tpl.render(ctx)
  warn "Liquid-Fehler: #{tpl.errors.map(&:message).join('; ')}" unless tpl.errors.empty?
  out
ensure
  $FAKE_NOW = nil
end

def klasse(out)
  return :leer unless out.include?('lux-anlass-hinweis')
  return :erst if out.include?('Kommt erst nach') || out.include?('Arrive seulement')
  return :nicht if out.include?('nicht garantiert') || out.include?('non garantie')
  :andere
end

ZEITEN = {
  'So 06.12. 23:30' => t(2026, 12, 6, 23, 30), 'Do 10.12. 11:00' => t(2026, 12, 10, 11), 'Do 10.12. 12:30' => t(2026, 12, 10, 12, 30), 'Fr 11.12. 11:00' => t(2026, 12, 11, 11),
  'Mi 16.12. 09:00' => t(2026, 12, 16, 9), 'Do 24.12. 10:00' => t(2026, 12, 24, 10), 'Fr 25.12. 10:00' => t(2026, 12, 25, 10), 'Fr 20.11. 10:00' => t(2026, 11, 20, 10)
}
NICHT_DRUCK = {
  'Direktversand' => ['weihnachten', 'geschenkwelt-sie'], 'Fortura' => ['weihnachten', 'fortura', 'ch-lager', 'profil-ch-lager'], 'ohne Tags' => [],
  'Druck+profil-ch-lager' => ['selbst-gestalten', 'profil-ch-lager'], 'Druck+fortura' => ['printful_personalized_product', 'fortura'],
  'Druck+EU-Lager' => ['selbst-gestalten', 'eu-lager-de-geprueft'], 'Druck+blitzversand' => ['prodigi_personalized_product', 'blitzversand']
}
DRUCK = ['selbst-gestalten', 'printful_personalized_product']
# [Name, Zeit, druck_profil_ids, erwartet]
DRUCK_FAELLE = [
  ['So 06.12. 23:30 (Allgemein 10–20)', ZEITEN['So 06.12. 23:30'], ',999,', :nicht],
  ['Do 10.12. 11:00 (frühestens 24.12.)', ZEITEN['Do 10.12. 11:00'], ',999,', :nicht],
  ['Do 10.12. 12:30 (nach 12 Uhr, frühestens 28.12.)', ZEITEN['Do 10.12. 12:30'], ',999,', :erst],
  ['Fr 11.12. 11:00', ZEITEN['Fr 11.12. 11:00'], ',999,', :erst],
  ['Sa 12.12. 10:00 (Wochenende)', t(2026, 12, 12, 10), ',999,', :erst],
  ['Fr 11.12. 11:00 im Druck-Profil (6–13)', ZEITEN['Fr 11.12. 11:00'], ',111,', :nicht],
  ['Mi 16.12. 09:00 im Druck-Profil', ZEITEN['Mi 16.12. 09:00'], ',111,', :erst],
  ['Do 24.12. 10:00', ZEITEN['Do 24.12. 10:00'], ',999,', :erst],
  ['Fr 25.12. 10:00 (Fenster zu)', ZEITEN['Fr 25.12. 10:00'], ',999,', :leer],
  ['Fr 20.11. 10:00 (Fenster noch nicht offen)', ZEITEN['Fr 20.11. 10:00'], ',999,', :leer]
]

def lauf(alt, neu)
  f = []
  chk = ->(n, ok) { f << n unless ok }
  NICHT_DRUCK.each do |tn, tags|
    ZEITEN.each do |dn, d|
      %w[de fr].each do |loc|
        chk.("unverändert: #{tn} / #{dn} / #{loc}", render(alt, tags: tags, now: d, locale: loc) == render(neu, tags: tags, now: d, locale: loc))
      end
    end
  end
  ZEITEN.each do |dn, d|
    chk.("Geschenkkarte unverändert / #{dn}", render(alt, tags: DRUCK, now: d, gift: true) == render(neu, tags: DRUCK, now: d, gift: true))
  end
  DRUCK_FAELLE.each do |name, d, ids, soll|
    de = render(neu, tags: DRUCK, now: d, druck_ids: ids)
    fr = render(neu, tags: DRUCK, now: d, druck_ids: ids, locale: 'fr')
    chk.("Klasse DE #{name}: #{klasse(de)} statt #{soll}", klasse(de) == soll)
    chk.("Klasse FR #{name}: #{klasse(fr)} statt #{soll}", klasse(fr) == soll)
    chk.("kein «Asien» DE #{name}", !de.include?('Asien') && !de.include?('Asie'))
    chk.("kein «Asie» FR #{name}", !fr.include?('Asie'))
    next if soll == :leer
    if soll == :nicht
      chk.("DE-Text nicht garantiert #{name}", de.include?('Lieferung vor Weihnachten (Do, 24. Dez.) nicht garantiert</strong> &ndash; Druck auf Bestellung.'))
      chk.("FR-Text non garantie #{name}", fr.include?('Livraison avant Noël (jeu. 24 déc.) non garantie</strong> &ndash; impression à la commande.'))
    else
      chk.("DE-Text Kommt erst nach #{name}", de.include?('Kommt erst nach Weihnachten (Do, 24. Dez.) an</strong> &ndash; Druck auf Bestellung.'))
      chk.("FR-Text Arrive seulement #{name}", fr.include?('Arrive seulement après Noël (jeu. 24 déc.)</strong> &ndash; impression à la commande.'))
    end
    chk.("Geschenkkarte-Link DE #{name}", de.include?('href="/products/luxestyle-gutschein"') && de.include?('Oder die Geschenkkarte'))
    chk.("Geschenkkarte-Link FR /fr #{name}", fr.include?('href="/fr/products/luxestyle-gutschein"') && fr.include?('Ou la carte cadeau'))
    chk.("kein deutscher Rest in FR #{name}", %w[nicht\ garantiert Druck\ auf\ Bestellung Kommt\ erst Lieferung\ vor].none? { |w| fr.include?(w) })
  end
  f
end

alt = parse(ALT_SRC, :alt)
neu = parse(NEU_SRC, :neu)
puts "Liquid #{Liquid::VERSION} · Modus alt=#{MODUS[:alt]} neu=#{MODUS[:neu]}"
fehler = lauf(alt, neu)
anzahl = NICHT_DRUCK.size * ZEITEN.size * 2 + ZEITEN.size + DRUCK_FAELLE.size * 10

MUTANTEN = {
  'M1 Hinweis erscheint nie (sp > hd gekippt)' => ['lx_dk_sp > lx_hd', 'lx_dk_sp < lx_hd'],
  'M2 «Kommt erst nach» und «nicht garantiert» vertauscht' => ['lx_dk_fr > lx_hd', 'lx_dk_fr < lx_hd'],
  'M3 Druck+profil-ch-lager nicht mehr ausgeschlossen' => [" or lx_pt contains 'profil-ch-lager' or lx_pt contains 'eu-lager-de-geprueft' -%}\n{%- assign lx_heute", " or lx_pt contains 'eu-lager-de-geprueft' -%}\n{%- assign lx_heute"],
  'M4 12-Uhr-Grenze verschoben' => ['lx_dk_h >= 12', 'lx_dk_h >= 13'],
  'M5 Druck-Profil rechnet mit 9 statt 6 Werktagen' => ['assign lx_dk_min = 6', 'assign lx_dk_min = 9'],
  'M6 Französisch fehlt («non garantie» → «nicht garantiert»)' => ['non garantie', 'nicht garantiert']
}
lebend = []
MUTANTEN.each do |name, (von, nach)|
  abort "Mutante «#{name}»: Suchtext nicht in NEU — Test veraltet" unless NEU_SRC.include?(von)
  mut = parse(NEU_SRC.sub(von, nach), :mut)
  lebend << name if lauf(alt, mut).empty?
end

if fehler.empty? && lebend.empty?
  puts "DRUCK-WEIHNACHT-LIQUID-TEST: OK (#{anzahl} Prüfungen, #{MUTANTEN.size}/#{MUTANTEN.size} Mutanten erkannt)"
  exit 0
end
puts "FEHLER (#{fehler.size}):\n  " + fehler.first(25).join("\n  ") unless fehler.empty?
puts "LEBENDE MUTANTEN (Test zu schwach): #{lebend.join(' | ')}" unless lebend.empty?
exit 1
