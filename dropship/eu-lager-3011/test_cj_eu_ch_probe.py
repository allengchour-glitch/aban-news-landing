"""Offline-Tests für die EU-Lagerprobe. Alle Daten synthetisch."""
import copy
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import cj_eu_ch_probe as m


class Probe(unittest.TestCase):
    def setUp(self):
        self.gid = "gid://shopify/ProductVariant/11111111111111"
        self.sku = "CJBHNSNS08222-Army Green"
        self.variant = {"sku": self.sku, "id": self.gid, "availableForSale": True,
                        "price": "51.90", "product": {"status": "ACTIVE", "tags": ["cj-real"],
                        "handle": "probe", "onlineStoreUrl": "https://luxestyle.ch/products/probe",
                        "variants": {"nodes": [{"id": self.gid}]}}}
        self.d = {"productVariant": self.variant, "shop": {"id": "gid://shopify/Shop/94368563585",
                  "primaryDomain": {"host": "luxestyle.ch"}, "currencyCode": "CHF"}}
        self.inv = {"countryCode": "DE", "totalInventory": 21, "cjInventory": 4, "verifiedWarehouse": 1}
        self.v = {"vid": "1000000000000000001", "variantSku": self.sku,
                  "variantSellPrice": 15, "inventories": [self.inv]}
        self.product = {"variants": [self.v]}
        self.line = {"logisticPrice": 9.01, "logisticName": "Test"}
        self.quotes = [self.line]
        self.calls = []

    def cj(self, path, body):
        self.calls.append((path, body))
        return self.product if body is None else self.quotes

    def run_probe(self, land="DE"):
        result = m.pruefe(self.d, self.gid, land, "0.80", self.cj)
        self.assertIs(result["freigabe"], False)
        return result

    def test_routes(self):
        for land in ("DE", "PL", "ES"):
            self.inv["countryCode"] = land
            self.assertEqual(self.run_probe(land)["rest_vor_gebuehren_chf"], "32.69")
            self.assertIn("Army%20Green", self.calls[-2][0])
            self.assertEqual(self.calls[-1], (m.RATE, {"startCountryCode": land,
                "endCountryCode": "CH", "products": [{"vid": self.v["vid"], "quantity": 1}]}))

    def test_loss(self):
        self.variant["price"] = "16.90"
        self.assertIn("Verlust", self.run_probe()["status"])

    def test_no_foreign_stock_or_unconfirmed(self):
        for change in ({"countryCode":"CN"}, {"cjInventory":-1}, {"cjInventory":True},
                       {"cjInventory":22}, {"verifiedWarehouse":2}, {"verifiedWarehouse":None},
                       {"totalInventory":None}, {"cjInventory":None}):
            self.v["inventories"] = [dict(self.inv, **change)]
            with self.assertRaises(m.Unklar):
                self.run_probe()
        for rows in [[],None,[self.inv,self.inv]]:
            self.v["inventories"] = rows
            with self.assertRaises(m.Unklar):
                self.run_probe()
        self.assertFalse(any(body for path,body in self.calls))

    def test_factory_only(self):
        self.inv.update(cjInventory=0, factoryInventory=21)
        self.assertEqual(self.run_probe()["cj_bestand"], 0)
        self.assertEqual(len(self.calls),1)

    def test_hints(self):
        self.v["inventories"] += [dict(self.inv, countryCode="IT"),
          dict(self.inv, countryCode="NL", totalInventory=0), dict(self.inv, countryCode="US")]
        self.assertEqual(self.run_probe()["weitere_eu_hinweise"],["IT"])

    def test_never_first_variant(self):
        for rows in [[dict(self.v, variantSku="other")], [self.v,self.v], [dict(self.v, vid="INVALID")]]:
            self.product["variants"] = rows
            with self.assertRaises(m.Unklar):
                self.run_probe()

    def test_single_pid(self):
        self.product["pid"]="1000000000000000002"
        self.variant["sku"]="CJ-"+self.product["pid"]
        self.run_probe()
        self.product["variants"].append(copy.deepcopy(self.v))
        with self.assertRaises(m.Unklar):
            self.run_probe()
        self.variant["product"]["variants"]["nodes"].append({"id":"another"})
        with self.assertRaises(m.Unklar):
            self.run_probe()

    def test_guards(self):
        for tag in ("rueckhol-0907","nicht-google-bewerben","google-policy-flag","us-netzteil","adult","social-pause"):
            self.variant["product"]["tags"]=["cj-real",tag]
            with self.assertRaises(m.Unklar):
                self.run_probe()
        self.variant["product"]["tags"]=["cj-real"]
        for land in ("CN","CH","GB"):
            with self.assertRaises(m.Unklar):
                self.run_probe(land)
        self.variant["sku"]="fortura-59774"
        with self.assertRaises(m.Unklar):
            self.run_probe()
        self.variant["sku"]=self.sku
        self.d["shop"]["currencyCode"]="USD"
        with self.assertRaises(m.Unklar):
            self.run_probe()
        self.assertFalse(self.calls)

    def test_bad_quotes(self):
        for x in ({"fromCountryCode":"CN"},{"endCountryCode":"US"},{"shippingCountryCode":"DE"},
                  {"currency":"EUR"},{"logisticPrice":0},{"logisticPrice":"NaN"}):
            self.quotes=[dict(self.line,**x)]
            with self.assertRaises(m.Unklar):
                self.run_probe()
        self.quotes=[]
        with self.assertRaises(m.Unklar):
            self.run_probe()

    def test_bad_prices(self):
        for value in (None,"0",-1,"NaN","Infinity",False):
            self.v["variantSellPrice"]=value
            with self.assertRaises(m.Unklar):
                self.run_probe()
        self.v.update(variantSellPrice=15, currency="GBP")
        with self.assertRaises(m.Unklar):
            self.run_probe()

    def test_no_write_no_retry(self):
        with patch.object(m.cj_takt,"takt"), patch.object(m.cj_takt,"frei"), patch.object(
                m.urllib.request,"build_opener") as opener:
            read=m.client("fake")
            with self.assertRaises(m.Unklar):
                read("/any-other-endpoint",{})
            opener.assert_not_called()
            opener.return_value.open.side_effect=HTTPError("https://example.invalid",429,"",None,None)
            with self.assertRaisesRegex(m.Unklar,"429"):
                read(m.DETAIL+"?pid=1",None)
            opener.return_value.open.assert_called_once()


if __name__=="__main__":
    unittest.main()
