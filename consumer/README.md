# Break-Even Buddy

**Public companies bought SOL at ~$171 on average. All 8 that disclose cost
are underwater (−67% in aggregate). How does your bag compare?**

Break-Even Buddy is a friendly consumer companion for ordinary SOL holders,
built for the CoinGecko × Superteam “Long Tail” hackathon (Consumer Apps
track — the official *weekly wallet digest* idea, with a treasury twist).
Paste a wallet or type in your bag, and Buddy tells you — in plain language —
how far you are from break-even, whether you bought cheaper than the
corporate treasuries, and what happened this week.

## What it does

- **My Break-Even** — paste a Solana address (read-only on-chain balance) or
  connect Phantom, or simply type amount + average buy price. You get your
  break-even distance (“SOL needs +144% to reach $140”), unrealized P/L, a
  progress meter, and your entry price ranked bar-by-bar against the 8 public
  companies that disclose SOL cost.
- **Weekly Digest** — a generated plain-language digest: 7-day SOL move, your
  bag's weekly change, break-even status vs. the treasuries, and the week's
  Solana headlines. Copy or download it. Includes a 90-day price chart with
  your break-even and the $171 treasury average marked.
- **Alerts** — set price levels (your break-even, treasury average, halfway
  back, 2×) and simulate the price with a slider to see exactly when each
  alert would fire. Honestly labeled: this demo simulates locally, no push
  service is connected.
- **What-If** — slide −80%…+300% scenarios; your bag and the 8 treasuries
  revalue side by side in one table.
- **Share** — a 1200×675 PNG share card and caption with the honest
  8-of-22 disclosure scope included, plus one-tap Post on X.

## How CoinGecko API is used

| Endpoint | Role in Buddy |
|---|---|
| `GET /companies/public_treasury/solana` | Core dataset: 22 public SOL holders; the 8 that disclose entry value drive every treasury comparison ($936M reported entry → ~$306M at snapshot, weighted average entry ~$171/SOL) |
| `GET /simple/price?ids=solana` | Live SOL price + 24h change on load, with a labeled snapshot fallback |
| `GET /coins/solana/market_chart` | Daily closes for the 7-day digest move and the 90-day chart |
| `GET /news` (Analyst) | Solana headlines in the weekly digest |
| `GET /insights` (Analyst) | Solana insights in the weekly digest |

Analyst data is captured at build time into a timestamped snapshot with
per-endpoint provenance; the API key never ships in client code. Derived
figures (entry per SOL, break-even %, P/L) are labeled as derived, and the
8-of-22 disclosure scope travels with every underwater claim — the other 14
holders are never reconstructed or guessed.

## How Solana is used

- **Wallet balance reading:** Solana JSON-RPC `getBalance` against three
  public mainnet nodes with automatic fallback — paste any address, no
  account needed.
- **Phantom connect:** optional read-only connection to fetch your public
  key, then the same balance read. Buddy never requests a seed phrase, never
  signs, and never sends transactions.
- A balance alone cannot reveal what you paid, so average buy price is your
  own input and is labeled as such.

## Run it

Single static file, zero build step:

```bash
cd consumer
python3 -m http.server 8000
# open http://localhost:8000
```

Or open `index.html` directly — the embedded snapshot keeps every tab
working offline; live price and wallet reads activate when online.

## Data honesty & limitations

- Treasury disclosures can lag trades; reported entry value may aggregate
  purchases at different times, so average entry is an approximation.
- Alerts are a local simulation in this demo, not real push notifications.
- Snapshot figures are as of the capture date shown in the UI; live price
  refreshes on load when reachable.
- **Not financial advice.** Break-even math is arithmetic, not a prediction.

Data by [CoinGecko](https://www.coingecko.com).

## Round 2 (2026-12-12)
- Alerts now check the live SOL price on page open and every 60s while open (snapshot fallback labelled). Optional browser Notification, once per alert per day, stored locally. No server — closing the page pauses the watch. Simulator remains separate practice.

## Round 5 (2026-12-12) — milestones + weekly .ics
- **Break-even milestones** (My Break-Even tab): progress bar from current price to
  your entry with $75/$100/$150/entry markers, each labelled with the rally still
  needed and your bag P/L at that level; treasury scale (−67%, ~$171 weighted
  entry, 8 of 22 disclose) shown alongside.
- **Weekly digest .ics** (Weekly Digest tab): downloads a calendar file (pure
  frontend Blob) for a recurring Monday 09:00 break-even check, with your current
  progress in the event description; **Copy weekly digest** copies the digest text.
