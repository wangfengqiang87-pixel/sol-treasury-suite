# Treasury Overhang Desk

A trading desk that turns public-company SOL treasury overhang into a trader's numbers:
break-even resistance bands, mNAV equity discounts, overhang-aware position sizing, and a
paper decision log. Built for the CoinGecko × Superteam **Long Tail** hackathon,
**Trading & Financial Markets** track ("help traders, LPs and treasuries find, size,
execute and manage positions … risk dashboards").

**The headline:** 22 public companies hold 18.82M SOL (3.16% of supply, ~$1.05B).
The 8 that disclose entry value are **all underwater** (aggregate −67%, weighted entry
~$171/SOL vs ~$56 spot). Top-15 SOL DEX pools hold only ~$55.3M of reserves — the exit is
**19.0× smaller than the overhang**. Every rally runs into trapped holders' break-even
bands ($109–$220). This desk sizes positions with that ceiling in view.

## Run it

Single static file, zero build step:

```bash
cd trading && python3 -m http.server 8000
# open http://localhost:8000
```

Or open `index.html` directly — the Analyst snapshot is embedded, and the page upgrades
itself to live public-endpoint data when CoinGecko is reachable (badge in the header
always says which mode you are in).

## What it does

1. **Overhang** — conclusion-first dashboard: exit coverage, share of supply, top-3
   concentration (72%), disclosed underwater fraction, a published-formula overhang
   score, and a sell-off simulator (what selling x% of treasury SOL means vs. pool
   reserves and 24h volume).
2. **Resistance Bands** — each disclosing company's break-even price as a band; drag the
   simulated SOL price to see which holders unlock and how much supply that frees.
3. **mNAV Desk** — 9 companies with CoinGecko mNAV; discount/premium filters and a
   calculator (capital → shares → SOL exposure → effective $/SOL → re-rating value).
   Forward Industries trades at 0.44× its treasury value.
4. **Position Sizing** — risk-budget sizing with an overhang haircut and conviction
   multiplier, scenario table (−50% … +206% aggregate break-even rally), and read-only
   Solana wallet balance (Phantom connect or paste any address) compared to suggested size.
5. **Decision Log** — paper Buy/Watch/Avoid/Trim journal with thesis + invalidation,
   stored in localStorage, exportable as JSON/CSV.
6. **Methodology** — every formula and every caveat, in the page.

## How CoinGecko API is used

| Endpoint | Plan | Used for |
|---|---|---|
| `GET /companies/public_treasury/solana` | Public (live refresh) + snapshot | 22 companies, holdings, disclosed entry value, share of supply → bands, concentration, underwater math |
| `GET /simple/price?ids=solana` | Public (live refresh) | SOL spot + 24h change driving every valuation |
| `GET /public_treasury/{entity}` | Analyst (snapshot) | mNAV, SOL per share, treasury asset value per share for 9 companies |
| `GET /onchain/pools/megafilter` | Analyst (snapshot) | Top-15 SOL pool reserves + 24h volume (34 pools scanned) → exit coverage |

Analyst data was captured at build time into `data/analyst-snapshot.json` (with
`captured_at` and per-endpoint `sources` provenance) and embedded in the page.
**The API key never ships in client code or this repo** — it stays in a server-side
environment variable used only by the snapshot fetch script.

## How Solana is used

- **Read-only wallet balance** via public Solana JSON-RPC `getBalance` (three endpoints
  with failover): connect Phantom (read-only, no signing) or paste any address. The
  balance feeds the sizing tab — current SOL vs. suggested size, and your share of all
  treasury SOL. Solscan deep link included.
- **On-chain liquidity context**: the exit-coverage math is grounded in real Solana DEX
  pool reserves from CoinGecko's onchain megafilter.
- No transactions, no signing, no seed phrase — ever.

## Methodology & honesty

- Break-even = disclosed entry value ÷ holdings. Only **8 of 22** companies disclose;
  the other 14 (including the largest holder) get **no band** — cost is never
  reconstructed or guessed. Two exited holders (0 SOL) are excluded from active counts.
- Exit coverage measures **on-chain exit only**: DEX reserves are two-sided and CEX
  depth is excluded; the UI says so wherever the number appears.
- Implied share price = mNAV × treasury asset value per share — a derived figure,
  labelled as such, not a market quote. Galaxy Digital and Lion Group mNAV reflects
  non-SOL businesses and is flagged.
- Overhang score and sizing haircut are published heuristics for risk sizing and
  journaling. **Not investment advice.**

## Relationship to our Analytics entry

Same underlying CoinGecko treasury dataset, different product: the Analytics entry
(SOL Treasury Risk Atlas) is an insight dashboard for readers; this desk is a decision
tool for traders — bands, discount math, sizing, and a decision journal. No shared UI,
no shared copy.

## Data

- `data/analyst-snapshot.json` — Analyst snapshot with provenance (shared capture with
  the Analytics entry's data layer).
- Snapshot capture: 2026-12-15 (see `captured_at` in the JSON and the in-page badge).

Data: [CoinGecko API](https://www.coingecko.com/en/api). Not investment advice.

## Round 2 (2026-12-12)
- Band-touch history: 120 daily closes (CoinGecko market chart, snapshot 2026-12-15) vs the 8 disclosed break-even bands. Only 3 touch episodes (BitGo ×2, WIZE ×1); upper six bands never touched. Forward +7/+14/+30d returns shown per episode, labelled descriptive (n=3), not a backtested signal.
- Formula unit tests: `node trading/tests.mjs` extracts `bandTouchStats`/`sizingCore` from the shipped HTML and asserts against synthetic + snapshot data.

## Round 5 (2026-12-12) — live exit slippage simulator
- **Live exit slippage simulator** (Position Sizing tab): constant-product (x·y=k) AMM
  simulation against the top-15 SOL DEX pools (combined reserve $55.3M, 2026-12-15
  snapshot, modelled two-sided). Presets/slider for $1M/$10M/$50M/$100M sells show
  price impact %, actual proceeds, average fill vs $55.84 spot, post-trade marginal
  price and slippage shortfall — assumptions (CLMM/fees/MEV/CEX excluded) stated in-page.
- Read-only wallet exposure (public Solana JSON-RPC `getBalance`, three-endpoint
  failover, no signing) is compared in the simulator against the sell size and the
  suggested position size.
