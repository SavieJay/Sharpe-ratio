import { readSamples } from './campaign/tools/backtest.mjs'; import { hourAt } from './campaign/tools/engine.mjs'; import { writeFileSync } from 'node:fs';
const S=['CBBTC','FARTCOIN','JITOSOL','POPCAT','RAY','SOL','WETH','WIF']; const out=[];
for(const m of readSamples('./campaign/data/samples')){ const o=[],c=[],p=[],f=[]; for(let k=0;k<504;k++){ const h=hourAt(m,k); o.push(S.map(s=>Math.log(h.bars[s].o_depth[0]))); c.push(S.map(s=>Math.log(h.bars[s].c_depth[0]))); p.push(S.map(s=>Math.log(h.bars[s].c))); f.push(S.some(s=>h.bars[s].filled)?1:0);} out.push({o,c,p,f}); }
writeFileSync('depth.json',JSON.stringify(out));
