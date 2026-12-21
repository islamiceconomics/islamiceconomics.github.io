#!/usr/bin/env python3
"""Refresh dated reference quotes; never substitute invented prices.

Run: python3 scripts/refresh_market_data.py
FX: named central-bank providers via Frankfurter v2 (not blended rates).
Brent: EIA daily spot observations via DataHub, released weekly.
Gold: NBP reference converted from PLN/gram to USD/troy oz on a matching date.
"""

import argparse
import csv
import io
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
import math
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
EIA_URL = "https://www.eia.gov/dnav/pet/hist/rbrted.htm"
BRENT_CSV = "https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv"
NBP_GOLD = "https://api.nbp.pl/api/cenyzlota/last/15/?format=json"
NBP_USD = "https://api.nbp.pl/api/exchangerates/rates/a/usd/last/15/?format=json"
GRAMS_PER_TROY_OUNCE = 31.1034768
PROVIDERS = {
    "ECB": {
        "quotes": ["MYR", "TRY", "IDR"],
        "name": "European Central Bank",
        "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html",
    },
    "BDI": {
        "quotes": ["PKR", "SAR", "BDT", "EGP"],
        "name": "Banca d'Italia",
        "url": "https://tassidicambio.bancaditalia.it/",
    },
}


def download(url):
    request = Request(url, headers={"User-Agent": "IslamicEconomics-ReferenceData/1.0"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                return response.read().decode("utf-8")
        except (URLError, TimeoutError) as error:
            if attempt == 2 or (isinstance(error, HTTPError) and error.code not in (408, 429) and error.code < 500):
                raise
            time.sleep(2 ** attempt)


def valid_date(value, today=None):
    today = today or datetime.now(timezone.utc).date()
    parsed = date.fromisoformat(value)
    if parsed > today:
        raise ValueError("Future observation date rejected: " + value)
    return parsed


def parse_fx(rows, provider, retrieved_at, today=None):
    spec = PROVIDERS[provider]
    expected = set(spec["quotes"])
    result = []
    for row in rows:
        if row.get("base") != "USD" or row.get("quote") not in expected:
            continue
        valid_date(row["date"], today)
        value = row.get("rate")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError("Invalid exchange rate")
        result.append({
            "id": row["quote"], "kind": "fx", "value": value,
            "unit": row["quote"] + " per USD", "observedAt": row["date"],
            "source": spec["name"], "sourceCode": provider, "sourceUrl": spec["url"],
            "dataUrl": fx_url(provider), "frequency": "daily reference",
            "retrievedAt": retrieved_at, "status": "available",
        })
    if {item["id"] for item in result} != expected or len(result) != len(expected):
        raise ValueError("Incomplete or duplicate " + provider + " rates")
    return result


def fx_url(provider):
    return "https://api.frankfurter.dev/v2/rates?base=USD&quotes=" + ",".join(PROVIDERS[provider]["quotes"]) + "&providers=" + provider


def restore_cached_items(items, cache):
    """A runner cache may fill gaps, but cannot replace newer repository data."""
    if cache.get("schemaVersion") != 1 or not isinstance(cache.get("items"), list):
        raise ValueError("Invalid market cache")
    allowed = {"BRENT", "GOLD"} | {code for spec in PROVIDERS.values() for code in spec["quotes"]}
    for item in cache["items"]:
        if not isinstance(item, dict) or item.get("id") not in allowed or item.get("status") != "available":
            continue
        value = item.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            continue
        try:
            valid_date(item.get("observedAt", ""))
        except (TypeError, ValueError):
            continue
        old = items.get(item["id"])
        if not old or item["observedAt"] > old.get("observedAt", ""):
            items[item["id"]] = item


def parse_brent(html, retrieved_at, today=None):
    """Map Mon-Fri columns to their actual date, skipping missing observations."""
    observations = []
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.I | re.S):
        cells = [unescape(re.sub(r"<[^>]+>", "", cell)).strip()
                 for cell in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.I | re.S)]
        if len(cells) != 6:
            continue
        match = re.match(r"(\d{4})\s+([A-Za-z]{3})-\s*(\d{1,2})\s+to", cells[0])
        if not match:
            continue
        monday = datetime.strptime(" ".join(match.groups()), "%Y %b %d").date()
        if monday.weekday() != 0:
            raise ValueError("Unexpected EIA weekly row")
        for offset, text in enumerate(cells[1:]):
            if not re.fullmatch(r"\d+(?:\.\d+)?", text):
                continue
            observed = monday + timedelta(days=offset)
            valid_date(observed.isoformat(), today)
            value = float(text)
            if value > 0:
                observations.append((observed.isoformat(), value))
    if not observations:
        raise ValueError("EIA returned no valid observations")
    observed, value = max(observations)
    published = re.search(r"(?<!Next )Release Date:\s*(\d{1,2}/\d{1,2}/\d{4})", html)
    if not published:
        raise ValueError("EIA publication date missing")
    published_at = datetime.strptime(published.group(1), "%m/%d/%Y").date().isoformat()
    valid_date(published_at, today)
    return [{
        "id": "BRENT", "kind": "commodity", "value": value,
        "unit": "USD per barrel", "observedAt": observed, "publishedAt": published_at,
        "source": "U.S. Energy Information Administration", "sourceCode": "EIA", "sourceUrl": EIA_URL,
        "dataUrl": EIA_URL, "frequency": "daily spot; weekly release",
        "retrievedAt": retrieved_at, "status": "available",
    }]


