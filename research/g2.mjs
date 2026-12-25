import { makePath } from './gen.mjs'; import { hourAt } from './campaign/tools/engine.mjs';
const dir=process.argv[2], N=+process.argv[3], w=+process.argv[4]||1.12; const { createVolatility, barVariance }=await import(`./v/${dir}/volatility.js`); const { SYMBOLS }=await import(`./v/${dir}/universe.js`);
let ok=0,n=0,br=0,okN=0,nN=0, gaps=[]; const err=[0,0];
for(let q=0;q<N;q++){ const {market:m,truth}=makePath(61000+q,504,{trendVar:w}); const vol=createVolatility(); let last=null,oldD=null,car=false;
 for(let k=0;k<672;k++){ const h=hourAt(m,k), lp=SYMBOLS.map(s=>Math.log(h.bars[s].c)), filled=SYMBOLS.some(s=>h.bars[s].filled); if(last){ const g=SYMBOLS.map((s,i)=>Math.log(h.bars[s].o_depth[0]/oldD[i])).sort((a,b)=>a-b),gap=(g[3]+g[4])/2,edge=Math.abs(gap)>.1&&g.filter(x=>Math.abs(x-gap)<.002).length>=6?Math.sign(gap):0;
  vol.push((h.t/36e5)%24,lp.map((x,i)=>x-last[i]),SYMBOLS.map((s,i)=>{const b=h.bars[s];return barVariance(Math.log(b.o),Math.log(b.h),Math.log(b.l),lp[i],last[i]);}),!filled&&!car,edge);
  if(k>=167&&k%24===0){ vol.fit(); if(k===504){ for(let t=0;t<vol.n;t++) if(!vol.stress[t]&&truth.reg[t+1]!==2){ const u=vol.lift[t]>1; ok+=u===(truth.reg[t+1]===1); n++; } } const t=vol.n-1; if(!vol.stress[t]&&truth.reg[t+1]!==2){ okN+=(vol.liftNow>1)===(truth.reg[t+1]===1); nN++; } } }
  last=lp;oldD=SYMBOLS.map(s=>h.bars[s].c_depth[0]);car=filled; } }
console.log(dir.padEnd(6),'true gap',w,'| past hours right',(ok/n).toFixed(3),'| right now',(okN/nN).toFixed(3));
