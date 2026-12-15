# Long Tail — Four Entries, One Dataset

Four entries for the CoinGecko × Superteam **Long Tail** hackathon, one per
track, each a different product built on the same underlying discovery:

> 22 public companies hold 18.82M SOL (~$1.05B, 3.16% of supply; the top 3
> control ~72%). Only 8 of the 22 disclose what they paid — and all 8 are
> underwater, −67% in aggregate ($936M reported entry → ~$306M today;
> weighted average disclosed entry ~$171/SOL vs ~$56 spot, so break-even
> needs ~+206%). And the exit is thin: treasury SOL is worth **19.0×** the
> combined reserve of the top-15 SOL DEX pools (~$55.3M).

Snapshot captured 2026-12-15 (UTC) via the CoinGecko Analyst API; every
derived figure is labelled as our calculation, and undisclosed cost stays
undisclosed — never reconstructed.

## The four entries

| Folder | Entry | Track | What it is | Live demo |
|---|---|---|---|---|
| [`atlas/`](atlas/) | **SOL Treasury Risk Atlas** | Analytics, Data & Media | Insight dashboard: dual headline (−67% disclosed-cost P/L, 19.0× exit coverage), 133 disclosed purchases, stress test, wallet exposure ranking, share card, one-click 6-post X thread, size/theme embed generator | [Live demo](https://wangfengqiang87-pixel.github.io/sol-treasury-suite/atlas/) |
| [`trading/`](trading/) | **Treasury Overhang Desk** | Trading & Financial Markets | Trader's desk: break-even resistance bands ($109–$220), mNAV discount desk, overhang-aware position sizing, live exit slippage simulator (constant-product AMM vs top-15 DEX reserves), paper decision log | [Live demo](https://wangfengqiang87-pixel.github.io/sol-treasury-suite/trading/) |
| [`consumer/`](consumer/) | **Break-Even Buddy** | Consumer Apps | Personal companion: your break-even distance vs. the corporate treasuries, plain-language weekly wallet digest + Monday .ics reminder, break-even milestones, alert simulation, share card | [Live demo](https://wangfengqiang87-pixel.github.io/sol-treasury-suite/consumer/) |
| [`agents/`](agents/) | **DAT Watch Agent** | AI Agents | Autonomous policy monitor over all 22 treasuries: run-live-in-browser rule engine (streamed per-company step log) → provenance-labelled action memo + JSON step log → unsigned Squads proposal drafts | [Live demo](https://wangfengqiang87-pixel.github.io/sol-treasury-suite/agents/) |

Each folder is a self-contained static site (single `index.html`, zero build
step) with its own README containing the required "How CoinGecko API is used"
and "How Solana is used" sections, a timestamped data snapshot under `data/`,
and screenshots under `screenshots/`.

## Run locally

```bash
python3 -m http.server 8000
# then open http://localhost:8000/atlas/  (or /trading/, /consumer/, /agents/)
```

Opening any `index.html` directly as a file also works — the Analyst snapshot
is embedded, and each page upgrades to live public-endpoint data when
CoinGecko is reachable (the header badge always says which mode you are in).

## Data & keys

- Core data: CoinGecko public-treasury, price and market-chart endpoints,
  plus six Analyst endpoint families (transaction history, holding chart,
  entity/mNAV, onchain megafilter pools, top holders / holders chart,
  news/insights), fetched at build time into timestamped, source-attributed
  snapshots (`atlas/scripts/fetch_analyst_snapshot.py`).
- The API key is read from the `COINGECKO_API_KEY` environment variable at
  build time only. It never ships in client code or in this repo. An optional
  Cloudflare Worker proxy (`atlas/proxy/`) holds it as a secret for live mode.
- Solana integration is read-only throughout: Phantom connect / pasted
  address → native balance via Solana JSON-RPC, Solscan deep links, on-chain
  DEX reserves and wrapped-SOL holder data. No signing, no transfers, no
  seed phrases.

Data by [CoinGecko](https://www.coingecko.com). Not investment advice.

## Judge tour

Every demo has a **60-second judge tour** button (bottom right): it walks the tabs in judging order and states scope, snapshot date and limitations on each stop. All four demos also carry Open Graph / Twitter cards, so shared links render with the headline numbers and screenshot.
