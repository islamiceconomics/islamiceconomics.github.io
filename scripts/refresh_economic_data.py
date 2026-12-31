#!/usr/bin/env python3
"""Refresh sourced economic observations; never publish invented or filled values.

World Bank API documentation:
https://datahelpdesk.worldbank.org/knowledgebase/articles/889392
IMF DataMapper API documentation:
https://www.imf.org/external/datamapper/api/

This command uses Python's standard library and curl for the IMF endpoint. Each output is replaced atomically
only after every required request and validation for that output succeeds. Empty
source observations remain missing; there is no interpolation or forecast backfill.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
WB_BASE = "https://api.worldbank.org/v2"
IMF_BASE = "https://www.imf.org/external/datamapper/api/v1"
WB_SOURCE = {
    "name": "World Bank, World Development Indicators",
    "url": "https://databank.worldbank.org/source/world-development-indicators",
    "id": "2",
}
# Key: (WDI code, display unit, unit divisor, lower bound, upper bound).
SERIES = {
    "gdp": ("NY.GDP.MKTP.CD", "USD billions (current prices)", 1e9, 0, None),
    "gdpGrowth": ("NY.GDP.MKTP.KD.ZG", "% annual real growth", 1, -100, None),
    "inflation": ("FP.CPI.TOTL.ZG", "% annual CPI change", 1, -100, None),
    "population": ("SP.POP.TOTL", "millions of people", 1e6, 0, None),
    "unemployment": ("SL.UEM.TOTL.ZS", "% of labor force (modeled ILO estimate)", 1, 0, 100),
    "currentAccount": ("BN.CAB.XOKA.GD.ZS", "% of GDP", 1, None, None),
    "fdi": ("BX.KLT.DINV.WD.GD.ZS", "% of GDP (net inflows)", 1, None, None),
    "reserves": ("FI.RES.TOTL.CD", "USD billions (including gold)", 1e9, 0, None),
    "exchangeRate": ("PA.NUS.FCRF", "local currency per USD (annual average)", 1, 0, None),
    "agriculture": ("NV.AGR.TOTL.ZS", "% of GDP", 1, 0, 100),
    "industry": ("NV.IND.TOTL.ZS", "% of GDP", 1, 0, 100),
    "services": ("NV.SRV.TOTL.ZS", "% of GDP", 1, 0, 100),
    "tradeOpenness": ("NE.TRD.GNFS.ZS", "% of GDP (exports plus imports)", 1, 0, None),
}
IMF_SERIES = {
    "gdpGrowth": ("NGDP_RPCH", "Annual percent change"),
    "inflation": ("PCPIPCH", "Annual percent change"),
    "debtToGdp": ("GGXWDG_NGDP", "Percent of GDP"),
    "fiscalBalance": ("GGXCNL_NGDP", "Percent of GDP"),
}
# Reviewed against the selected-economies annex of the official July WEO Update.
# These override growth PROJECTIONS only, and only while DataMapper serves April
# 2026. Do not carry these fixed-vintage observations into a later WEO vintage.
JULY_2026_SOURCE = {
    "name": "IMF World Economic Outlook Update (July 2026)",
    "vintage": "World Economic Outlook Update (July 2026)",
    "publishedAt": "2026-07-08",
    "url": "https://www.imf.org/en/publications/weo/issues/2026/07/08/world-economic-outlook-update-july-2026",
    "tableUrl": "https://www.elibrary.imf.org/display/book/9798229047999/CH001.xml",
}
JULY_2026_GROWTH = {
    "EGY": {"2026": 4.6, "2027": 4.4},
    "IDN": {"2026": 5.0, "2027": 5.1},
    "IRN": {"2026": -5.4, "2027": 2.9},
    "KAZ": {"2026": 4.6, "2027": 4.4},
    "MYS": {"2026": 4.7, "2027": 4.3},
    "NGA": {"2026": 4.1, "2027": 4.3},
    "PAK": {"2026": 3.6, "2027": 3.5},
    "SAU": {"2026": 1.7, "2027": 5.5},
    "TUR": {"2026": 2.9, "2027": 3.6},
}


def fetch_json(url: str, timeout: int, retries: int):
    """Bound network waits, retry transient failures, and preserve TLS validation."""
    last_error = None
    for attempt in range(retries + 1):
        try:
            # The public IMF CDN rejects urllib's TLS/client fingerprint on some
            # platforms. curl uses the platform TLS stack; no credentials or
            # browser session are required, and certificate checks stay enabled.
            if url.startswith(IMF_BASE + "/"):
                response = subprocess.run(
                    ["curl", "--location", "--fail", "--silent", "--show-error", "--max-time", str(timeout), url],
                    check=True, capture_output=True, text=True, timeout=timeout + 5,
                )
                return json.loads(response.stdout)
            request = Request(url, headers={
                "User-Agent": "IslamicEconomics-data-refresh/1.0",
                "Accept": "application/json",
            })
            with urlopen(request, timeout=timeout) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError, subprocess.SubprocessError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2 ** attempt, 8))
    raise RuntimeError(f"Request failed after {retries + 1} attempts: {url}: {last_error}")


def read_countries(path: Path) -> dict:
    """Read only the static country identifiers; never evaluate JavaScript."""
    source = path.read_text(encoding="utf-8")
    pairs = re.findall(r'^    "([^"\n]+)":\s*\{\s*"?name"?:\s*"[^"]+",\s*"?code"?:\s*"([A-Z]{3})"', source, re.M)
    if len(pairs) != 21 or len(set(code for _, code in pairs)) != 21:
        raise ValueError("Expected 21 unique country codes in economic-data.js; review scope before refreshing")
    return dict(pairs)


def check_number(value, lower=None, upper=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Not a finite numerical observation: {value!r}")
    if lower is not None and value < lower:
        raise ValueError(f"Value {value} is below validation bound {lower}")
    if upper is not None and value > upper:
        raise ValueError(f"Value {value} is above validation bound {upper}")


def unpack_wb(payload, label):
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError(f"Unexpected World Bank response for {label}")
    metadata, rows = payload
    if int(metadata.get("pages", 0)) != 1 or int(metadata.get("total", -1)) != len(rows):
        raise ValueError(f"Incomplete World Bank response for {label}")
    return metadata, rows


def refresh_wdi_series(key, countries, start, end, timeout, retries):
    code, unit, divisor, lower, upper = SERIES[key]
    query = urlencode({"format": "json", "source": "2", "per_page": 20000})
    metadata_url = f"{WB_BASE}/indicator/{code}?{query}"
    _, definitions = unpack_wb(fetch_json(metadata_url, timeout, retries), code + " metadata")
    definition = next((row for row in definitions if row.get("id") == code and row.get("source", {}).get("id") == "2"), None)
    if definition is None or not definition.get("name") or not definition.get("sourceNote"):
        raise ValueError(f"No WDI definition available for {code}")
    codes = ";".join(countries.values())
    query = urlencode({"format": "json", "source": "2", "per_page": 20000, "date": f"{start}:{end}"})
    api_url = f"{WB_BASE}/country/{codes}/indicator/{code}?{query}"
    response_meta, rows = unpack_wb(fetch_json(api_url, timeout, retries), code)
    if str(response_meta.get("sourceid")) != "2":
        raise ValueError(f"Unexpected source for {code}")
    by_country = {country_code: {} for country_code in countries.values()}
    country_names = {}
    country_link_codes = {}
    for row in rows:
        country_code = row.get("countryiso3code")
        if country_code not in by_country or row.get("indicator", {}).get("id") != code:
            raise ValueError(f"Unexpected country or indicator in {code} response")
        period = str(row.get("date"))
        if not period.isdigit() or not start <= int(period) <= end:
            raise ValueError(f"Out-of-range period {period} for {code}")
        if period in by_country[country_code]:
            raise ValueError(f"Duplicate {country_code}/{code}/{period}")
        by_country[country_code][period] = row
        country_names[country_code] = row.get("country", {}).get("value")
        country_link_codes[country_code] = row.get("country", {}).get("id") or country_code
    # From January until the World Bank opens a column for the year just completed, its answer
    # ends one year earlier. Every year up to there must be present for every country.
    last_year = max((int(period) for periods in by_country.values() for period in periods), default=start)
    expected_periods = {str(year) for year in range(start, (last_year if last_year == end - 1 else end) + 1)}
    result = {}
    for slug, country_code in countries.items():
        country_rows = by_country[country_code]
        if set(country_rows) != expected_periods:
            raise ValueError(f"Incomplete year coverage in response for {country_code}/{code}")
        observations = []
        for period, row in sorted(country_rows.items()):
            if row.get("value") is None:
                continue
            if str(row.get("obs_status", "")).upper() in {"F", "FORECAST", "PROJECTION", "PROJECTED"}:
                continue
            raw = row["value"]
            check_number(raw)
            value = raw / divisor
            check_number(value, lower, upper)
            observations.append({
                "period": period,
                "value": round(value, 8),
                "sourceStatus": row.get("obs_status", ""),
            })
        latest = observations[-1] if observations else {"value": None, "period": None}
        record = {
            "value": latest["value"], "period": latest["period"], "unit": unit,
            "status": "available" if observations else "missing",
            "sourceName": WB_SOURCE["name"],
            "sourceUrl": f"https://data.worldbank.org/indicator/{code}?locations={country_link_codes[country_code]}",
            "apiUrl": f"{WB_BASE}/country/{country_code}/indicator/{code}?{query}",
            "seriesCode": code, "seriesName": definition["name"],
            "definition": definition["sourceNote"],
            "sourceOrganization": definition.get("sourceOrganization", ""),
            "sourceLastUpdated": response_meta.get("lastupdated"),
            "frequency": "annual", "unitDivisor": divisor,
            "observations": observations,
        }
        if key == "unemployment":
            record["measurementNote"] = "Modeled ILO estimate; not necessarily the national official unemployment series."
        elif key == "exchangeRate":
            record["measurementNote"] = "Annual average official exchange rate; not a live spot quote or parallel-market exchange rate."
        elif key == "reserves":
            record["measurementNote"] = "Total reserves including gold; not foreign-exchange reserves excluding gold."
        elif key in {"agriculture", "industry", "services"}:
            record["measurementNote"] = "Value added as a share of GDP. Sector shares need not sum to 100 because GDP also includes net taxes and statistical differences."
        elif key == "inflation":
            record["measurementNote"] = "Annual CPI inflation; not a latest-month year-on-year reading."
        if not observations:
            record["missingReason"] = f"No non-null WDI observation for {start}–{end}."
        result[slug] = {"indicator": record, "sourceCountryName": country_names[country_code]}
    return key, result


def atomic_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False, suffix=".tmp") as stream:
        stream.write(encoded)
        temporary = Path(stream.name)
    temporary.replace(path)


def refresh_wdi(args, countries, retrieved_at):
    records = {slug: {"code": code, "indicators": {}} for slug, code in countries.items()}
    errors = []
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(refresh_wdi_series, key, countries, args.start_year, args.end_year, args.timeout, args.retries): key for key in SERIES}
        for future in as_completed(futures):
            key = futures[future]
            try:
                _, results[key] = future.result()
                print(f"WDI {key}: verified for {len(countries)} countries", flush=True)
            except Exception as exc:
                errors.append(f"{key}: {exc}")
    if errors:
        raise RuntimeError("WDI output not changed because refresh was incomplete:\n" + "\n".join(errors))
    for key in SERIES:
        for slug, result in results[key].items():
            records[slug]["sourceCountryName"] = result["sourceCountryName"]
            records[slug]["indicators"][key] = result["indicator"]
    for record in records.values():
        for key, label in [("debtToGdp", "General government gross debt"), ("fiscalBalance", "General government net lending/borrowing")]:
            record["indicators"][key] = {
                "value": None, "period": None, "unit": "% of GDP", "status": "withheld",
                "seriesName": label, "seriesCode": None, "sourceUrl": None, "observations": [],
                "missingReason": "Not supplied from WDI: central-government series are not interchangeable with general-government series. See separately identified IMF WEO estimates where available.",
            }
    data = {
        "schemaVersion": 1, "retrievedAt": retrieved_at,
        "source": WB_SOURCE, "periodRange": {"start": args.start_year, "end": args.end_year},
        "methodology": [
            "Latest non-null annual WDI observation for each indicator and country, from 2019 onward; periods vary and must be displayed.",
            "Completed-year source observations only. WDI may include official estimates and modeled estimates; these are not all direct measurements or final outturns.",
            "Missing source values are neither forecast nor interpolated. No live or monthly data are implied.",
            "Monetary amounts are divided by one billion and population by one million; percentage values are not rescaled.",
            "Sector value-added shares are not normalized to 100 and may refer to different latest years; compare a common year when graphing together.",
        ],
        "countries": records,
    }
    atomic_json(args.output, data)
    available = sum(indicator["status"] == "available" for country in records.values() for indicator in country["indicators"].values())
    print(f"Wrote {args.output}: {available} available country-indicator series", flush=True)


def refresh_imf(args, countries, retrieved_at):
    metadata_payload = fetch_json(f"{IMF_BASE}/indicators", args.timeout, args.retries)
    metadata = metadata_payload.get("indicators", {})
    selected = {key: metadata.get(code) for key, (code, _) in IMF_SERIES.items()}
    for key, definition in selected.items():
        if not definition or definition.get("dataset") != "WEO":
            raise ValueError(f"Missing IMF WEO metadata for {key}")
        expected_unit = IMF_SERIES[key][1]
        if definition.get("unit") != expected_unit:
            raise ValueError(f"IMF unit changed for {key}: {definition.get('unit')}")
    vintages = {definition["source"] for definition in selected.values()}
    if len(vintages) != 1:
        raise ValueError("IMF indicators have different vintages; do not combine silently")
    vintage = vintages.pop()
    # Date attribution comes from the provider metadata, not the machine clock.
    vintage_match = re.fullmatch(r"World Economic Outlook \((\w+) (\d{4})\)", vintage)
    if not vintage_match:
        raise ValueError(f"Unrecognized IMF vintage: {vintage}")
    vintage_year = int(vintage_match.group(2))
    requested_end = vintage_year + 1
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(fetch_json, f"{IMF_BASE}/{code}", args.timeout, args.retries): (key, code) for key, (code, _) in IMF_SERIES.items()}
        for future in as_completed(futures):
            key, code = futures[future]
            response = future.result()
            values = response.get("values", {}).get(code)
            if not isinstance(values, dict):
                raise ValueError(f"Unexpected IMF response for {code}")
            results[key] = values
            print(f"IMF {key}: received {vintage}", flush=True)
    records = {}
    for slug, country_code in countries.items():
        indicators = {}
        for key, (code, unit) in IMF_SERIES.items():
            definition = selected[key]
            source_values = results[key].get(country_code)
            if not isinstance(source_values, dict):
                raise ValueError(f"IMF country missing from response: {country_code}/{code}")
            observations = []
            for year in range(args.start_year, requested_end + 1):
                value = source_values.get(str(year))
                if value is None:
                    continue
                check_number(value, 0 if key == "debtToGdp" else None)
                observations.append({
                    "period": str(year), "value": value,
                    "status": "projection" if year >= vintage_year else "historical_or_estimate",
                })
            historical = [observation for observation in observations if int(observation["period"]) < vintage_year]
            latest = historical[-1] if historical else {"value": None, "period": None}
            indicators[key] = {
                "value": latest["value"], "period": latest["period"], "unit": unit,
                "status": "historical_or_estimate" if historical else "missing",
                "sourceName": f"IMF {vintage}", "vintage": vintage,
                "sourceUrl": f"https://www.imf.org/external/datamapper/{code}@WEO/{country_code}",
                "apiUrl": f"{IMF_BASE}/{code}", "seriesCode": code,
                "seriesName": definition["label"], "definition": definition["description"].strip().replace("\u0096", "−"),
                "sourceLastUpdated": definition.get("last-modified"),
                "frequency": "annual", "observations": observations,
                "projections": [observation for observation in observations if int(observation["period"]) >= vintage_year],
                "projectionSource": {
                    "name": f"IMF {vintage}", "vintage": vintage,
                    "url": f"https://www.imf.org/external/datamapper/{code}@WEO/{country_code}",
                },
                "measurementNote": "WEO historical data can include IMF estimates. DataMapper does not expose the country-series estimates-start boundary; earlier years are not labelled final actuals here. Year labels follow IMF reporting conventions and may represent fiscal years for some economies.",
            }
            if key == "gdpGrowth" and vintage == "World Economic Outlook (April 2026)" and country_code in JULY_2026_GROWTH:
                overrides = JULY_2026_GROWTH[country_code]
                for observation in observations:
                    if observation["period"] in overrides:
                        observation.update({
                            "value": overrides[observation["period"]],
                            "sourceUrl": JULY_2026_SOURCE["url"],
                            "vintage": JULY_2026_SOURCE["vintage"],
                            "publishedAt": JULY_2026_SOURCE["publishedAt"],
                        })
                indicators[key]["projectionSource"] = JULY_2026_SOURCE
                if country_code in {"EGY", "IRN", "PAK"}:
                    indicators[key]["projectionPeriodNote"] = "Fiscal-year basis, as specified in the July 2026 WEO Update annex."
                if country_code == "IRN":
                    indicators[key]["projectionCaveat"] = "IMF flags unusually high uncertainty given geopolitical and sanctions dynamics."
        records[slug] = {"code": country_code, "indicators": indicators}
    data = {
        "schemaVersion": 1, "retrievedAt": retrieved_at,
        "source": {"name": f"IMF {vintage}", "url": "https://data.imf.org/Datasets/WEO", "vintage": vintage},
        "supplementarySources": [JULY_2026_SOURCE] if vintage == "World Economic Outlook (April 2026)" else [],
        "projectionYears": [vintage_year, requested_end],
        "methodology": [
            "Vintage is read from IMF DataMapper indicator metadata; retrieval date is not forecast publication date.",
            "Projections cover the publication year and following year, not the last two values of the source series.",
            "Earlier observations may include IMF estimates and must not be labelled final actuals without country-series documentation.",
            "The full WEO database is generally released in April and October; interim WEO Updates may supersede selected forecasts without updating this DataMapper vintage.",
            "For April 2026 DataMapper data, the 2026–27 growth projections for nine covered economies use the official July 2026 WEO Update annex; each affected indicator identifies its projection source separately. Other figures retain their stated April vintage.",
            "General-government debt and net lending/borrowing are kept separate from World Bank observational indicators.",
        ],
        "countries": records,
    }
    atomic_json(args.outlook_output, data)
    print(f"Wrote {args.outlook_output}: {len(records)} countries; {vintage}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country-file", type=Path, default=ROOT / "Website/js/economic-data.js")
    parser.add_argument("--output", type=Path, default=ROOT / "Website/data/economic-observations.json")
    parser.add_argument("--outlook-output", type=Path, default=ROOT / "Website/data/economic-outlook.json")
    parser.add_argument("--start-year", type=int, default=2019)
    parser.add_argument("--end-year", type=int, default=date.today().year - 1)
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--skip-imf", action="store_true")
    parser.add_argument("--skip-wdi", action="store_true")
    args = parser.parse_args()
    if not 1960 <= args.start_year <= args.end_year < date.today().year:
        parser.error("Period must contain completed calendar years only (1960 through last year)")
    countries = read_countries(args.country_file)
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    errors = []
    if args.skip_imf and args.skip_wdi:
        parser.error("Cannot skip both data sources")
    for name, refresh in ([] if args.skip_wdi else [("WDI", refresh_wdi)]) + ([] if args.skip_imf else [("IMF", refresh_imf)]):
        try:
            refresh(args, countries, retrieved_at)
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            print(f"ERROR: {name}: {exc}", file=sys.stderr, flush=True)
    if errors:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
