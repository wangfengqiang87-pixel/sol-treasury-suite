# SOL Treasury Risk Atlas

**8 of 22 treasuries disclose cost — all 8 are −67% underwater. And the
exit is 19.0× too small.** Public companies hold ~18.8M SOL (~$1.05B) on
their balance sheets; three of them control ~72% of it. Only 8 of the 22
report what they paid, and scoped to those 8, aggregate P/L is −67%
($936M reported entry → ~$306M now). Meanwhile treasury SOL is worth
**19.0× the combined reserve of the top-15 SOL DEX pools** (~$55.3M) —
selling just 5% would roughly drain on-chain liquidity (CEX excluded).
This dashboard turns CoinGecko's public-treasury data into that story:
concentration, disclosed cost basis, breakeven order, a price stress test,
your own wallet exposure next to the treasuries — and the exit-liquidity
dimension that balance sheets and filings cannot show.

**Disclosed data only, by design.** Filings-based trackers reconstruct the
other 14 companies' cost basis from SEC filings. We don't: a reconstructed
cost is a model, not a disclosure. Every underwater figure here is scoped
to the 8 disclosing holders, and the scope travels with the number
(headline, KPI, share card, X thread). We would rather show a smaller,
harder sample than a complete-looking estimate.

![Atlas — dual headline](screenshots/01-atlas-desktop.png)
![Deep Dive — Analyst data](screenshots/03-deep-desktop.png)
![Share — card, Tweet Intent, thread](screenshots/05-share-desktop.png)

Built for the CoinGecko × Superteam **Long Tail** hackathon,
Analytics, Data & Media track. New project, built during the hackathon window
(December 2026).

## Run it

No build step, no dependencies. Either open `index.html` directly, or serve it:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

It deploys as-is to GitHub Pages or any static host.

## How CoinGecko API is used

CoinGecko data is the product, not decoration. Public endpoints drive the
live core; Analyst-plan endpoints (hackathon key) drive the Deep Dive tab.
Every number traces to an endpoint below.

| Endpoint | What it powers |
|---|---|
| `GET /companies/public_treasury/solana` | The core dataset: every disclosed holder's SOL, reported entry value, current value, % of supply, country/ticker |
| `GET /simple/price?ids=solana&include_24hr_change=true&include_market_cap=true` | Live SOL price, 24h change, market-cap dominance context |
| `GET /coins/solana/market_chart?days=90` | 90-day price line plotted against weighted average disclosed entry |

Derived figures (entry price per SOL, unrealized %, breakeven price,
concentration shares, stress revaluations) are **our calculations** from those
fields and are labelled as such in the UI, per the Builder Kit guidance.

**Data honesty:** where CoinGecko reports entry value as `0`, cost basis is
shown as *undisclosed* and the company is excluded from underwater counts —
never estimated. If the live API is unreachable or rate-limited, the page
falls back to a timestamped snapshot (captured 2026-12-15) and the badge at
the top says so; snapshot data is never presented as live.

**Analyst endpoints (v2, Deep Dive tab).** These need the Analyst key, so
they are fetched at build time — key from the `COINGECKO_API_KEY`
environment variable only, never in client code or the repo — into
`data/analyst-snapshot.json`, a timestamped snapshot with per-endpoint
provenance (`sources[]`: endpoint + fetch time), embedded into the page so
it also works opened as a file. Regenerate any time:

```bash
COINGECKO_API_KEY=... python3 scripts/fetch_analyst_snapshot.py
```

| Analyst endpoint | What it powers |
|---|---|
| `GET /public_treasury/{entity_id}/transaction_history` (×22 entities) | Purchase timeline: 133 disclosed buys plotted against SOL price — who bought the top |
| `GET /public_treasury/{entity_id}/solana/holding_chart` | Per-company disclosed balance history |
| `GET /public_treasury/{entity_id}` + `/entities/list` | mNAV, SOL per share, entity metadata |
| `GET /onchain/pools/megafilter?networks=solana&checks=good_gt_score` | Exit liquidity: top SOL DEX pool reserves vs treasury value (19.0× coverage — the headline dimension) |
| `GET /onchain/networks/solana/tokens/{wSOL}/top_holders` + `/holders_chart` | Wrapped-SOL holder concentration |
| `GET /news`, `GET /insights` (filtered to `related_coin_ids ∋ solana`) | Solana news/insight context strip |
| `GET /onchain/wallets/{address}/balances` + `/pnl` | Verified working with the Analyst key; served live only via the optional proxy (below), since arbitrary wallet lookups can't be snapshotted |

