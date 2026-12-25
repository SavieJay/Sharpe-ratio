import { readSamples } from './campaign/tools/backtest.mjs';
import { hourAt } from './campaign/tools/engine.mjs';
import { createVolatility, barVariance } from './campaign/strategy/volatility.js';
import { readPair } from './campaign/strategy/pair.js';
import { SYMBOLS } from './campaign/strategy/universe.js';
import { writeFileSync } from 'node:fs'; import { readBlocks } from './blocks.mjs';
const ms = readSamples('./campaign/data/samples'), out = [];
for (const m of ms) {
  const vol = createVolatility(); let last = null, oldD = null, carried = false;
  for (let k = 0; k < 504; k++) {
    const h = hourAt(m, k); const lp = SYMBOLS.map(s => Math.log(h.bars[s].c));
    const filled = SYMBOLS.some(s => h.bars[s].filled);
    if (last) {
      const gaps = SYMBOLS.map((s, i) => Math.log(h.bars[s].o_depth[0] / oldD[i])).sort((a, b) => a - b), gap = (gaps[3] + gaps[4]) / 2;
      const agree = gaps.filter(g => Math.abs(g - gap) < 0.002).length, edge = Math.abs(gap) > 0.1 && agree >= 6 ? Math.sign(gap) : 0;
      const r = lp.map((x, i) => x - last[i]);
      const v = SYMBOLS.map((s, i) => { const b = h.bars[s]; return barVariance(Math.log(b.o), Math.log(b.h), Math.log(b.l), lp[i], last[i]); });
      vol.push((h.t / 3600000) % 24, r, v, !filled && !carried, edge);
    }
    last = lp; oldD = SYMBOLS.map(s => h.bars[s].c_depth[0]); carried = filled;
  }
  for (let q = 0; q < 6; q++) vol.fit();
  const n = vol.n, pr = readPair(vol); vol.n = n; const bl = readBlocks(vol, pr.link).map(b => ({ s: b.stressed, h: b.hours, o: b.odds, sc: [...b.score], I: [...b.info] }));
  out.push({ bl, n, r: [...vol.r.slice(0, n * 8)], iv: [...vol.iv.slice(0, n * 8)], mv: [...vol.mv.slice(0, n)], beta: [...vol.beta], own: [...vol.own], market: vol.market, stressed: vol.stressed, profile: vol.profile, ok: [...vol.ok.slice(0, n)], stress: [...vol.stress.slice(0, n)], lift: [...vol.lift.slice(0, n)], v: [...vol.v.slice(0, n * 8)], link: pr.link, pw: pr.weight, move: pr.move });
}
writeFileSync('fitb.json', JSON.stringify(out));
console.log(SYMBOLS.join(), out.map(o => [o.link.toFixed(2), o.pw.toFixed(2), (o.stress.reduce((a, b) => a + b, 0) / o.n).toFixed(2), Math.sqrt(o.market * 1e8).toFixed(0), Math.sqrt(o.own[5] * 1e8).toFixed(0), o.stressed.toFixed(2)].join(' ')).join('\n'));
