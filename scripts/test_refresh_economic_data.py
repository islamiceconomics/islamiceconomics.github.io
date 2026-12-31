"""Network-free safety checks for the published economic-data refresh."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import refresh_economic_data as refresh


class RefreshTests(unittest.TestCase):
    def wdi_payloads(self, values):
        code = "NY.GDP.MKTP.CD"
        definition = {"id": code, "name": "GDP (current US$)", "source": {"id": "2"}, "sourceNote": "Test definition"}
        metadata = [{"pages": 1, "total": 1}, [definition]]
        rows = [{"countryiso3code": "AAA", "country": {"value": "Example"}, "indicator": {"id": code}, "date": str(year), "value": value} for year, value in values.items()]
        return metadata, [{"pages": 1, "total": len(rows), "sourceid": "2", "lastupdated": "2026-07-13"}, rows]

    def test_wdi_units_and_missing_period_not_filled(self):
        with patch.object(refresh, "fetch_json", side_effect=self.wdi_payloads({2024: 12_500_000_000, 2025: None})):
            _, data = refresh.refresh_wdi_series("gdp", {"example": "AAA"}, 2024, 2025, 1, 0)
        indicator = data["example"]["indicator"]
        self.assertEqual(indicator["value"], 12.5)
        self.assertEqual(indicator["period"], "2024")
        self.assertEqual(len(indicator["observations"]), 1)
        self.assertEqual(indicator["seriesCode"], "NY.GDP.MKTP.CD")

    def test_empty_series_stays_missing(self):
        with patch.object(refresh, "fetch_json", side_effect=self.wdi_payloads({2024: None, 2025: None})):
            _, data = refresh.refresh_wdi_series("gdp", {"example": "AAA"}, 2024, 2025, 1, 0)
        indicator = data["example"]["indicator"]
        self.assertIsNone(indicator["value"])
        self.assertIsNone(indicator["period"])
        self.assertEqual(indicator["status"], "missing")

    def test_source_flagged_forecast_is_not_an_observation(self):
        payloads = self.wdi_payloads({2024: 12_500_000_000, 2025: 13_000_000_000})
        payloads[1][1][1]["obs_status"] = "F"
        with patch.object(refresh, "fetch_json", side_effect=payloads):
            _, data = refresh.refresh_wdi_series("gdp", {"example": "AAA"}, 2024, 2025, 1, 0)
        indicator = data["example"]["indicator"]
        self.assertEqual(indicator["period"], "2024")
        self.assertEqual(len(indicator["observations"]), 1)

    def test_invalid_numbers_are_rejected(self):
        for value in [float("nan"), float("inf"), True, "3.0"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                refresh.check_number(value)
        with self.assertRaises(ValueError):
            refresh.check_number(105, 0, 100)

    def test_incomplete_response_rejected(self):
        for values in ({2025: 10}, {2023: 10}, {2023: 10, 2025: 10}):
            with self.subTest(values=values), patch.object(refresh, "fetch_json", side_effect=self.wdi_payloads(values)):
                with self.assertRaisesRegex(ValueError, "Incomplete year coverage"):
                    refresh.refresh_wdi_series("gdp", {"example": "AAA"}, 2023, 2025, 1, 0)

    def test_year_just_completed_may_not_be_open_at_the_source_yet(self):
        with patch.object(refresh, "fetch_json", side_effect=self.wdi_payloads({2024: 10_000_000_000, 2025: 12_500_000_000})):
            _, data = refresh.refresh_wdi_series("gdp", {"example": "AAA"}, 2024, 2026, 1, 0)
        indicator = data["example"]["indicator"]
        self.assertEqual(indicator["period"], "2025")
        self.assertEqual(indicator["value"], 12.5)

    def test_failed_refresh_does_not_replace_good_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "observations.json"
            original = {"verified": "previous snapshot"}
            refresh.atomic_json(output, original)
            args = SimpleNamespace(start_year=2024, end_year=2025, timeout=1, retries=0, output=output)
            with patch.object(refresh, "refresh_wdi_series", side_effect=RuntimeError("network unavailable")):
                with self.assertRaisesRegex(RuntimeError, "output not changed"):
                    refresh.refresh_wdi(args, {"example": "AAA"}, "2026-08-30T00:00:00Z")
            self.assertEqual(json.loads(output.read_text()), original)

    def test_july_override_has_point_source_without_changing_historical_vintage(self):
        metadata = {code: {
            "dataset": "WEO", "unit": unit, "source": "World Economic Outlook (April 2026)",
            "label": key, "description": "Test definition", "last-modified": "2026-04-08",
        } for key, (code, unit) in refresh.IMF_SERIES.items()}

        def response(url, *_):
            if url.endswith("/indicators"):
                return {"indicators": metadata}
            code = url.rsplit("/", 1)[-1]
            return {"values": {code: {"SAU": {"2025": 4.6, "2026": 3.1, "2027": 4.5}}}}

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "outlook.json"
            args = SimpleNamespace(start_year=2025, timeout=1, retries=0, outlook_output=output)
            with patch.object(refresh, "fetch_json", side_effect=response), contextlib.redirect_stdout(io.StringIO()):
                refresh.refresh_imf(args, {"saudi-arabia": "SAU"}, "2026-08-30T00:00:00Z")
            data = json.loads(output.read_text())
        growth = data["countries"]["saudi-arabia"]["indicators"]["gdpGrowth"]
        self.assertEqual(growth["period"], "2025")
        self.assertEqual(growth["status"], "historical_or_estimate")
        self.assertEqual(growth["vintage"], "World Economic Outlook (April 2026)")
        self.assertEqual(growth["observations"][1]["value"], 1.7)
        self.assertEqual(growth["projections"][0]["value"], 1.7)
        self.assertEqual(growth["projections"][0]["vintage"], "World Economic Outlook Update (July 2026)")
        self.assertEqual(growth["projections"][1]["value"], 5.5)
        self.assertTrue(growth["projections"][0]["sourceUrl"].startswith("https://www.imf.org/"))


if __name__ == "__main__":
    unittest.main()
