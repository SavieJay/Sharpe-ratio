import { fork } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { writeFileSync } from 'node:fs';
import { collectDecisions, booksOf, simulate, costPerUnit } from './campaign/tools/engine.mjs';
import { readSamples } from './campaign/tools/backtest.mjs';
import { makePath } from './gen.mjs';
const ME=fileURLToPath(import.meta.url), FEE=[4,25,4,25,25,25,4,25];
if(process.argv[2]==='child'){ const [,, ,a,j,K,s0,pj]=process.argv; const {createStrategy}=await import(process.env.REC||'./v/rec/index.js'), headS=process.env.REC?(await import('./v/head/index.js')).createStrategy:null; const out=[];
  const warp=(m,sh,mir)=>{ const bars={}; for(const y of m.symbols){ const U=m.bars[y][0].c, f=(x)=>mir?Math.max(1,Math.round(U*(U/x))):x; bars[y]=m.bars[y].slice(sh).map(b=>({...b,o:f(b.o),h:f(mir?b.l:b.h),l:f(mir?b.h:b.l),c:f(b.c)})); if(bars[y][0].filled) bars[y][0]={...bars[y][0],filled:false}; } return {...m,scales:m.scales,window:m.window-sh,hours:m.hours-sh,times:m.times.slice(sh),bars}; };
  const S=a==='warp'?[[0,1],[7,0],[13,1],[22,0],[31,1],[41,0],[53,1],[64,0]].flatMap(([sh,mir])=>readSamples('./campaign/data/samples').map(m=>warp(m,sh,mir))):a==='Vsmp'?readSamples('./campaign/data/samples'):null; const N=S?S.length:+K;
  for(let i=+j;i<N;i+=4){ const m=S?S[i]:makePath(+s0+i,504,JSON.parse(pj)).market, log=[]; const b0=booksOf(m,collectDecisions(()=>createStrategy(log),m)), b=headS?booksOf(m,collectDecisions(()=>headS(),m)):b0, h=simulate(m,b), h2=simulate(m,b,{costMultiplier:2});
    const mv=[],k=[]; for(let q=0;q<m.window;q++){ const t=m.warmup+q; mv.push(m.symbols.map(s=>{const x=m.bars[s];return (q<m.window-1?x[t+1].o:x[t].c)/x[t].o-1;})); k.push(m.symbols.map((s,z)=>costPerUnit(FEE[z],m.bars[s][t].oDepth))); }
    out.push({log,mv,k,h:h.returns,h2:h2.returns,g:h.gross.reduce((x,y)=>x+y)/m.window,to:h.traded.reduce((x,y)=>x+y)/m.window}); }
  writeFileSync(`cache_${a}_${j}.json`,JSON.stringify(out)); }
else { const [tag,K,s0,pj]=process.argv.slice(2); await Promise.all([0,1,2,3].map(j=>new Promise((ok,no)=>fork(ME,['child',tag,j,K||0,s0||0,pj||'{}']).on('exit',c=>c?no(new Error('x'+c)):ok())))); }
