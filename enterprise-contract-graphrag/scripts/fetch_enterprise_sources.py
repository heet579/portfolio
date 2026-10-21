"""Fetch small, explicit snapshots from official enterprise data APIs."""

from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).parents[1] / "data" / "enterprise"


def fetch_json(url: str, user_agent: str) -> object:
    request = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
        return json.load(response)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch official enterprise knowledge snapshots")
    sub = parser.add_subparsers(dest="source", required=True)
    sec = sub.add_parser("sec")
    sec.add_argument("cik")
    bank = sub.add_parser("world-bank")
    bank.add_argument("country")
    bank.add_argument("indicator")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.source == "sec":
        user_agent = os.getenv("ENTERPRISE_USER_AGENT", "").strip()
        if not user_agent or "@" not in user_agent:
            raise SystemExit(
                "Set ENTERPRISE_USER_AGENT to an application name and contact email before accessing SEC data."
            )
        cik = args.cik.zfill(10)
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        target = OUT / f"sec_companyfacts_{cik}.json"
    else:
        user_agent = "enterprise-contract-graphrag portfolio research"
        country = urllib.parse.quote(args.country)
        indicator = urllib.parse.quote(args.indicator)
        url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&per_page=1000"
        target = OUT / f"world_bank_{args.country}_{args.indicator}.json"
    target.write_text(json.dumps(fetch_json(url, user_agent), indent=2), encoding="utf-8")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
