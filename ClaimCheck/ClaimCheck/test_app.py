import json
import unittest
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

from app import Handler, HTTPServer, report, review


class ReviewTests(unittest.TestCase):
    def test_equal(self):
        self.assertIsNone(review({"patient": 100, "insurer": 100})["flag"])

    def test_one_cent_more(self):
        self.assertTrue(review({"patient": 101, "insurer": 100})["flag"])

    def test_one_cent_less(self):
        self.assertIsNone(review({"patient": 99, "insurer": 100})["flag"])

    def test_full_report(self):
        data = report()
        self.assertEqual(len(data["claims"]), 8)
        self.assertEqual([c["id"] for c in data["claims"] if c["flag"]],
                         ["RX-103", "RX-107", "RX-108"])
        self.assertEqual(data["flagged"], 3)
        self.assertEqual(data["patient_paid"], 25023)
        self.assertEqual(data["billed"], 72920)

    def test_fixture_balances(self):
        for row in report()["claims"]:
            self.assertEqual(row["patient"] + row["insurer"], row["billed"])


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/api/claims"
        Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_filtered_json(self):
        with urlopen(self.url + "?plan=B", timeout=3) as response:
            data = json.load(response)
        self.assertEqual(data["flagged"], 2)
        self.assertEqual(len(data["claims"]), 4)
        self.assertEqual({c["plan"] for c in data["claims"]}, {"Birch"})

    def test_invalid_filters(self):
        for query in ("?plan=C", "?plan=A&plan=B", "?other=1"):
            with self.assertRaises(HTTPError) as error:
                urlopen(self.url + query, timeout=3)
            self.assertEqual(error.exception.code, 400)
