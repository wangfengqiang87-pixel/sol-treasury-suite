# Superteam submission fields — final drafts (Long Tail)

Numbers refreshed against the Analyst snapshot captured 2026-12-15 14:38 UTC:
SOL ~$55.84; 22 treasuries, 18.82M SOL, ~$1.05B, 3.16% of supply, top-3 ~72%;
8 of 22 disclose entry, all 8 underwater, −67% aggregate ($936M → ~$306M),
weighted disclosed entry ~$171, break-even ~+206%; 133 disclosed purchases,
estimated weighted buy-date price ~$193, Sep 2025 ≈ 44% of disclosed buying;
exit coverage 19.0× ($1.05B vs ~$55.3M top-15 SOL DEX pool reserves).
All links below are final: live demos on GitHub Pages, source in this repo, demo videos under `videos/` (also served via Pages).

---

## 1. Analytics, Data & Media — SOL Treasury Risk Atlas

**Title:** SOL Treasury Risk Atlas

**Tagline:** 8 of 22 treasuries disclose cost — all 8 are −67% underwater.
And the exit is 19.0× too small.

**Description:**
22 public companies hold ~18.82M SOL (~$1.05B; three balance sheets control
~72%). Only 8 of the 22 disclose what they paid — and all 8 are underwater,
−67% in aggregate ($936M reported entry → ~$306M today; weighted average
disclosed entry ~$171/SOL vs ~$56 spot, so break-even needs ~+206%). SOL
Treasury Risk Atlas turns CoinGecko's public-treasury data into that story in
one interactive page: Atlas (dual headline, concentration, risk tiers,
price-vs-entry chart), Companies (search/filter/sort, compare up to 3, CSV
export), Stress Test (drag SOL −80%…+200%, holders flip underwater in
break-even order), Deep Dive (133 disclosed purchases vs. price — estimated
weighted buy-date price ~$193, September 2025 alone ≈44% of disclosed buying;
holding history, mNAV board, wrapped-SOL holder concentration, news/insights,
exit liquidity), My Exposure (Phantom read-only or paste any Solana address;
your on-chain balance ranked against every treasury), and Share (PNG card,
Tweet Intent draft, generated 6-post X thread).

What makes this different — the exit-liquidity dimension: balance-sheet
trackers answer "what do treasuries hold and what did they pay?", including by
reconstructing undisclosed cost from SEC filings. We take the opposite
position on both axes. (1) Disclosed data only: every underwater figure is
scoped to the 8 of 22 that report entry value, and the scope travels with the
number; a reconstructed cost basis is a model, not a disclosure. (2) The exit
question filings can't answer: treasury SOL is worth 19.0× the combined
reserve of the top-15 SOL DEX pools ($1.05B vs ~$55.3M, CoinGecko Analyst
onchain megafilter) — selling just 5% of treasury SOL would roughly drain
on-chain liquidity (CEX excluded). Underwater treasuries that cannot exit
on-chain is the risk this atlas exists to show.

**How CoinGecko API is used:** public-treasury, price and market-chart
endpoints drive the live core; six Analyst endpoint families
(transaction_history ×22 entities, holding_chart, entity/mNAV, onchain
megafilter pools, top_holders/holders_chart, news/insights) drive Deep Dive
via a timestamped, provenance-labelled snapshot. The API key never ships in
client code or the repo (build-time fetch from environment variable; optional
Cloudflare Worker proxy holds it as a secret). Derived figures are labelled
as our calculations; undisclosed entry value is shown as undisclosed and
excluded from underwater counts — never estimated.

**How Solana is used:** Phantom read-only connect / pasted address → native
balance via Solana JSON-RPC `getBalance` (public-node fallbacks), ranked and
stress-tested against the treasuries, Solscan deep links for verification;
on-chain DEX pool reserves measure treasury exit capacity; wrapped-SOL holder
concentration from Solana onchain data. No signing, no transfers, no seed
phrases.

**Tech stack:** Vanilla JS single-file static site (zero build), CoinGecko
Analyst API (build-time snapshot + live public endpoints), Solana JSON-RPC,
optional Cloudflare Worker proxy, GitHub Pages.

**Links:**
- Live demo: https://wangfengqiang87-pixel.github.io/sol-treasury-suite/atlas/
- GitHub: https://github.com/wangfengqiang87-pixel/sol-treasury-suite/tree/main/atlas
- Video (≤3 min): https://wangfengqiang87-pixel.github.io/sol-treasury-suite/videos/atlas-demo.mp4

---

## 2. Trading & Financial Markets — Treasury Overhang Desk

