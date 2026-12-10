from html.parser import HTMLParser

from luxestyle_growth.vorlagen import render


class Elemente(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.nav_targets = []
        self.extern = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            assert values["id"] not in self.ids
            self.ids.add(values["id"])
        if tag == "a" and values.get("href", "").startswith("#"):
            self.nav_targets.append(values["href"][1:])
        if tag in {"script", "img", "link", "iframe"} and ("src" in values or "href" in values):
            self.extern.append(values)


def test_client_complete_and_escaped():
    view = {
        "title": "Woche 49",
        "period": "1.–7. Dezember",
        "source": "<fremdes-element>",
        "metrics": [
            {"label": "Opt-in-Rate", "value": "unbekannt", "target": "2 %", "color": "grau"}
        ],
        "score": "3 von 5 Zielen messbar",
        "funnel": [{"label": "Wiederkauf", "value": "3", "rate": "20 %"}],
        "funnel_note": "Teilmenge",
        "channels": [
            {
                "name": "Direkt",
                "revenue": "CHF 54.00",
                "cost": "unbekannt",
                "cac": "unbekannt",
                "roas": "unbekannt",
            }
        ],
        "feeds": [],
        "top_content": [{"path": "/products/velotasche", "views": 12}],
        "social": "Kalender bereit",
        "email": "10 Vorlagen",
        "experiments": [],
        "tasks": [
            {
                "title": "Feed prüfen",
                "reason": "GTIN fehlt",
                "command": "luxestyle-growth feeds validieren",
            }
        ],
    }
    html = render("bericht/index.html", view=view)
    doc = Elemente()
    doc.feed(html)
    assert doc.nav_targets and set(doc.nav_targets) <= doc.ids and not doc.extern
    assert '<html lang="de-CH">' in html and 'name="viewport"' in html
    assert 'data-theme="dunkel"' in html and "light dark" in html
    assert "<fremdes-element>" not in html and "&lt;fremdes-element&gt;" in html
    assert "CHF 54.00" in html and "/products/velotasche" in html
    assert "GTIN fehlt" in html and "luxestyle-growth feeds validieren" in html
    assert "Feed-Status unbekannt" in html and "keine Experimente erfasst" in html
