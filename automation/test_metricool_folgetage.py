"""Offline-Gegenproben mit fiktiven Kanalzuständen, ohne Zugangsdaten."""
import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from unittest.mock import patch

if __package__:
    from . import metricool_planer_wache as w
else:
    import metricool_planer_wache as w


def post(tag, netze=w.KANAELE):
    return {"id": str(tag), "draft": False, "autoPublish": True,
            "publicationDate": {"dateTime": f"{tag}T20:00:00", "timezone": "Europe/Zurich"},
            "providers": [{"network": n, "status": "PENDING"} for n in netze],
            "instagramData": {"autoPublish": True}, "tiktokData": {"autoPublish": True}}


class Folgetage(unittest.TestCase):
    jetzt = datetime(2026, 12, 12, 14, 30, tzinfo=w.TZ)

    def setUp(self):
        self.posts = [post(t) for t in sorted(w.folgetage(self.jetzt))]

    def befund(self, posts):
        with patch.object(w, "_mw", None):
            return w.bewerten(posts, self.jetzt)

    def test_leer_und_nur_heute(self):
        for posts in ([], [post("2026-12-12")], [post("2026-12-20")]):
            b = self.befund(posts)
            self.assertEqual([e["anzahl"] for e in b["OHNE_BELEG"]], [7]*6)
            self.assertNotIn("PLANER: ok", w.zeile(b, len(posts)))

    def test_sieben_tage_inklusive_letztem_abend(self):
        self.assertEqual(self.posts[-1]["id"], "2026-12-19")
        self.assertIn("PLANER: ok", w.zeile(self.befund(self.posts), 7))

    def test_kein_ersatz_durch_zweiten_post_am_selben_tag(self):
        self.posts[2]["providers"][1]["status"] = "ERROR"
        b = self.befund(self.posts + [dict(post("2026-12-14", ["facebook"]), id="zweiter-post")])
        self.assertEqual(b["OHNE_BELEG"], [{"netz": "facebook", "tage": "2026-12-15", "anzahl": 1}])

    def test_entwuerfe_fehler_und_publizierte(self):
        for status in ("PUBLISHED", "FAILED", "CANCELLED", "", None):
            p = post("2026-12-13", ["instagram"])
            p["providers"][0]["status"] = status
            self.assertFalse(list(w.belegte_termine([p], self.jetzt)))
        alt = post("2026-12-11")
        self.assertFalse(list(w.belegte_termine([alt], self.jetzt)))

    def test_pflichtflags(self):
        for feld, wert in [("draft", True), ("draft", 0), ("draft", None),
                           ("autoPublish", False), ("autoPublish", 1), ("autoPublish", None)]:
            p = post("2026-12-13")
            if wert is None:
                del p[feld]
            else:
                p[feld] = wert
            self.assertFalse(list(w.belegte_termine([p], self.jetzt)))

    def test_kanalflags_einzeln(self):
        p = self.posts[0]
        del p["instagramData"]
        p["tiktokData"] = {}
        p["facebookData"] = {"autoPublish": False}
        p["providers"][3]["autoPublish"] = False
        p["providers"][4]["status"] = "SCHEDULED"
        self.assertEqual(next(w.belegte_termine([p], self.jetzt))[1], {"youtube", "threads"})

    def test_stundenwechsel(self):
        for tag, stunden in [("2026-03-26", 167), ("2026-10-22", 169)]:
            basis = datetime.fromisoformat(tag).replace(tzinfo=w.TZ)
            tage = w.folgetage(basis)
            start = datetime.combine(min(tage), datetime.min.time(), w.TZ)
            ende = datetime.combine(max(tage) + timedelta(days=1), datetime.min.time(), w.TZ)
            self.assertEqual((ende.timestamp()-start.timestamp()) / 3600, stunden)
        for tag in ("2026-03-29", "2026-10-25"):
            p = post(tag)
            p["publicationDate"]["dateTime"] = tag + "T02:30:00"
            self.assertIsNone(w.prueftermin(p))
        p["publicationDate"]["dateTime"] += "+01:00"
        self.assertEqual(w.prueftermin(p).fold, 1)

    def test_utc_datum_und_fehlende_zone(self):
        p = post("2026-12-12")
        p["publicationDate"] = {"dateTime": "2026-12-12T23:05:00", "timezone": "UTC"}
        self.assertEqual(str(w.prueftermin(p).date()), "2026-12-13")
        del p["publicationDate"]["timezone"]
        self.assertIsNone(w.prueftermin(p))
        p["publicationDate"]["dateTime"] += "Z"
        self.assertEqual(str(w.prueftermin(p).date()), "2026-12-13")

    def test_fehlende_identitaet_oder_uhrzeit(self):
        p = self.posts[0]
        p.pop("id")
        self.assertFalse(list(w.belegte_termine([p], self.jetzt)))
        p["uuid"] = "beispiel"
        self.assertTrue(list(w.belegte_termine([p], self.jetzt)))
        p["publicationDate"]["dateTime"] = "2026-12-13"
        self.assertFalse(list(w.belegte_termine([p], self.jetzt)))

    def test_uuid_bleibt_ein_termin(self):
        a = dict(self.posts[0], uuid="unveraendert")
        b = dict(a, id=222)
        self.assertEqual(len(list(w.belegte_termine([a, b], self.jetzt))), 1)
        b["publicationDate"] = self.posts[1]["publicationDate"]
        with self.assertRaises(ValueError):
            list(w.belegte_termine([a, b], self.jetzt))

    def test_frueheste_luecke(self):
        self.posts[4]["providers"][0]["status"] = "ERROR"
        self.posts[1]["providers"][3]["status"] = "ERROR"
        self.assertIn("zuerst 2026-12-14", w.zeile(self.befund(self.posts), 7))

    def test_ausfall_bleibt_unbekannt(self):
        ausgabe = io.StringIO()
        with patch.object(w, "token", return_value="test"), patch.object(w, "holen", return_value={"error": 429}), \
                patch("sys.argv", ["test"]), redirect_stdout(ausgabe):
            w.main()
        self.assertIn("unklar", ausgabe.getvalue())
        self.assertNotIn("0 geplant", ausgabe.getvalue())


if __name__ == "__main__":
    unittest.main()
