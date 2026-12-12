#!/usr/bin/env python3
"""DAT Watch Agent — daily snapshot + diff (minimal autonomous version).

Fetches the same public CoinGecko endpoints the page uses (no API key):
  - /simple/price?ids=solana&vs_currencies=usd
  - /companies/public_treasury/solana
Writes agents/runs/YYYY-MM-DD.json and agents/runs/latest-diff.json
(diff vs the previous run file). Run history is the audit trail:
gaps in dates stay visible, nothing is backfilled or faked.

Offline / test mode:
  python snapshot.py --input-price price.json --input-treasury treasury.json
  python snapshot.py --from-snapshot data/agent-snapshot.json --date 2026-12-11
Dry run (compute + print, write nothing):
  python snapshot.py --dry-run

Honesty labels: "autonomous" = scheduled snapshot + diff only.
No trading, no signing, no LLM in the loop.
"""
import argparse
import datetime as dt
import hashlib
import json
import pathlib
import sys
import urllib.request

BASE = pathlib.Path(__file__).parent
PRICE_URL = "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd"
TREASURY_URL = "https://api.coingecko.com/api/v3/companies/public_treasury/solana"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dat-watch-agent/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def slug(name):
    return "".join(ch if ch.isalnum() else "-" for ch in name.lower()).strip("-")


def normalize(price_raw, treasury_raw, base=None, captured_at=None):
    """Merge live public endpoints with the build-time snapshot's
    per-company entry data (entry_usd etc. only exist in the Analyst
    snapshot; carried fields are labelled, never silently invented)."""
    base_by_name = {}
    dex_reserve = None
    if base:
        base_by_name = {c["name"]: c for c in base.get("companies", [])}
        dex_reserve = (base.get("dex") or {}).get("total_reserve_usd_top15")
    price = float(price_raw["solana"]["usd"]) if "solana" in price_raw else float(price_raw["usd"])
    companies = []
    for c in treasury_raw.get("companies", []):
        b = base_by_name.get(c["name"], {})
        companies.append({
            "name": c["name"],
            "symbol": c.get("symbol") or b.get("symbol"),
            "entity_id": b.get("entity_id") or slug(c["name"]),
            "balance_sol": float(c.get("total_holdings") or c.get("balance_sol") or 0),
            "entry_usd": b.get("entry_usd"),
            "entry_source": "analyst-snapshot-carried" if b.get("entry_usd") else None,
        })
    total_sol = sum(c["balance_sol"] for c in companies)
    treasury_value = total_sol * price
    run = {
        "captured_at": captured_at or dt.datetime.now(dt.timezone.utc).isoformat(),
        "price_usd": price,
        "companies": companies,
        "totals": {
            "company_count": len(companies),
            "total_sol": total_sol,
            "treasury_value_usd": treasury_value,
            "dex_reserve_usd_top15_carried": dex_reserve,
            "exit_coverage_x": (treasury_value / dex_reserve) if dex_reserve else None,
        },
        "sources": ["coingecko simple/price", "coingecko companies/public_treasury/solana"],
    }
    return run


def from_snapshot(snap):
    """Convert the build-time agent-snapshot.json into a run record."""
    companies = [{
        "name": c["name"], "symbol": c.get("symbol"),
        "entity_id": c.get("entity_id") or slug(c["name"]),
        "balance_sol": float(c["balance_sol"]),
        "entry_usd": c.get("entry_usd"),
        "entry_source": "analyst-snapshot" if c.get("entry_usd") else None,
    } for c in snap["companies"]]
    price = float(snap["price"]["usd"])
    total_sol = sum(c["balance_sol"] for c in companies)
    dex_reserve = (snap.get("dex") or {}).get("total_reserve_usd_top15")
    return {
        "captured_at": snap["captured_at"],
        "price_usd": price,
        "companies": companies,
        "totals": {
            "company_count": len(companies),
            "total_sol": total_sol,
            "treasury_value_usd": total_sol * price,
            "dex_reserve_usd_top15_carried": dex_reserve,
            "exit_coverage_x": (total_sol * price / dex_reserve) if dex_reserve else None,
        },
        "sources": ["build-time analyst snapshot (seed run)"],
    }


