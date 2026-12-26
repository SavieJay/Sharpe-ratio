// node run.mjs <K> <seed0> <priorJSON> dir1 dir2 ... : first dir is the head
import { fork } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { collectDecisions, booksOf, simulate, pathSums, pairedTestOfSums, sharpe } from './campaign/tools/engine.mjs';
import { makePath } from './gen.mjs'; import { appendFileSync } from 'node:fs';
const ME=fileURLToPath(import.meta.url), J=4;
if(process.argv[2]==='child'){ process.on('message', async ({ids,prior,dirs})=>{ const SMP=prior.samples?(await import('./campaign/tools/backtest.mjs')).readSamples('./campaign/data/samples'):null; const S=[]; for(const d of dirs) S.push((await import(d+'/index.js')).createStrategy);
  const res=[]; for(const id of ids){ const {market,truth}=prior.samples?{market:SMP[id]}:makePath(id,prior.window||504,prior); const row=[]; for(const c of S){ const b=booksOf(market,collectDecisions(()=>c(truth,market),market)); const a=simulate(market,b),x=simulate(market,b,{costMultiplier:2}); row.push({r:a.returns,r2:x.returns,g:a.gross.reduce((p,q)=>p+q)/market.window,to:a.traded.reduce((p,q)=>p+q)/market.window,c:a.cost_paid}); } res.push(row);} process.send(res,()=>process.exit(0)); }); }
else { const [K,s0,pj,...dirs]=process.argv.slice(2); const ids=Array.from({length:+K},(_,i)=>+s0+i), parts=Array.from({length:J},(_,j)=>ids.filter((_,i)=>i%J===j));
  const all=(await Promise.all(parts.map(p=>new Promise((ok,no)=>{const c=fork(ME,['child']);c.on('message',ok);c.on('error',no);c.on('exit',k=>k&&no(new Error('exit '+k)));c.send({ids:p,prior:JSON.parse(pj),dirs});})))).flat();
  if(process.env.SUMS) for(const x of all) appendFileSync(process.env.SUMS,JSON.stringify({s:pathSums(x[1].r,x[0].r),s2:pathSums(x[1].r2,x[0].r2),g:x[1].g,to:x[1].to,h:x[0].to})+'\n'); // second strategy against the first, for draw.mjs
  dirs.forEach((d,i)=>{ const a=all.map(x=>x[i].r), H0=process.env.CHAIN?Math.max(0,i-1):0, h=all.map(x=>x[H0].r), a2=all.map(x=>x[i].r2),h2=all.map(x=>x[H0].r2), m=k=>all.reduce((s,x)=>s+x[i][k],0)/all.length;
    const T=pairedTestOfSums(a.map((x,p)=>pathSums(x,h[p])),{critical:4.25}), T2=pairedTestOfSums(a2.map((x,p)=>pathSums(x,h2[p])),{critical:4.25});
    const k256=T.se?T.se*Math.sqrt(all.length/256):0;
    console.log(d.split('/').pop().padEnd(16),'SR',sharpe(a.flat()).toFixed(2),'gross',m('g').toFixed(3),'to',m('to').toFixed(4), i?`d ${T.delta.toFixed(3)} se ${T.se.toFixed(3)} rho ${T.rho.toFixed(3)} | se256 ${k256.toFixed(3)} t@256 ${((T.delta-T.margin)/k256).toFixed(2)} | shrunk@256 ${(T.delta*.0625/(.0625+k256*k256)).toFixed(2)} | d2x ${T2.delta.toFixed(3)}`:''); }); }
