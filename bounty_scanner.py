"""
bounty_scanner.py - Scan and rank public bug-bounty programs.

Reads public program listings (HackerOne / Bugcrowd / Intigriti style),
filters them to what you care about, and ranks them by opportunity score
so you spend time on the programs worth hunting.

This tool reads PUBLIC PROGRAM METADATA only. It does not connect to,
probe, or test any target. It tells you *where* to look, not how to attack.

Usage:
    python bounty_scanner.py                      # rank bundled programs.json
    python bounty_scanner.py --min-bounty 10000   # only big payouts
    python bounty_scanner.py --scope api          # programs whose scope includes api
    python bounty_scanner.py --bounties-only       # skip VDP / no-pay programs
    python bounty_scanner.py --source URL          # fetch a JSON listing from a URL
    python bounty_scanner.py --json out.json       # export ranked results
"""

import argparse
import json
import os
import sys
import urllib.request
from datetime import date, datetime

DEFAULT_SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "programs.json")

# Fields a well-formed program record is expected to carry. Anything missing
# falls back to a safe default so a sparse listing still ranks.
DEFAULTS = {
    "name": "?",
    "platform": "?",
    "url": "",
    "offers_bounties": False,
    "min_bounty": 0,
    "max_bounty": 0,
    "avg_response_hours": 168,
    "scope": [],
    "assets": [],
    "updated": "1970-01-01",
}


def load_programs(source: str) -> list:
    """Load a JSON array of program records from a file path or http(s) URL."""
    if source.startswith("http://") or source.startswith("https://"):
        req = urllib.request.Request(source, headers={"User-Agent": "bounty-scanner/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    else:
        with open(source, "rb") as f:
            raw = f.read()
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("source must be a JSON array of program objects")
    return [{**DEFAULTS, **p} for p in data]


def _days_since(updated: str) -> int:
    try:
        d = datetime.strptime(updated, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return 9999
    return (date.today() - d).days


def score(p: dict) -> float:
    """Opportunity score: reward high payouts, fast triage, broad scope,
    and recent activity. Higher is better."""
    if not p["offers_bounties"]:
        return 0.0
    payout = p["max_bounty"] / 1000.0                       # $/k, the headline
    responsiveness = 100.0 / max(p["avg_response_hours"], 1)  # faster triage wins
    breadth = len(p["scope"]) + len(p["assets"]) * 0.5       # more surface to hunt
    freshness = max(0.0, 30.0 - _days_since(p["updated"]) / 30.0)  # recently active
    return round(payout + responsiveness + breadth + freshness, 2)


def scan(programs: list, min_bounty: int = 0, scope: str = "",
         bounties_only: bool = False, platform: str = "") -> list:
    """Filter then rank. Returns programs sorted by descending score."""
    out = []
    for p in programs:
        if bounties_only and not p["offers_bounties"]:
            continue
        if p["max_bounty"] < min_bounty:
            continue
        if scope and scope.lower() not in [s.lower() for s in p["scope"]]:
            continue
        if platform and platform.lower() != p["platform"].lower():
            continue
        out.append(p)
    out.sort(key=score, reverse=True)
    return out


def report(programs: list) -> None:
    if not programs:
        print("No programs matched your filters.")
        return
    print(f"\n{'#':>2}  {'SCORE':>6}  {'MAX $':>8}  {'RESP':>5}  {'PLATFORM':<10}  PROGRAM")
    print("-" * 72)
    for i, p in enumerate(programs, 1):
        resp = f"{p['avg_response_hours']}h"
        maxb = f"${p['max_bounty']:,}" if p["offers_bounties"] else "VDP"
        print(f"{i:>2}  {score(p):>6}  {maxb:>8}  {resp:>5}  {p['platform']:<10}  {p['name']}")
        print(f"      scope: {', '.join(p['scope']) or '-'}  |  {p['url']}")
    print("-" * 72)
    print(f"{len(programs)} program(s) ranked. Highest opportunity score first.\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Scan and rank public bug-bounty programs.")
    ap.add_argument("--source", default=DEFAULT_SOURCE,
                    help="JSON file path or http(s) URL (default: bundled programs.json)")
    ap.add_argument("--min-bounty", type=int, default=0, help="minimum max-payout to include")
    ap.add_argument("--scope", default="", help="only programs whose scope includes this tag")
    ap.add_argument("--platform", default="", help="filter by platform (hackerone, bugcrowd, ...)")
    ap.add_argument("--bounties-only", action="store_true", help="exclude VDP / no-pay programs")
    ap.add_argument("--json", metavar="FILE", help="write ranked results to a JSON file")
    args = ap.parse_args(argv)

    try:
        programs = load_programs(args.source)
    except Exception as e:
        print(f"[ERROR] could not load programs from {args.source}: {e}", file=sys.stderr)
        return 1

    ranked = scan(programs, args.min_bounty, args.scope, args.bounties_only, args.platform)
    report(ranked)

    if args.json:
        enriched = [{**p, "score": score(p)} for p in ranked]
        with open(args.json, "w") as f:
            json.dump(enriched, f, indent=2)
        print(f"[SAVED] {len(enriched)} ranked program(s) -> {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
