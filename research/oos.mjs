// Out-of-sample score of the plain and the pulled forecast for the next 12 hours of own moves, samples or simulated.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { writeFileSync } from 'node:fs';
import { hourAt } from './campaign/tools/engine.mjs'; import { readSamples } from './campaign/tools/backtest.mjs'; import { makePath } from './gen.mjs';
import { createVolatility, barVariance } from './v/bl/volatility.js'; import { readPair } from './v/bl/pair.js'; import { SYMBOLS } from './v/bl/universe.js'; import { driftAhead } from './v/bl/drift-phases.js';
const A = isMainThread ? process.argv.slice(2) : workerData.a, [out, N, s0, pj] = A;
if (isMainThread) { const R = (await Promise.all([0, 1, 2, 3].map(j => new Promise(ok => new Worker(new URL(import.meta.url), { workerData: { j, a: A } }).once('message', ok))))).flat().sort((a, b) => a.p - b.p); writeFileSync(out, JSON.stringify(R)); }
else { const S = pj === 'samples' ? readSamples('./campaign/data/samples') : null, res = [];
  for (let p = workerData.j; p < +N; p += 4) { const m = S ? S[p] : makePath(+s0 + p, 336, JSON.parse(pj)).market, vol = createVolatility(); let last = null, oldD = null, carried = false; const rows = []; let open = null, lo = null;
    for (let k = 0; k < 504; k++) { const h = hourAt(m, k), lp = SYMBOLS.map(s => Math.log(h.bars[s].c)), op = SYMBOLS.map(s => Math.log(h.bars[s].o)), filled = SYMBOLS.some(s => h.bars[s].filled);
      if (open && k === open.k + 1) open.o = op; if (open && k === open.k + 13) { open.y = op.map((x, i) => x - open.o[i]); rows.push(open); open = null; }
      if (last) { const gaps = SYMBOLS.map((s, i) => Math.log(h.bars[s].o_depth[0] / oldD[i])).sort((a, b) => a - b), gap = (gaps[3] + gaps[4]) / 2, agree = gaps.filter(x => Math.abs(x - gap) < .002).length;
        vol.push((h.t / 3600000) % 24, lp.map((x, i) => x - last[i]), SYMBOLS.map((s, i) => { const b = h.bars[s]; return barVariance(Math.log(b.o), Math.log(b.h), Math.log(b.l), lp[i], last[i]); }), !filled && !carried, Math.abs(gap) > .1 && agree >= 6 ? Math.sign(gap) : 0); }
      last = lp; oldD = SYMBOLS.map(s => h.bars[s].c_depth[0]); carried = filled;
      if (k >= 167 && (k - 167) % 12 === 0 && k + 13 < 504) { for (let q = 0; q < 3; q++) vol.fit(); const L = readPair(vol).link, f = driftAhead(vol, L); open = { k, plain: [...f.plain], pulled: [...f.pulled], own: [...vol.own], beta: [...vol.beta], mk: vol.market, st: vol.stress[vol.n - 1] }; } }
    res.push({ p, rows }); }
  parentPort.postMessage(res); }
