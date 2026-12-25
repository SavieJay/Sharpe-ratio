import { feed } from './g1.mjs'; import { makePath } from './gen.mjs'; import { readSamples } from './campaign/tools/backtest.mjs'; import { hourAt } from './campaign/tools/engine.mjs'; import { SYMBOLS } from './v/head/universe.js';
import { writeFileSync } from 'node:fs';
const kind=process.argv[2], pr=JSON.parse(process.argv[3]||'{}'), N=32; const SM=kind==='smp'?readSamples('./campaign/data/samples'):null;
let co=0,cn=0,sW=0,sn=0,cw=0,cwn=0, opv=0,opn=0; const M=8;
for(let q=0;q<N;q++){ const m=SM?SM[q]:makePath(70000+q,336,pr).market; const v=feed(m,504,[],()=>{}); v.fit();
  let prev=null; for(let k=0;k<504;k++){ const h=hourAt(m,k), b=SYMBOLS.map(s=>h.bars[s]), lp=b.map(x=>Math.log(x.c)); if(prev&&k>14&&!b.some(x=>x.filled)&&v.ok[k-1]){ const t=k-1; const z=[],w=[]; for(let i=0;i<M;i++){ const all=v.beta[i]**2*v.mv[t]+v.iv[t*M+i]; z.push((Math.log(b[i].o)-prev[i]-(lp[i]-prev[i])/12)/Math.sqrt(all*11/144)); w.push(Math.log(Math.max(.05,v.v[t*M+i]/all))); } for(let i=0;i<M;i++){opv+=z[i]**2;opn++; for(let j=0;j<i;j++){co+=z[i]*z[j];cn++;}} W(w); } prev=lp; } }
function W(w){ w.forEach((x,i)=>{(W.a??=[]);(W.a[i]??=[]).push(x);}); }
const A=W.a, mu=A.map(x=>x.reduce((a,b)=>a+b)/x.length), sd=A.map((x,i)=>Math.sqrt(x.reduce((a,b)=>a+(b-mu[i])**2,0)/x.length)); let c=0,n=0; for(let i=0;i<M;i++)for(let j=0;j<i;j++){let s=0;for(let k=0;k<A[i].length;k++)s+=(A[i][k]-mu[i])*(A[j][k]-mu[j]);c+=s/A[i].length/sd[i]/sd[j];n++;}
console.log(kind,JSON.stringify(pr),'open-step noise: var',(opv/opn).toFixed(3),'cross-symbol corr',(co/cn/(opv/opn)).toFixed(3),'| log bar variance: symbol sd',(sd.reduce((a,b)=>a+b)/M).toFixed(3),'cross-symbol corr',(c/n).toFixed(3));