Headline findings, all traceable above (snapshot 2026-12-15): 8 of 22
holders disclose entry value and all 8 are underwater, −67% in aggregate
(average disclosed entry ~$171/SOL vs ~$56 today; breakeven needs ~+206%).
Disclosed purchases total ~19.8M SOL across 133 buys; pricing each buy at
that day's SOL close (our estimate — transaction value is usually reported
as 0, and disclosure dates may lag trades) gives a weighted buy-date price
of ~$193. September 2025 alone accounts for ~44% of all disclosed buying.
Treasury SOL value is 19.0× the combined reserve of the top-15 SOL DEX
pools ($1.05B vs ~$55.3M; ~10.6 days of those pools' 24h volume).

**Optional live proxy:** `proxy/worker.js` is a Cloudflare Worker that
allowlists the read-only endpoints above and holds the key as a Worker
secret (`wrangler secret put COINGECKO_API_KEY`). The shipped static site
does not need it.

Data by [CoinGecko](https://www.coingecko.com/en/api).

## How Solana is used

- **Phantom read-only connect** or **paste any Solana address**: native SOL
  balance is read via Solana JSON-RPC `getBalance` (mainnet-beta, with
  public-node fallbacks), then ranked against every disclosed treasury
  holder ("you would rank #N; closest balance sheet is X") and stress-tested
  next to the treasuries' own breakeven.
- **On-chain exit measurement**: the 19.0× coverage figure is built from
  live Solana DEX pool reserves (CoinGecko Analyst onchain megafilter over
  Solana pools) — it answers "could these treasuries actually sell
  on-chain?", which no filing can.
- **Wrapped-SOL holder concentration** from Solana onchain data
  (`top_holders` / `holders_chart`).
- **Solscan deep links** for every wallet read, so any number can be verified
  on-chain.
- No signing, no transfers, no seed phrases — read-only by design, and the UI
  says so.

## What's inside

- **Atlas** — dual-number headline (−67% disclosed-cost P/L scoped to 8 of
  22, 19.0× exit coverage), KPI cards in that order, concentration bars
  (click through to a company), risk tiers, price-vs-entry chart.
- **Companies** — search / country & cost filters / 4 sorts, expandable rows,
  compare up to 3 holders, CSV export.
- **Stress Test** — SOL price slider (−80%…+200%) with presets; every treasury
  revalues live and disclosed-cost holders flip underwater in breakeven order.
- **My Exposure** — Phantom / address / manual model vs. the treasuries.
- **Deep Dive · Analyst** — purchase timeline (filter by company), holding
  history, DEX exit-liquidity coverage, mNAV board, wSOL holder
  concentration, Solana news/insights — all from Analyst endpoints via the
  timestamped snapshot.
- **Share** — one-click 1200×675 PNG card (dual headline, 8-of-22 scope,
  snapshot date, CoinGecko attribution), Tweet Intent one-click post draft,
  copy-ready post text, and a generated 6-post X thread whose every number
  traces to an endpoint above.
- **Methodology & data honesty** section in-page: formulas, sources,
  limitations.

## Limitations

Treasury disclosures can lag trades; reported entry value may aggregate
purchases at different times, so average entry is an approximation.
Buy-date prices in Deep Dive are estimated from daily closes because
transaction value is usually reported as 0. mNAV is shown only where
CoinGecko reports it, and for diversified holders (e.g. Galaxy) it is not
SOL-driven. DEX reserve covers both sides of each pool and excludes CEX
liquidity, so exit coverage is an on-chain measure only. Analyst data is a
timestamped snapshot (see `data/analyst-snapshot.json` provenance), not
live. Not financial advice.

## Round 2 (2026-12-12)
- `embed.html`: standalone dual-number embed card (−67% / 19.0×, snapshot-dated, CoinGecko attribution), with copyable iframe code in the Share tab.
- Watchlist: optional Phantom `signMessage` saves the address + signature to localStorage only. No transaction, nothing sent.

## Round 5 (2026-12-12) — X thread + embed generator
- **Copy X thread** (Share tab): one-click copy of a generated **6-post** English
  thread (dual headline −67%/19.0×, 8-of-22 scope in every figure, methodology,
  demo link), plus a per-post copy button on each post; character counts shown.
- **Embed generator**: width/height/theme (dark native / light CSS-inverted)
  controls regenerate the iframe code and live preview for `embed.html`.
