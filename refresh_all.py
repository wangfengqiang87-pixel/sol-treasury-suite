#!/usr/bin/env python3
"""Refresh all four Long Tail demos from the fresh Analyst snapshot.

Prereq: atlas/scripts/fetch_analyst_snapshot.py has just run (writes
atlas/data/analyst-snapshot.json + embeds ANALYST into atlas/index.html).
This script fetches the raw public-treasury object (key from env
COINGECKO_API_KEY only, never written anywhere) and rebuilds:
  atlas  SNAPSHOT {captured_at, treasury, price, chart}
  trading DATA {price, treasury, analyst{...}} + trading/data copy
  consumer SNAP + data/consumer-snapshot.json
  agents data/agent-snapshot.json + template sync + build.py rebuild
Derived-field formulas were verified against the 2026-12-11 snapshot
(disclosed scope = holdings>0 and entry>0; agents entry = value-weighted
disclosed buys). Prints headline aggregates only.
"""
import json, os, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
KEY = os.environ.get("COINGECKO_API_KEY", "").strip()
if not KEY:
    sys.exit("COINGECKO_API_KEY env not set")

req = urllib.request.Request(
    "https://pro-api.coingecko.com/api/v3/companies/public_treasury/solana",
    headers={"x-cg-pro-api-key": KEY, "Accept": "application/json",
             "User-Agent": "sol-treasury-risk-atlas/2.0"})
with urllib.request.urlopen(req, timeout=40) as r:
    treasury = json.loads(r.read().decode())

analyst = json.loads((ROOT / "atlas/data/analyst-snapshot.json").read_text())
captured = analyst["captured_at"]
price = analyst["price"]
chart_all = analyst["price_chart_365"]
captured_ms = int(__import__("datetime").datetime.fromisoformat(captured).timestamp() * 1000)

def chart_tail(n):
    pts = [p for p in chart_all if p[0] < captured_ms][-n:]
    return pts + [[captured_ms, price["usd"]]]

def replace_const(html, marker, obj, compact=True):
    i = html.index(marker) + len(marker)
    _, end = json.JSONDecoder().raw_decode(html[i:])
    blob = json.dumps(obj, separators=(",", ":")) if compact else json.dumps(obj, indent=1)
    return html[:i] + blob + html[i + end:]

# --- atlas SNAPSHOT ---
p = ROOT / "atlas/index.html"; h = p.read_text()
h = replace_const(h, "const SNAPSHOT=", {
    "captured_at": captured, "treasury": treasury, "price": price,
    "chart": chart_tail(90)})
p.write_text(h)

# --- trading DATA + data copy ---
(ROOT / "trading/data/analyst-snapshot.json").write_text(
    (ROOT / "atlas/data/analyst-snapshot.json").read_text())
p = ROOT / "trading/index.html"; h = p.read_text()
h = replace_const(h, "const DATA = ", {
    "price": price, "treasury": treasury,
    "analyst": {k: analyst[k] for k in
                ("captured_at", "plan", "companies", "dex_liquidity", "sources")}})
p.write_text(h)

# --- consumer ---
disc = [c for c in treasury["companies"]
        if c["total_holdings"] > 0 and c["total_entry_value_usd"] > 0]
consumer = {
    "captured_at": captured, "price": price, "chart": chart_tail(119),
    "disclosed": sorted(
        [{"name": c["name"], "symbol": c["symbol"],
          "holdings": c["total_holdings"],
          "entry": round(c["total_entry_value_usd"] / c["total_holdings"], 2)}
         for c in disc], key=lambda x: x["entry"]),
    "news": analyst["news_solana"][:3],
    "insights": analyst["insights_solana"][:3],
}
(ROOT / "consumer/data/consumer-snapshot.json").write_text(json.dumps(consumer))
p = ROOT / "consumer/index.html"; h = p.read_text()
h = replace_const(h, "const SNAP = ", consumer)
p.write_text(h)

