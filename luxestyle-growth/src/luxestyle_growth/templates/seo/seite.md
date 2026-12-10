---
status: entwurf
typ: {{ kind }}
meta_titel: {{ meta_title|quoted }}
meta_beschreibung: {{ description|quoted }}
datenstand: "{{ as_of }}"
beispieldaten: {{ "true" if is_fixture else "false" }}
---

# {{ title|md }}

{{ intro|md }}

{% if kind == "vergleich" %}
| Ausführung | Preis | Lieferung |
|---|---|---|
{% for item in items %}
| [{{ item.name|md }}]({{ item.url }}) | CHF {{ item.price }} | {{ item.shipping }} |
{% endfor %}
{% else %}
{% for item in items %}
## [{{ item.name|md }}]({{ item.url }})

{% if item.detail and kind in ("kollektion", "kaufberater") %}
{{ item.detail|md }}

{% endif %}
Diese Ausführung kostet CHF {{ item.price }}. Lieferung gemäss Shopangabe: {{ item.shipping }}.
{% if kind != "faq" %}

{{ item.returns }}
{% endif %}

{% endfor %}
{% endif %}
{% for question, answer in faqs %}
### {{ question|md }}

{{ answer|md }}

{% endfor %}