def parse_brent_csv(body, retrieved_at, today=None):
    """The daily Europe Brent CSV mirrors EIA's dollars-per-barrel spot series."""
    rows = csv.DictReader(io.StringIO(body.lstrip("\ufeff")))
    if rows.fieldnames != ["Date", "Price"]:
        raise ValueError("Unexpected Brent CSV columns")
    latest = None
    for row in rows:
        if row["Price"] in ("", "."):
            continue
        day = valid_date(row["Date"], today)
        value = float(row["Price"])
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Invalid Brent price")
        if latest is None or day > latest[0]:
            latest = day, value
    if latest is None:
        raise ValueError("No dated Brent prices")
    return [{
        "id": "BRENT", "kind": "commodity", "value": latest[1], "unit": "USD per barrel",
        "observedAt": latest[0].isoformat(), "retrievedAt": retrieved_at, "status": "available",
        "source": "U.S. Energy Information Administration via DataHub", "sourceCode": "EIA",
        "sourceUrl": "https://github.com/datasets/oil-prices#readme",
        "dataUrl": BRENT_CSV, "frequency": "daily spot; weekly release",
    }]


def fetch_brent(retrieved_at):
    # EIA's HTML sometimes blocks automated requests. Use a dated mirror of
    # that same series, never a different contract or a futures price.
    try:
        return parse_brent_csv(download(BRENT_CSV), retrieved_at)
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        print(f"Brent mirror unavailable ({exc}), trying EIA", file=sys.stderr)
        return parse_brent(download(EIA_URL), retrieved_at)


def parse_gold(gold, rates, retrieved_at, today=None):
    """NBP publishes PLN per gram of fine gold and PLN per USD separately."""
    if rates.get("code") != "USD" or rates.get("table") != "A":
        raise ValueError("Unexpected NBP currency or rate table")

    def dated(rows, date_key, value_key):
        result = {}
        for row in rows:
            day = valid_date(row[date_key], today)
            v = row[value_key]
            if (day in result or isinstance(v, bool) or not isinstance(v, (float, int))
                    or not math.isfinite(v) or v <= 0):
                raise ValueError("Invalid or duplicate NBP observation")
            result[day] = v
        return result

    prices = dated(gold, "data", "cena")
    usd = dated(rates["rates"], "effectiveDate", "mid")
    common = prices.keys() & usd.keys()
    if not common:
        raise ValueError("No matching NBP gold and USD date")
    day = max(common)
    value = round(prices[day] * GRAMS_PER_TROY_OUNCE / usd[day], 2)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Invalid converted gold price")
    return [{
        "id": "GOLD", "kind": "commodity", "value": value, "unit": "USD per troy ounce",
        "observedAt": day.isoformat(), "retrievedAt": retrieved_at, "status": "available",
        "source": "Narodowy Bank Polski (same-day USD conversion)", "sourceCode": "NBP",
        "sourceUrl": "https://api.nbp.pl/en.html", "dataUrl": NBP_GOLD, "fxDataUrl": NBP_USD,
        "plnPerGram": prices[day], "plnPerUsd": usd[day], "frequency": "daily reference",
    }]


def fetch_gold(retrieved_at):
    return parse_gold(json.loads(download(NBP_GOLD)), json.loads(download(NBP_USD)), retrieved_at)


def fetch_fx(provider, retrieved_at):
    return parse_fx(json.loads(download(fx_url(provider))), provider, retrieved_at)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "Website/data/market-snapshot.json")
    parser.add_argument("--cache", type=Path, help="Optional runner cache preserving the last valid observations between deployments")
    args = parser.parse_args()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    previous = {}
    if args.output.exists():
        previous = json.loads(args.output.read_text(encoding="utf-8"))
    items = {item["id"]: item for item in previous.get("items", []) if item.get("id")}
    if args.cache and args.cache.exists():
        try:
            restore_cached_items(items, json.loads(args.cache.read_text(encoding="utf-8")))
        except (OSError, ValueError, AttributeError) as error:
            print("Ignoring unusable saved market cache: " + str(error), file=sys.stderr)
    errors = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {key: pool.submit(fetch_fx, key, now) for key in PROVIDERS}
        futures["EIA"] = pool.submit(fetch_brent, now)
        futures["NBP"] = pool.submit(fetch_gold, now)
        for key, future in futures.items():
            try:
                values = future.result()
                for item in values:
                    old = items.get(item["id"])
                    if old and old.get("observedAt", "") > item["observedAt"]:
                        raise ValueError("Source would roll back a newer observation")
                    items[item["id"]] = item
            except Exception as error:
                errors.append({"source": key, "message": "Refresh failed, see workflow log."})
                print(key + ": " + str(error), file=sys.stderr)
    for quote in ("BRENT", "GOLD"):
        if not items.get(quote, {}).get("observedAt"):
            items[quote] = {"id": quote, "kind": "commodity", "value": None, "status": "unavailable"}
    output = {
        "schemaVersion": 1, "lastAttemptAt": now,
        "description": "Dated reference prices. FX in local currency per USD via Frankfurter. Brent is EIA spot in USD per barrel. Gold is NBP PLN per fine gram times 31.1034768 divided by the same date’s PLN per USD.",
        "items": list(items.values()), "refreshErrors": errors,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.cache:
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        args.cache.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {sum(i.get('status') == 'available' for i in items.values())} dated quotes to {args.output}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
