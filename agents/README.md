# DAT Watch Agent

An autonomous monitor for the 22 public companies holding SOL on their balance sheets (digital-asset
treasuries, DATs). You set a policy — holding-change, mNAV discount, exit-liquidity coverage,
break-even band, underwater depth, concentration — and the agent checks every treasury against it,
logs every tool call, and drafts an action memo where **every number carries its endpoint, value and
formula**. Triggered rules also produce unsigned Squads rebalance-proposal drafts for a human to
review and sign.

Built for the CoinGecko × Superteam **Long Tail** hackathon, **AI Agents** track.

> Sibling entries by the same author in other tracks: *SOL Treasury Risk Atlas* (Analytics — insight
> dashboard), *Treasury Overhang Desk* (Trading — sizing desk), *Break-Even Buddy* (Consumer —
> personal digest). This one is different in kind: it **acts on a policy** — monitor → evaluate →
> memo → proposal draft — instead of presenting a dashboard.

## Run it (judges: 30 seconds)

No build step, no dependencies, no API key in the browser.

```bash
# option A: just open the file
open index.html            # macOS; or double-click it

# option B: serve it
python3 -m http.server 8000
# then visit http://localhost:8000
```

Then: **Agent Console → set policy thresholds → ▶ Run agent** → read the **Action Memo**,
inspect the **Run Log**, inject events in **Scenario Lab**, export **Proposals** JSON.

## Autonomous daily check (snapshot + diff + hash-chained run history)

`snapshot.py` fetches the same public CoinGecko endpoints the page uses
(no key), writes `runs/YYYY-MM-DD.json`, and diffs against the previous
run into `runs/latest-diff.json` — holding changes, new/removed
companies, price and exit-coverage deltas, policy triggers that would
fire. The Run Log tab renders "last check vs this check" from that file;
the seed run 2026-12-11 is in `runs/` and nothing is backfilled. Each run carries a SHA-256
`entry_hash` committing to the previous run's hash — editing an old run
breaks the chain. Verify any time:

```bash
python3 snapshot.py --verify        # hash-chain check over runs/
python3 snapshot.py --dry-run       # compute today's snapshot+diff, write nothing
```

Scheduled daily 00:30 UTC via GitHub Actions
(`.github/workflows/daily-diff.yml`, live since 2026-12-12; scheduled runs
landed 2026-12-12, 13 and 14 and committed back to `runs/`). "Autonomous"
= scheduled snapshot + diff only: no trading, no signing, no LLM in the loop.

To rebuild the embedded snapshot from `data/agent-snapshot.json`:

```bash
python3 build.py
```

## How CoinGecko API is used

Build-time snapshot (captured 2026-12-15, Analyst plan, key kept server-side at build time only —
never in this repo or the browser), derived into `data/agent-snapshot.json`:

| Endpoint | What the agent uses it for |
|---|---|
| `GET /companies/public_treasury/solana` | The 22 watched treasuries, total SOL, treasury value |
| `GET /public_treasury/{entity}/transaction_history` | Latest disclosed buy/sell per company; weighted break-even from disclosed buy values (12 of 22 have disclosed buy values) |
| `GET /public_treasury/{entity}` | mNAV, SOL per share |
| `GET /onchain/pools/megafilter` | Top-15 SOL DEX pool reserves → exit-liquidity coverage (19.0× at capture) |
| `GET /simple/price` (public, live refresh button) | Current SOL price; failure keeps snapshot and says so |

Every memo finding prints its endpoint and formula, e.g.
`exit coverage = Σ treasury value ÷ Σ top-15 pool reserves`.

## How Solana is used

- **Read-only mainnet RPC** (`getSlot`) from the Console — proves chain liveness next to the data,
  with honest failure reporting.
- **Squads proposal drafts**: triggered rules generate unsigned rebalance-proposal JSON addressed to
  a Squads multisig (program `SQDS4ep65T869zMMBKyuUq6aD6EgTu8psMjkvj52pCf`), embedding the trigger,
  provenance and `requires_human_signature: true`, `auto_execute: false`.
- The agent holds **no keys**, signs nothing, executes nothing. A human reviews and signs in Squads.

## How the agent decides

Deterministic rule engine — no LLM in the decision loop. Same policy + same data ⇒ same memo,
reproducible from the exported run log. Six rules, each toggleable with its own threshold:
holding-change %, mNAV discount, exit coverage, break-even band proximity, underwater depth,
top-3 concentration.

## Honesty & limitations

- Only **12 of 22** companies have disclosed buy values in transaction history; break-even/underwater rules cover those 12 and the
  memo says so. Undisclosed costs are never reconstructed or invented.
- Disclosed transactions lag reality (filings / press releases).
- Exit coverage counts on-chain DEX reserves only, not CEX depth.
- Scenario Lab injections are simulations, labelled **SIMULATED** in memo, log and proposals.
- Not investment advice.

## Files

- `index.html` — the whole agent (single file, snapshot embedded)
- `template.html` + `build.py` — rebuild `index.html` from the snapshot
- `data/agent-snapshot.json` — derived snapshot with capture timestamp
- `mcp-tools.json` — MCP-style tool manifest (treasury_overview / exit_coverage / company_memo / daily_diff / policy_check) describing the agent's reproducible checks; manifest only, no hosted server, no key required by callers
- `runs/` — hash-chained daily snapshots; `latest-diff.json` appears after the second scheduled run (GitHub Actions, `.github/workflows/daily-diff.yml`), nothing backfilled

## Round 5 (2026-12-12) — run live in your browser
- **Run live in your browser** (Agent Console): the run really executes client-side —
  it first fetches the public CoinGecko SOL price endpoint (no key; on failure it
  degrades to the labelled 2026-12-15 snapshot price $55.84, never faked as live),
  then streams a step log checking each of the 22 treasuries one by one (real
  timestamps, endpoint, value, formula per step), evaluates the policy rules, and
  drafts the memo. Change any threshold and re-run — findings recompute for real.
- Memo download now includes **JSON with the full step log** (policy, price source,
  per-company checks) alongside the Markdown memo.
- `mcp-tools.json` remains a **manifest only** — no hosted MCP server is claimed;
  the verifiable live execution is the in-browser run.
