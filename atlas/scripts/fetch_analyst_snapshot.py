#!/usr/bin/env python3
"""Fetch CoinGecko Analyst-plan data for SOL Treasury Risk Atlas and write a
timestamped, source-attributed snapshot JSON that ships with the static site.

The API key is read from the COINGECKO_API_KEY environment variable only
(falling back to a local ../.env for development). It is never written into
any output file. Re-run to refresh:  COINGECKO_API_KEY=... python3 scripts/fetch_analyst_snapshot.py
"""
import json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
BASE = "https://pro-api.coingecko.com/api/v3"
WSOL = "So11111111111111111111111111111111111111112"

def load_key():
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:
        return key
    for cand in [APP / ".env", APP.parent / ".env"]:
        if cand.exists():
            for line in cand.read_text().splitlines():
                if line.strip().startswith("COINGECKO_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("COINGECKO_API_KEY not set (env var or local .env)")

KEY = load_key()
SOURCES = []

def get(path, note=""):
    req = urllib.request.Request(BASE + path, headers={
        "x-cg-pro-api-key": KEY, "Accept": "application/json",
        "User-Agent": "sol-treasury-risk-atlas/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            data = json.loads(r.read().decode())
            SOURCES.append({"endpoint": "GET " + path.split("?")[0], "note": note,
                            "fetched_at": datetime.now(timezone.utc).isoformat()})
            return data
    except urllib.error.HTTPError as e:
        print(f"  ! {path} -> HTTP {e.code}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  ! {path} -> {e}", file=sys.stderr)
        return None

def main():
    captured = datetime.now(timezone.utc).isoformat()
    treasury = get("/companies/public_treasury/solana", "core treasury dataset")
    entities = get("/entities/list?per_page=250", "entity id lookup") or []
    by_symbol = {e.get("symbol"): e for e in entities}
    price = get("/simple/price?ids=solana&vs_currencies=usd&include_24hr_change=true&include_market_cap=true")
    chart365 = get("/coins/solana/market_chart?vs_currency=usd&days=730&interval=daily",
                   "daily SOL price for buy-date context")

    companies = []
    for c in (treasury or {}).get("companies", []):
        if c["total_holdings"] <= 0:
            continue
        ent = by_symbol.get(c["symbol"])
        rec = {"name": c["name"], "symbol": c["symbol"], "entity_id": ent["id"] if ent else None}
        if ent:
            detail = get(f"/public_treasury/{ent['id']}", "mNAV, per-share, holdings detail")
            if detail:
                sol_h = next((h for h in detail.get("holdings", []) if h.get("coin_id") == "solana"), {})
                rec.update({
                    "m_nav": detail.get("m_nav"),
                    "total_asset_value_per_share_usd": detail.get("total_asset_value_per_share_usd"),
                    "amount_per_share": sol_h.get("amount_per_share"),
                    "entity_value_usd_percentage": sol_h.get("entity_value_usd_percentage"),
                    "website_url": detail.get("website_url"),
                    "twitter_screen_name": detail.get("twitter_screen_name"),
                })
            tx = get(f"/public_treasury/{ent['id']}/transaction_history", "purchase timeline")
            rec["transactions"] = [
                {k: t.get(k) for k in ("date", "type", "holding_net_change",
                                        "holding_balance", "transaction_value_usd", "source_url")}
                for t in (tx or {}).get("transactions", []) if t.get("coin_id") == "solana"]
            rec["transactions"].sort(key=lambda t: t["date"])
            hc = get(f"/public_treasury/{ent['id']}/solana/holding_chart?days=365", "holding history")
            rec["holding_chart"] = (hc or {}).get("holdings", [])
            time.sleep(0.15)
        companies.append(rec)
        print(f"{c['symbol']}: entity={rec['entity_id']} tx={len(rec.get('transactions', []))} chart={len(rec.get('holding_chart', []))}")

    # DEX liquidity for SOL via Analyst megafilter (3 pages, good_gt_score)
    pools = []
    for page in (1, 2, 3):
        d = get(f"/onchain/pools/megafilter?networks=solana&checks=good_gt_score&sort=h24_volume_usd_desc&page={page}",
                "SOL DEX liquidity")
        for p in (d or {}).get("data", []):
            a = p["attributes"]
            if a["name"].startswith("SOL /") or a["name"].endswith("/ SOL"):
                pools.append({"name": a["name"], "address": a["address"],
                              "reserve_in_usd": float(a.get("reserve_in_usd") or 0),
                              "h24_volume_usd": float((a.get("volume_usd") or {}).get("h24") or 0)})
        time.sleep(0.15)
    pools.sort(key=lambda p: -p["reserve_in_usd"])

    # Wrapped-SOL holder concentration (Analyst)
    th = get(f"/onchain/networks/solana/tokens/{WSOL}/top_holders", "wSOL holder concentration")
    holders = ((th or {}).get("data", {}).get("attributes", {}) or {}).get("holders", [])[:10]
    holders = [{k: h.get(k) for k in ("rank", "address", "label", "amount", "percentage", "value")} for h in holders]
    hch = get(f"/onchain/networks/solana/tokens/{WSOL}/holders_chart", "wSOL holder count history")
    holder_series = ((hch or {}).get("data", {}).get("attributes", {}) or {}).get("token_holders_list", [])
    # downsample to ~1 point/day
    by_day = {}
    for ts, n in holder_series:
        by_day[ts[:10]] = n
    holder_daily = sorted(by_day.items())

    # Solana-related news & insights (Analyst), filtered client-side by related_coin_ids
    news, insights = [], []
    for page in range(1, 11):
        d = get(f"/news?page={page}&per_page=20", "Solana news context") or []
        news += [{k: n.get(k) for k in ("title", "url", "source_name", "posted_at")}
                 for n in d if "solana" in (n.get("related_coin_ids") or [])]
        if len(news) >= 8:
            break
        time.sleep(0.15)
    for page in range(1, 11):
        d = get(f"/insights?page={page}&per_page=20", "Solana insights context") or []
        insights += [{k: n.get(k) for k in ("title", "description", "posted_at")}
                     for n in d if "solana" in (n.get("related_coin_ids") or [])]
        if len(insights) >= 5:
            break
        time.sleep(0.15)

    snap = {
        "captured_at": captured,
        "plan": "CoinGecko Analyst (hackathon access)",
        "sources": SOURCES,
        "price": (price or {}).get("solana"),
        "price_chart_365": (chart365 or {}).get("prices", []),
        "companies": companies,
        "dex_liquidity": {"pools": pools[:15],
                          "total_reserve_usd_top15": sum(p["reserve_in_usd"] for p in pools[:15]),
                          "total_h24_volume_usd_top15": sum(p["h24_volume_usd"] for p in pools[:15]),
                          "pool_count_scanned": len(pools)},
        "wsol_top_holders": holders,
        "wsol_holder_count_daily": holder_daily,
        "news_solana": news[:8],
        "insights_solana": insights[:5],
    }
    out = APP / "data" / "analyst-snapshot.json"
    out.write_text(json.dumps(snap, separators=(",", ":")))
    print(f"\nwrote {out} ({out.stat().st_size/1024:.0f} KB), sources={len(SOURCES)}, "
          f"pools={len(pools)}, news={len(news)}, insights={len(insights)}")

    # Embed the same snapshot into index.html between markers so the page also
    # works opened as a file / in a chat widget where fetch() of a sibling
    # JSON is unavailable. The embedded copy contains no key.
    index = APP / "index.html"
    html = index.read_text()
    start, end = "/*ANALYST_SNAPSHOT_START*/", "/*ANALYST_SNAPSHOT_END*/"
    if start in html and end in html:
        blob = json.dumps(snap, separators=(",", ":"))
        html = html[:html.index(start) + len(start)] + blob + html[html.index(end):]
        index.write_text(html)
        print(f"embedded snapshot into index.html ({index.stat().st_size/1024:.0f} KB total)")

if __name__ == "__main__":
    main()
