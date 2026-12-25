import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { readFileSync } from 'node:fs';
import { bestBook, setBonus } from './book.mjs'; import { pathSums, pairedTestOfSums } from './campaign/tools/engine.mjs';
export const BASE={A:38,R:55,hold:67,wind:100,sh:.28,sa:1.3,nu:4.1e-5,nuS:1,muP:0,trade:1,sig:0,cap:1};
export function book(path,p){ const {log,mv,k}=path,W=mv.length; let held=new Float64Array(8); const r=new Array(W),r2=new Array(W); let g336=0,di=0,g=0,to=0,prev=new Float64Array(8);
  for(let q=0;q<W;q++){ // answer after hour warmup-1+q fills at scored hour q ; elapsed e decides at q=e
    while(di<log.length&&log[di].e<=q){ const d=log[di++],st=d.s; const Rk=p.R*Math.pow(168/(d.n+1),p.Rd||0), av=p.A*(st?p.sa:1),aversion=av+Rk; const left=Math.min(1,Math.max(.1,((p.W||504)-d.e)/p.wind));
      const hold=p.hold*Math.cbrt((d.n+1)/168)*left*(st?p.sh:1); 
      let z=0; for(let i=0;i<8;i++)z+=d.mu[i]*d.mu[i]/d.v[i]; const sc=p.muP?Math.pow(Math.max(z,1e-9)/.004,p.muP):1;
      setBonus(p.nu*(st?p.nuS:1)*Math.pow((d.n+1)/400,p.nd||0)); const kk=d.c.map(c=>c/hold);
      const nx=bestBook({mu:d.mu.map((x,i)=>x*sc*p.scale*(st?(p.ms??1):1)+Rk*d.im[i]),v:d.v.map(x=>aversion*x),k:kk,held,beta:d.b,factor:aversion*d.m,cross:aversion*d.sh}); 
      if(nx.every(Number.isFinite)) held=nx; }
    let m=0,c=0; for(let i=0;i<8;i++){ m+=held[i]*mv[q][i]; if(p.att){p.att.pnl[i]+=held[i]*mv[q][i]; p.att.g[i]+=Math.abs(held[i]); p.att.net[i]+=held[i];} const dw=Math.abs(held[i]-prev[i]); c+=dw*k[q][i]; if(p.att)p.att.cost[i]+=dw*k[q][i]; to+=dw; g+=Math.abs(held[i]); } prev=held; if(q===335)g336=g/336; r[q]=m-c; r2[q]=m-2*c; }
  return {r,r2,g336,g:g/W,to:to/W}; }
if(!isMainThread&&workerData){ const P=JSON.parse(readFileSync(workerData,'utf8')).map(x=>x); parentPort.on('message',({p,lim})=>{ const out=P.slice(0,lim).map(x=>{const b=book(x,p); return {s:pathSums(b.r,x.h),s2:pathSums(b.r2,x.h2),g:b.g,g3:b.g336,to:b.to,hg:x.g,hto:x.to};}); parentPort.postMessage(out); }); }
export function pool(tag){ const ws=[0,1,2,3].map(j=>new Worker(new URL(import.meta.url),{workerData:`cache_${tag}_${j}.json`}));
  const run=async(o,lim=1e9)=>{ const p={scale:1,...BASE,...o}; const all=(await Promise.all(ws.map(w=>new Promise(ok=>{w.once('message',ok);w.postMessage({p,lim});})))).flat(); const n=all.length; const byBase=()=>{ if(tag!=='warp')return null; const G=new Map(); ws.forEach((_,j)=>{const L=all.length/4; for(let q=0;q<L;q++){const id=(j+4*q)%32; if(!G.has(id))G.set(id,[]); G.get(id).push(all[j*L+q].s);}}); const add=(a,b)=>Array.isArray(a)?a.map((x,i)=>add(x,b[i])):typeof a==='object'&&a!==null?Object.fromEntries(Object.keys(a).map(k=>[k,add(a[k],b[k])])):typeof a==='number'?a+b:a; return pairedTestOfSums([...G.values()].map(v=>v.reduce(add)),{critical:4.25}); }; const m=k=>all.reduce((s,x)=>s+x[k],0)/n;
    const T=pairedTestOfSums(all.map(x=>x.s),{critical:4.25}),T2=pairedTestOfSums(all.map(x=>x.s2),{critical:4.25}); const se=T.se*Math.sqrt(n/256);
    return {d:T.delta,se,t:(T.delta-T.margin)/se,rho:T.rho,d2:T2.delta,g:m('g'),hg:m('hg'),g3:m('g3'),to:m('to')/m('hto'),n,cse:byBase()?.se}; }; return {run,close:()=>ws.forEach(w=>w.terminate())}; }
export const fmt=(x)=>`d ${x.d.toFixed(3)} se ${x.se.toFixed(3)} t ${x.t.toFixed(2)} rho ${x.rho.toFixed(3)} d2 ${x.d2.toFixed(3)} g ${x.g.toFixed(3)}/${x.hg.toFixed(3)} (336h ${x.g3.toFixed(3)}) to ${x.to.toFixed(2)}${x.cse?` [clustered: d/se ${(x.d/x.cse).toFixed(1)}]`:''}`;