**Title:** Treasury Overhang Desk

**Tagline:** The exit is 19.0× smaller than the overhang. Size positions with
the ceiling in view.

**Description:**
22 public companies hold 18.82M SOL (3.16% of supply, ~$1.05B). The 8 that
disclose entry value are all underwater (−67% aggregate, weighted entry
~$171/SOL vs ~$56 spot), and the top-15 SOL DEX pools hold only ~$55.3M of
reserves. Every rally runs into trapped holders' break-even bands
($109–$220). Treasury Overhang Desk turns that overhang into a trader's
numbers: Overhang dashboard (exit coverage 19.0×, share of supply, top-3
concentration ~72%, a transparent overhang score with published formula, and
a sell-simulation slider), Resistance Bands (each disclosed holder's
break-even price as a resistance band; drag the SOL price and watch how many
holders unlock, how much SOL that frees, and how it compares to pool
reserves), mNAV Desk (9 holders with mNAV data, discount/pure-play filters,
and a calculator: capital → shares → SOL exposure → effective $/SOL →
revaluation), Position Sizing (risk budget / stop / conviction sliders with
an overhang haircut whose formula is published, scenario table −50%…+206%,
read-only wallet balance vs. suggested size), and a Paper Decision Log
(buy/watch/avoid/trim with rationale and invalidation, JSON/CSV export).
Methodology and honest labels throughout: 14 holders disclose no entry and
get no band — never estimated; exit coverage is on-chain only (CEX
excluded); not investment advice.

**How CoinGecko API is used:** public-treasury + price endpoints for the live
core; Analyst transaction_history (break-even bands), entity/mNAV,
onchain megafilter pools (exit coverage) and holding_chart via a timestamped,
provenance-labelled snapshot. Key stays server-side / build-time only.

**How Solana is used:** on-chain DEX pool reserves measure exit capacity;
Phantom read-only / pasted address → Solana JSON-RPC balance compared against
suggested position size; Solscan deep links. No signing, no transfers.

**Tech stack:** Vanilla JS single-file static site, CoinGecko Analyst API
snapshot + live public endpoints, Solana JSON-RPC, GitHub Pages.

**Links:**
- Live demo: https://wangfengqiang87-pixel.github.io/sol-treasury-suite/trading/
- GitHub: https://github.com/wangfengqiang87-pixel/sol-treasury-suite/tree/main/trading
- Video (≤3 min): https://wangfengqiang87-pixel.github.io/sol-treasury-suite/videos/trading-demo.mp4

---

## 3. Consumer Apps — Break-Even Buddy

**Title:** Break-Even Buddy

**Tagline:** Public companies bought SOL at ~$171 on average — and all 8 that
disclose cost are underwater. How does your bag compare?

**Description:**
Break-Even Buddy is a friendly companion for ordinary SOL holders, built on
the official weekly-wallet-digest idea with a treasury twist. Paste a Solana
address (read-only on-chain balance), connect Phantom, or just type your
amount and average buy price: Buddy shows your break-even distance in plain
language ("SOL needs +144% to reach $140"), unrealized P/L, a progress
meter, and your entry price ranked bar-by-bar against the 8 public companies
that disclose SOL cost (weighted average ~$171, −67% underwater in
aggregate). Weekly Digest generates a plain-language digest — 7-day SOL move,
your bag's weekly change, break-even status vs. the treasuries, and the
week's Solana headlines — copyable/downloadable, with a 90-day price chart
marking your break-even and the $171 treasury average. Alerts lets you set
price levels (your break-even, treasury average, halfway back, 2×) and
simulate the price with a slider to see exactly when each would fire —
honestly labelled as local simulation, no push service connected. What-If
slides −80%…+300% scenarios with your bag and the 8 treasuries revalued side
by side. Share makes a 1200×675 PNG card and caption with the honest 8-of-22
disclosure scope attached.

**How CoinGecko API is used:** public-treasury (disclosed entry values),
price/market-chart, and Analyst news/insights for the digest, via a
timestamped snapshot plus live public-endpoint refresh. Key never ships in
client code.

**How Solana is used:** Phantom read-only connect / pasted address → native
balance via Solana JSON-RPC with public-node fallbacks; Solscan deep links.
No signing, no transfers, no seed phrases.

**Tech stack:** Vanilla JS single-file static site, CoinGecko Analyst API
snapshot + live public endpoints, Solana JSON-RPC, GitHub Pages.

