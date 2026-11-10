"""
PRACTICE PROBLEM 2: Total Market Cap by Index
================================================
You're given a dataset of securities/holdings, each tagged with the
index it belongs to, along with a price and a share/market-cap
figure. Parse the data and compute TOTAL market cap per index.

This mirrors what the recruiter described: "dataset of indexes,
indexes have pricing and market cap, get total market cap for each
index with Python." In practice these datasets often come as a list
of dicts (or need to be parsed from CSV/JSON/raw strings first), so
practice both: (1) computing from a list of dicts, and (2) parsing
raw string data into that list of dicts first.

Fill in the TODOs below.
"""

META = {
    'source': 'non-leetcode',
    'id': None,
    'title': 'Total Market Cap by Index',
    'slug': 'total-market-cap-by-index',
    'url': '',
    'difficulty': 'Easy',
    'topic': 'Arrays and hashing',
    'pattern': 'Group-by aggregation with a dict / defaultdict',
    'status': 'In progress',
    'date_done': '',
    'time_complexity': '',
    'space_complexity': '',
    'notes': 'Recruiter-described problem, not on LeetCode. Also practises parsing raw CSV/JSON into records first. TODOs still open.',
}

import csv
import io
from collections import defaultdict


# ---------------------------------------------------------------
# Part A: compute totals from a list of dicts (the "given" case)
# ---------------------------------------------------------------

def total_market_cap_by_index(records):
    """
    records: list of dicts like:
        {"symbol": "AAPL", "index": "SP500", "price": 190.5, "market_cap": 2.95e12}

    Return: dict mapping index_name -> total market cap (sum of
    market_cap for all records belonging to that index).

    TODO: implement using a defaultdict or plain dict accumulation.
    """
    totals = defaultdict(float)
    # TODO: loop over records and accumulate totals[record["index"]]

    for i in records:
        totals[i['index']] += i['market_cap']

    return dict(totals)


# ---------------------------------------------------------------
# Part B: parse raw string data (CSV-style) into records first
# ---------------------------------------------------------------

RAW_DATA = """symbol,index,price,market_cap
AAPL,SP500,190.50,2950000000000
MSFT,SP500,410.20,3050000000000
NVDA,SP500,120.10,2950000000000
TOYOTA,NIKKEI225,2500.0,300000000000
SONY,NIKKEI225,13000.0,140000000000
SAP,DAX,180.0,220000000000
SIEMENS,DAX,175.0,115000000000
"""


def parse_raw_csv(raw_text):
    """
    TODO: parse raw_text (CSV format, header row included) into a
    list of dicts with correct types (price/market_cap as float).
    Use the csv module (csv.DictReader) rather than manual .split(",")
    — that's usually what interviewers want to see (knowing the
    standard library), though a manual parse is a fine fallback if
    csv module isn't allowed.
    """
    records = []
    # TODO: use csv.DictReader(io.StringIO(raw_text)) and convert
    # price/market_cap fields to float
    parse = csv.DictReader(io.StringIO(raw_text))

    for row in parse:
        records.append({
            "symbol": row["symbol"],
            "index": row["index"],
            "price": float(row["price"]),
            "market_cap": int(row["market_cap"]),
        })
    return records


def run_tests():
    # Part A test
    sample_records = [
        {"symbol": "AAPL", "index": "SP500", "price": 190.5, "market_cap": 2_950_000_000_000},
        {"symbol": "MSFT", "index": "SP500", "price": 410.2, "market_cap": 3_050_000_000_000},
        {"symbol": "TOYOTA", "index": "NIKKEI225", "price": 2500.0, "market_cap": 300_000_000_000},
    ]
    expected_a = {
        "SP500": 6_000_000_000_000,
        "NIKKEI225": 300_000_000_000,
    }
    result_a = total_market_cap_by_index(sample_records)
    print("PART A:", "PASS" if result_a == expected_a else "FAIL", "->", result_a)

    # Part B test
    parsed = parse_raw_csv(RAW_DATA)
    print(f"PART B parsed {len(parsed)} records (expected 7)")
    if parsed:
        print("  sample record:", parsed[0])
        totals_from_parsed = total_market_cap_by_index(parsed)
        print("  totals from parsed data:", totals_from_parsed)


if __name__ == "__main__":
    run_tests()