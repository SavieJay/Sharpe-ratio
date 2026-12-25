import { feed } from './g1.mjs'; import { makePath } from './gen.mjs'; import { readSamples } from './campaign/tools/backtest.mjs'; import { writeFileSync } from 'node:fs';
const kind=process.argv[2], N=32; const SM=kind==='smp'?readSamples('./campaign/data/samples'):null; const out=[];
for(let q=0;q<N;q++){ const g=SM?null:makePath(70000+q,336,{}), m=SM?SM[q]:g.market; const v=feed(m,504,[],()=>{}); for(let i=0;i<6;i++)v.fit(); const x=[],st=[]; for(let t=0;t<v.n;t++){ x.push(v.width[t]>=0?Math.log(Math.max(.05,v.width[t]*v.lift[t])):null); st.push(v.stress[t]); } out.push({x,st,reg:g?[...g.truth.reg].slice(1):null}); }
writeFileSync(`x_${kind}.json`,JSON.stringify(out));