**Links:**
- Live demo: https://wangfengqiang87-pixel.github.io/sol-treasury-suite/consumer/
- GitHub: https://github.com/wangfengqiang87-pixel/sol-treasury-suite/tree/main/consumer
- Video (≤3 min): https://wangfengqiang87-pixel.github.io/sol-treasury-suite/videos/consumer-demo.mp4

---

## 4. AI Agents — DAT Watch Agent

**Title:** DAT Watch Agent

**Tagline:** Set a policy. The agent watches all 22 SOL treasuries and drafts
the memo — every number with its endpoint, value and formula.

**Description:**
DAT Watch Agent is an autonomous monitor for the 22 public companies holding
SOL on their balance sheets (digital-asset treasuries). You set a policy —
holding-change, mNAV-discount, exit-liquidity-coverage, break-even-band,
underwater-depth and concentration thresholds — and the agent checks every
treasury against it, logs every tool call, and drafts a severity-ranked
action memo where every conclusion carries its endpoint, value and formula.
At the refreshed snapshot it surfaces, among others: 8 of 22 disclose cost
and all 8 are −67% underwater (weighted entry ~$171 vs ~$56 spot), exit
coverage 19.0× ($1.05B treasury SOL vs ~$55.3M top-15 DEX pool reserves),
and top-3 concentration ~72%. Scenario Lab injects simulated events (a
treasury buys/sells, price jumps, pool reserves move — all labelled
SIMULATED) so you can watch the agent react; triggered portfolio-level rules
produce unsigned Squads rebalance-proposal drafts (JSON, `DRAFT_UNSIGNED`)
for a human to review and sign — the agent never executes. Run Log exports
every run (policy, checks, triggers, timestamp) as JSON. Deterministic rule
engine, numbers grounded in CoinGecko data, methodology and limits published
in-page. Unlike a dashboard, it acts on a policy: monitor → evaluate → memo
→ proposal draft.

**How CoinGecko API is used:** Analyst public-treasury entity/mNAV,
transaction_history, onchain megafilter pools (exit coverage) and price data
via a timestamped, provenance-labelled snapshot; live public-endpoint refresh
when reachable. Key stays build-time/server-side only.

**How Solana is used:** on-chain DEX reserves for exit-coverage checks,
Solana JSON-RPC slot/balance reads (read-only), Squads multisig proposal
drafts for human signing. No signing, no transfers, no seed phrases.

**Tech stack:** Vanilla JS single-file static site, deterministic rule
engine, CoinGecko Analyst API snapshot + live public endpoints, Solana
JSON-RPC, GitHub Pages.

**Links:**
- Live demo: https://wangfengqiang87-pixel.github.io/sol-treasury-suite/agents/
- GitHub: https://github.com/wangfengqiang87-pixel/sol-treasury-suite/tree/main/agents
- Video (≤3 min): https://wangfengqiang87-pixel.github.io/sol-treasury-suite/videos/agents-demo.mp4

## Round 4/5 additions (push-day changelog, 2026-12-12)

- All four demos: 60-second judge tour button + Open Graph/Twitter cards.
- Consumer: read-only SPL token-account reading via Solana JSON-RPC `getTokenAccountsByOwner` (no signing).
- Agents: `agents/mcp-tools.json` tool manifest; `.github/workflows/daily-diff.yml` ready to enable the daily snapshot+diff (latest-diff.json appears after the second run).
- Numbers superseded by the 2026-12-15 refresh at the top of this file.

## Round 5/6 additions (live, refreshed 2026-12-15)

- Trading: **live exit slippage simulator** (Position Sizing tab) — constant-product
  AMM vs top-15 DEX pool reserves ($55.3M snapshot); $1M/$10M/$50M/$100M presets show
  price impact and actual proceeds; read-only wallet (`getBalance`, 3-endpoint
  failover, no signing) compared against sell size and suggested size.
- Agents: **Run live in your browser** — real client-side execution: public CoinGecko
  price fetch first (labelled snapshot fallback $55.84), streamed step log checking
  all 22 treasuries (timestamp/endpoint/value/formula), memo + downloadable JSON step
  log. Threshold changes really change findings. `mcp-tools.json` = manifest only,
  no hosted server claimed.
- Atlas: **Copy X thread** — generated 6-post thread, whole-thread and per-post copy,
  8-of-22 scope throughout; **embed generator** with width/height/theme.
- Consumer: **break-even milestones** ($75/$100/$150/entry, rally-needed per level)
  and **weekly digest .ics** (Monday 09:00 recurring calendar reminder) + copy weekly
  digest.
- Refreshed 2026-12-15: −67% (8 of 22 disclose), 19.0× exit coverage, $55.3M top-15
  reserves, SOL $55.84 snapshot 2026-12-15.