def diff_runs(prev, curr):
    """Deterministic diff: holdings changes, new/removed companies,
    price/coverage deltas, policy triggers that would fire."""
    p = {c["entity_id"]: c for c in prev["companies"]}
    q = {c["entity_id"]: c for c in curr["companies"]}
    changes = []
    for eid in sorted(set(p) & set(q)):
        d = q[eid]["balance_sol"] - p[eid]["balance_sol"]
        if abs(d) > 1e-9:
            changes.append({
                "entity_id": eid, "name": q[eid]["name"],
                "prev_sol": p[eid]["balance_sol"], "curr_sol": q[eid]["balance_sol"],
                "delta_sol": d,
                "delta_usd_at_curr_price": d * curr["price_usd"],
            })
    price_delta_pct = (curr["price_usd"] / prev["price_usd"] - 1) * 100 if prev["price_usd"] else None
    cov_p = prev["totals"].get("exit_coverage_x")
    cov_c = curr["totals"].get("exit_coverage_x")
    triggers = []
    if price_delta_pct is not None and abs(price_delta_pct) >= 5:
        triggers.append({"rule": "price-move-5pct", "detail": f"SOL {price_delta_pct:+.2f}% since last check"})
    for ch in changes:
        triggers.append({"rule": "holding-change",
                         "detail": f"{ch['name']} {ch['delta_sol']:+,.0f} SOL"})
    if cov_c is not None and cov_c >= 15:
        triggers.append({"rule": "exit-coverage-high",
                         "detail": f"treasury value is {cov_c:.1f}x top-15 DEX reserve"})
    return {
        "prev_captured_at": prev["captured_at"],
        "curr_captured_at": curr["captured_at"],
        "price": {"prev_usd": prev["price_usd"], "curr_usd": curr["price_usd"],
                  "delta_pct": price_delta_pct},
        "totals": {"prev": prev["totals"], "curr": curr["totals"]},
        "exit_coverage_x": {"prev": cov_p, "curr": cov_c,
                            "delta": (cov_c - cov_p) if (cov_p is not None and cov_c is not None) else None},
        "holdings_changes": changes,
        "new_companies": [q[e]["name"] for e in sorted(set(q) - set(p))],
        "removed_companies": [p[e]["name"] for e in sorted(set(p) - set(q))],
        "policy_triggers_would_fire": triggers,
        "note": "Scheduled snapshot + diff only. No trading, no signing. "
                "DEX reserve carried from build-time snapshot until a live DEX fetch is wired.",
    }


def chain_hash(run, prev_hash):
    """SHA-256 hash chain over run history: each run commits to the
    previous run's hash, so editing an old run breaks every later
    hash. Tamper-evident audit trail, computed locally, no signing."""
    body = {k: v for k, v in run.items() if k not in ("prev_run_hash", "entry_hash")}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(((prev_hash or "GENESIS") + canonical).encode()).hexdigest()


def verify_chain(out_dir):
    prev_hash, ok = None, True
    for f in sorted(pathlib.Path(out_dir).glob("????-??-??.json")):
        run = json.loads(f.read_text())
        expect = chain_hash(run, prev_hash)
        match = run.get("entry_hash") == expect and run.get("prev_run_hash") == prev_hash
        print(f"{f.name}: {'OK' if match else 'MISMATCH'} entry_hash={str(run.get('entry_hash'))[:16]}…")
        ok = ok and match
        prev_hash = run.get("entry_hash")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", help="run date YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--out-dir", default=str(BASE / "runs"))
    ap.add_argument("--input-price", help="offline price JSON file instead of fetching")
    ap.add_argument("--input-treasury", help="offline treasury JSON file instead of fetching")
    ap.add_argument("--from-snapshot", help="seed a run from agent-snapshot.json format")
    ap.add_argument("--dry-run", action="store_true", help="compute and print, write nothing")
    ap.add_argument("--verify", action="store_true", help="verify hash chain of existing runs and exit")
    args = ap.parse_args(argv)
    if args.verify:
        return 0 if verify_chain(args.out_dir) else 1

    date = args.date or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    out_dir = pathlib.Path(args.out_dir)
    base = None
    base_path = BASE / "data" / "agent-snapshot.json"
    if base_path.exists():
        base = json.loads(base_path.read_text())

    if args.from_snapshot:
        run = from_snapshot(json.loads(pathlib.Path(args.from_snapshot).read_text()))
    else:
        price_raw = json.loads(pathlib.Path(args.input_price).read_text()) if args.input_price else fetch_json(PRICE_URL)
        treasury_raw = json.loads(pathlib.Path(args.input_treasury).read_text()) if args.input_treasury else fetch_json(TREASURY_URL)
        run = normalize(price_raw, treasury_raw, base=base,
                        captured_at=f"{date}T00:30:00+00:00")

    prev = None
    if out_dir.exists():
        for f in sorted(out_dir.glob("????-??-??.json")):
            if f.stem < date:
                prev = json.loads(f.read_text())
    run["prev_run_hash"] = prev.get("entry_hash") if prev else None
    run["entry_hash"] = chain_hash(run, run["prev_run_hash"])
    diff = diff_runs(prev, run) if prev else None
    if diff:
        diff["prev_entry_hash"] = prev.get("entry_hash")
        diff["curr_entry_hash"] = run["entry_hash"]

    if args.dry_run:
        print(json.dumps({"run_totals": run["totals"], "diff": diff}, indent=1))
        print("DRY RUN: nothing written")
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{date}.json").write_text(json.dumps(run, indent=1))
    if diff:
        (out_dir / "latest-diff.json").write_text(json.dumps(diff, indent=1))
    print(f"wrote {out_dir / (date + '.json')}"
          + (f" + latest-diff.json ({len(diff['holdings_changes'])} holding changes, "
             f"{len(diff['policy_triggers_would_fire'])} triggers)" if diff else " (no previous run, no diff)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
