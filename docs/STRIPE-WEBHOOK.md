# Stripe-Webhook für den KI-Helfer (gebaut 05.12.2026, inaktiv bis zu deinem Schritt)

**Was es tut:** Stripe meldet jede Abo-Änderung sofort an `https://abannews.com/api/stripe-webhook`. Der Helfer prüft die Signatur, liest das Abo frisch bei Stripe (der Nutzlast wird nicht getraut), aktualisiert Status und Paket und meldet per Telegram genau einmal, wenn ein Abo auf «past_due» oder «canceled» wechselt. Doppelt zugestellte Ereignisse tun nichts (KV-Marke `evt:<id>`, 7 Tage). Das stündliche Nachlesen (`aboPruefen`) bleibt als Reserve.

**Ohne Secret passiert nichts:** Die Funktion antwortet 503, solange `STRIPE_WEBHOOK_SECRET` fehlt.

## Dein Schritt (zwei Minuten, nur du kannst ihn)
1. Stripe → Entwickler → Webhooks → Endpunkt hinzufügen: URL `https://abannews.com/api/stripe-webhook`.
2. Ereignisse wählen: `customer.subscription.created`, `.updated`, `.deleted`, `.paused`, `.resumed`.
3. Das angezeigte Signatur-Geheimnis (`whsec_…`) in Cloudflare Pages → Einstellungen → Umgebungsvariablen als **`STRIPE_WEBHOOK_SECRET`** (verschlüsselt) eintragen und neu deployen lassen.
4. In Stripe «Testereignis senden»: Antwort muss 200 sein (unbekannter Kunde wird bewusst ignoriert, ebenfalls 200).

**Rückweg:** Secret löschen oder den Endpunkt in Stripe ausschalten.

**Tests:** `node functions/_stripe_webhook.test.mjs` (26 Prüfungen, 17 Mutanten von Hand erkannt). Nicht gemessen: eine echte Zustellung von Stripe.