# --- agents ---
amap = {c["symbol"]: c for c in analyst["companies"]}
companies = []
for c in treasury["companies"]:
    if c["total_holdings"] <= 0:
        continue
    a = amap.get(c["symbol"], {})
    txs = a.get("transactions", [])
    buys = [t for t in txs if t["transaction_value_usd"] > 0 and t["holding_net_change"] > 0]
    entry = (round(sum(t["transaction_value_usd"] for t in buys) /
                   sum(t["holding_net_change"] for t in buys), 2) if buys else None)
    last = txs[-1] if txs else {}
    companies.append({
        "name": c["name"], "symbol": c["symbol"],
        "entity_id": a.get("entity_id"), "m_nav": a.get("m_nav"),
        "balance_sol": c["total_holdings"], "entry_usd": entry,
        "entry_disclosed_buys": len(buys),
        "last_change_sol": last.get("holding_net_change"),
        "last_change_type": last.get("type"),
        "last_change_date": last.get("date"),
        "last_source_url": last.get("source_url"),
        "tx_count": len(txs),
    })
agent_snap = {
    "captured_at": captured, "price": price, "companies": companies,
    "dex": analyst["dex_liquidity"],
    "sources_note": "CoinGecko Analyst snapshot " + captured[:10] +
                    " (public-treasury, entity/mNAV, transaction_history, onchain megafilter)",
}
(ROOT / "agents/data/agent-snapshot.json").write_text(json.dumps(agent_snap, indent=1))

# sync agents/template.html from current index.html engine, then rebuild
p = ROOT / "agents/index.html"; h = p.read_text()
i = h.index("const SNAP = ") + len("const SNAP = ")
_, end = json.JSONDecoder().raw_decode(h[i:])
template = h[:i] + "__SNAPSHOT__" + h[i + end:]
(ROOT / "agents/template.html").write_text(template)
os.system(f"{sys.executable} {ROOT}/agents/build.py")

# --- headline aggregates (print only) ---
cost = sum(c["total_entry_value_usd"] for c in disc)
val = sum(c["total_current_value_usd"] for c in disc)
reserve = analyst["dex_liquidity"]["total_reserve_usd_top15"]
alltx = [t for c in analyst["companies"] for t in c.get("transactions", [])
         if t["transaction_value_usd"] > 0 and t["holding_net_change"] > 0]
import datetime as dt
sep = [t for t in alltx if dt.datetime.fromtimestamp(t["date"]/1000, dt.timezone.utc).strftime("%Y-%m") == "2025-09"]
print(json.dumps({
    "captured_at": captured, "price": price["usd"],
    "companies_holding": len(companies), "disclosed": len(disc),
    "total_holdings_m": round(treasury["total_holdings"]/1e6, 2),
    "total_value_b": round(treasury["total_value_usd"]/1e9, 3),
    "dominance_pct": treasury["market_cap_dominance"],
    "top3_share_pct": round(100*sum(sorted([c["balance_sol"] for c in companies], reverse=True)[:3])/treasury["total_holdings"], 1),
    "pl_pct": round((val/cost-1)*100, 1), "cost_m": round(cost/1e6),
    "val_m": round(val/1e6),
    "wentry": round(cost/sum(c["total_holdings"] for c in disc)),
    "breakeven_pct": round((cost/sum(c["total_holdings"] for c in disc)/price["usd"]-1)*100),
    "reserve_m": round(reserve/1e6, 1),
    "coverage_x": round(treasury["total_value_usd"]/reserve, 1),
    "entry_band": [min(c["total_entry_value_usd"]/c["total_holdings"] for c in disc),
                   max(c["total_entry_value_usd"]/c["total_holdings"] for c in disc)],
    "disclosed_purchases": len(alltx),
    "weighted_buy_price": round(sum(t["transaction_value_usd"] for t in alltx)/sum(t["holding_net_change"] for t in alltx)),
    "sep2025_share_pct": round(100*sum(t["holding_net_change"] for t in sep)/sum(t["holding_net_change"] for t in alltx)),
}, indent=1))
