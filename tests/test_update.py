"""The monthly job without the network: python3 -m unittest discover -s tests"""
import csv
import datetime
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import update  # noqa: E402


class Months(unittest.TestCase):
    def test_next_month(self):
        self.assertEqual(update.next_month("2026-12"), "2027-01")
        self.assertEqual(update.next_month("2027-01"), "2027-02")

    def test_a_missing_month_is_late_from_the_3rd(self):
        self.assertFalse(update.is_late("2026-12", datetime.date(2027, 1, 2)))
        self.assertTrue(update.is_late("2026-12", datetime.date(2027, 1, 3)))
        self.assertFalse(update.is_late("2027-01", datetime.date(2027, 1, 3)))
        self.assertFalse(update.is_late("2026-12", datetime.date(2026, 12, 29)))


class Promises(unittest.TestCase):
    def test_no_promise_the_table_does_not_keep(self):
        """An archived copy or a second outlet is promised for every month only when every row has one."""
        with open(os.path.join(ROOT, "data", "prices.csv"), newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        card = os.path.join(".github", "editions", "uae-fuel-prices", "card.md")
        for column, words in (("archive_url", "archived copy"), ("check_url", "second (?:source|outlet)")):
            if all(r[column] for r in rows):
                continue
            for name in ("README.md", "llms.txt", "CITATION.cff", ".zenodo.json", card):
                with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                    text = re.sub(r"\s+", " ", f.read())
                found = re.search("[^.]*%s (?:for|of) every month[^.]*" % words, text)
                self.assertIsNone(found, "%s: %s" % (name, found and found.group(0)))


if __name__ == "__main__":
    unittest.main()
