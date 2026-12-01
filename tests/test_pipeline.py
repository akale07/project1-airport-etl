import unittest
import tempfile
from pathlib import Path
from pipeline import extract, transform, load


class TestPipeline(unittest.TestCase):

    def setUp(self):
        self.countries = [
            {"code": "US", "name": "United States"},
            {"code": "CA", "name": "Canada"}
        ]

        self.airports = [
            {"ident": "A1", "iso_country": "US", "type": "large_airport"},
            {"ident": "A2", "iso_country": "US", "type": "medium_airport"},
            {"ident": "A3", "iso_country": "CA", "type": "large_airport"},
            {"ident": "A4", "iso_country": "CA", "type": "small_airport"}
        ]

    def test_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            path.write_text(
                "ident,iso_country,type\nA1,US,large_airport\n",
                encoding="utf-8"
            )

            records = extract(path)

            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["ident"], "A1")
            self.assertEqual(records[0]["iso_country"], "US")
            self.assertEqual(records[0]["type"], "large_airport")

    def test_transformation(self):
        airports = self.airports + [self.airports[0]]
        summary, metrics = transform(airports, self.countries)

        expected = [
            {"country_code": "CA", "country_name": "Canada", "airport_count": 1},
            {"country_code": "US", "country_name": "United States", "airport_count": 2}
        ]

        self.assertEqual(summary, expected)
        self.assertEqual(metrics["duplicates_removed"], 1)
        self.assertEqual(metrics["records_filtered"], 1)

    def test_invalid_data(self):
        airports = [
            {"ident": "", "iso_country": "US", "type": "large_airport"},
            {"ident": "A5", "iso_country": "XX", "type": "medium_airport"}
        ]

        summary, metrics = transform(airports, self.countries)

        self.assertEqual(summary, [])
        self.assertEqual(metrics["records_rejected"], 2)

    def test_loading(self):
        records = [
            {"country_code": "US", "country_name": "United States", "airport_count": 2}
        ]

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.csv"
            load(records, path)

            self.assertTrue(path.exists())
            saved = extract(path)

            self.assertEqual(saved, [
                {"country_code": "US", "country_name": "United States", "airport_count": "2"}
            ])

    def test_complete_pipeline(self):
        airports = extract("data/airports_sample.csv")
        countries = extract("data/countries.csv")
        summary, metrics = transform(airports, countries)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "airport_counts.csv"
            load(summary, path)
            saved = extract(path)

            self.assertEqual(metrics["records_read"], 500)
            self.assertEqual(metrics["records_filtered"], 100)
            self.assertEqual(metrics["records_rejected"], 0)
            self.assertEqual(len(saved), 57)
            self.assertEqual(
                sum(int(row["airport_count"]) for row in saved),
                400
            )


if __name__ == "__main__":
    unittest.main()
