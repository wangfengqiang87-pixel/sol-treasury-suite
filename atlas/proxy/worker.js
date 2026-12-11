// Optional live-mode proxy for SOL Treasury Risk Atlas (Cloudflare Worker).
// The CoinGecko Analyst key lives ONLY as a Worker secret:
//   wrangler secret put COINGECKO_API_KEY
// The static site itself ships a timestamped Analyst snapshot and needs no
// key; deploy this only if you want live Analyst endpoints in the browser.
// Allowlist: read-only GETs used by the Atlas. No key ever reaches the client.
const ALLOW = [
  /^\/companies\/public_treasury\/solana$/,
  /^\/public_treasury\/[\w-]+(\/transaction_history)?$/,
  /^\/public_treasury\/[\w-]+\/solana\/holding_chart$/,
  /^\/onchain\/pools\/megafilter$/,
  /^\/onchain\/networks\/solana\/tokens\/[\w]+\/(top_holders|holders_chart)$/,
  /^\/onchain\/wallets\/[\w]+\/(balances|pnl)$/,
  /^\/(news|insights)$/,
];
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname.replace(/^\/api/, "");
    if (req.method !== "GET" || !ALLOW.some((r) => r.test(path))) {
      return new Response("Not allowed", { status: 403 });
    }
    const upstream = "https://pro-api.coingecko.com/api/v3" + path + url.search;
    const res = await fetch(upstream, {
      headers: { "x-cg-pro-api-key": env.COINGECKO_API_KEY, accept: "application/json" },
      cf: { cacheTtl: 300, cacheEverything: true },
    });
    const headers = new Headers(res.headers);
    headers.set("access-control-allow-origin", "*");
    headers.set("cache-control", "public, max-age=300");
    return new Response(res.body, { status: res.status, headers });
  },
};
