// Head's volatility fit on simulated paths, in parallel: node dumpw.mjs OUT N SEED '{}'
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { writeFileSync } from 'node:fs';
import { hourAt } from './campaign/tools/engine.mjs';
import { createVolatility, barVariance } from './campaign/strategy/volatility.js';
import { SYMBOLS } from './campaign/strategy/universe.js';
import { makePath } from './gen.mjs';
if (isMainThread) { const [out, N, s0, pj] = process.argv.slice(2);
  const A = (await Promise.all([0, 1, 2, 3].map(j => new Promise(ok => new Worker(new URL(import.meta.url), { workerData: { j, N: +N, s0: +s0, pj } }).once('message', ok))))).flat().sort((a, b) => a.id - b.id); writeFileSync(out, JSON.stringify(A)); }
else { const { j, N, s0, pj } = workerData, res = [], R = x => +x.toPrecision(6);
  for (let i = j; i < N; i += 4) { const { market: m, truth: T } = makePath(s0 + i, 336, JSON.parse(pj || '{}')), vol = createVolatility(); let last = null, oldD = null, carried = false;
    for (let k = 0; k < 504; k++) { const h = hourAt(m, k), lp = SYMBOLS.map(s => Math.log(h.bars[s].c)), filled = SYMBOLS.some(s => h.bars[s].filled);
      if (last) { const gaps = SYMBOLS.map((s, i) => Math.log(h.bars[s].o_depth[0] / oldD[i])).sort((a, b) => a - b), gap = (gaps[3] + gaps[4]) / 2, agree = gaps.filter(g => Math.abs(g - gap) < 0.002).length, edge = Math.abs(gap) > 0.1 && agree >= 6 ? Math.sign(gap) : 0;
        vol.push((h.t / 3600000) % 24, lp.map((x, i) => x - last[i]), SYMBOLS.map((s, i) => { const b = h.bars[s]; return barVariance(Math.log(b.o), Math.log(b.h), Math.log(b.l), lp[i], last[i]); }), !filled && !carried, edge); }
      last = lp; oldD = SYMBOLS.map(s => h.bars[s].c_depth[0]); carried = filled; }
    for (let q = 0; q < 6; q++) vol.fit(); const n = vol.n;
    res.push({ id: i, n, r: [...vol.r.slice(0, n * 8)].map(R), iv: [...vol.iv.slice(0, n * 8)].map(R), mv: [...vol.mv.slice(0, n)].map(R), beta: [...vol.beta], own: [...vol.own], market: vol.market, ok: [...vol.ok.slice(0, n)], stress: [...vol.stress.slice(0, n)], lift: [...vol.lift.slice(0, n)].map(R), tau: T.tau, rev: T.revOn }); }
  parentPort.postMessage(res); }
