// br.mjs out K seed prior|samples : per hour and symbol, log prices o h l c and previous close, to test what a bar says about its own hour
import { writeFileSync } from 'node:fs'; import { hourAt } from './campaign/tools/engine.mjs'; import { readSamples } from './campaign/tools/backtest.mjs'; import { makePath } from './gen.mjs';
import { createVolatility, barVariance } from './campaign/strategy/volatility.js'; import { SYMBOLS } from './campaign/strategy/universe.js';
const [out,K,s0,pj]=process.argv.slice(2), smp=pj==='samples'?readSamples('./campaign/data/samples'):null, R=[];
for(let q=0;q<(smp?32:+K);q++){ const m=smp?smp[q]:makePath(+s0+q,336,JSON.parse(pj)).market; const vol=createVolatility(); let last=null,oldD=null,carried=false; const B=[];
  for(let k=0;k<504;k++){ const h=hourAt(m,k),lp=SYMBOLS.map(s=>Math.log(h.bars[s].c)),filled=SYMBOLS.some(s=>h.bars[s].filled);
    if(last){ const gaps=SYMBOLS.map((s,i)=>Math.log(h.bars[s].o_depth[0]/oldD[i])).sort((a,b)=>a-b),gap=(gaps[3]+gaps[4])/2,agree=gaps.filter(g=>Math.abs(g-gap)<.002).length,edge=Math.abs(gap)>.1&&agree>=6?Math.sign(gap):0;
      vol.push((h.t/36e5)%24,lp.map((x,i)=>x-last[i]),SYMBOLS.map((s,i)=>{const b=h.bars[s];return barVariance(Math.log(b.o),Math.log(b.h),Math.log(b.l),lp[i],last[i]);}),!filled&&!carried,edge); B.push(SYMBOLS.map((s,i)=>{const b=h.bars[s];return [b.o,b.h,b.l,b.c].map(x=>+(Math.log(x)-last[i]).toFixed(8));})); }
    last=lp;oldD=SYMBOLS.map(s=>h.bars[s].c_depth[0]);carried=filled; }
  for(let z=0;z<5;z++)vol.fit(); const n=vol.n; R.push({B,iv:[...vol.iv.slice(0,n*8)],mv:[...vol.mv.slice(0,n)],beta:[...vol.beta],ok:[...vol.ok.slice(0,n)]}); }
writeFileSync(out,JSON.stringify(R));
