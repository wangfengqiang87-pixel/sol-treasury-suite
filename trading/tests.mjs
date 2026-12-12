// Formula unit tests — extracts the pure functions from index.html so the
// shipped code itself is what gets tested. Run: node trading/tests.mjs
import { readFileSync } from 'node:fs';
import assert from 'node:assert';
const html = readFileSync(new URL('./index.html', import.meta.url), 'utf8');
function extract(name) {
  const start = html.indexOf('function ' + name);
  assert(start >= 0, name + ' not found');
  let depth = 0, i = html.indexOf('{', start);
  for (let j = i; j < html.length; j++) {
    if (html[j] === '{') depth++;
    if (html[j] === '}' && --depth === 0) return html.slice(start, j + 1);
  }
  throw new Error('unbalanced ' + name);
}
const bandTouchStats = eval('(' + extract('bandTouchStats').replace('function bandTouchStats', 'function') + ')');
const sizingCore = eval('(' + extract('sizingCore').replace('function sizingCore', 'function') + ')');
const hist = JSON.parse(html.match(/const PRICE_HISTORY=(\[.*?\]);/s)[1]);

// band-touch: synthetic series, two episodes
const syn = [[0, 90], [86400000, 110], [2 * 86400000, 120], [3 * 86400000, 95], [4 * 86400000, 105], [5 * 86400000, 100]];
let s = bandTouchStats(syn, 100);
assert.equal(s.episodes.length, 2); assert.equal(s.daysAbove, 4);
assert.equal(bandTouchStats(syn, 1000).episodes.length, 0);
// real snapshot: BitGo band 109.41 touched in 2 episodes, upper bands never
assert.equal(hist.length, 120);
assert.equal(bandTouchStats(hist, 109.41).episodes.length, 2);
assert.equal(bandTouchStats(hist, 114.07).episodes.length, 1);
assert.equal(bandTouchStats(hist, 220.44).episodes.length, 0);
assert.equal(bandTouchStats(hist, 109.41).fwd30.length, 2);
assert.ok(bandTouchStats(hist, 109.41).fwd30.every(v => v < 0));
// sizing: base case by hand — risk $500, stop 25% -> raw $2000, haircut score60 -> .7, conv5 -> 1.0
let z = sizingCore(50000, 1, 25, 5, 60, 50);
assert.equal(z.riskUsd, 500); assert.ok(Math.abs(z.size - 1400) < 1e-9); assert.ok(Math.abs(z.sol - 28) < 1e-9);
// cap at 50% portfolio, score 0, conv 10
z = sizingCore(10000, 5, 5, 10, 0, 100);
assert.ok(Math.abs(z.size - 5000 * 1.5) < 1e-9);
// stop 0 guard, price 0 guard
assert.equal(sizingCore(10000, 1, 0, 5, 50, 0).sol, 0);
console.log('trading/tests.mjs: all assertions passed');
