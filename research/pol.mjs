// pol.mjs: replay of recorded decisions under a flexible sizing and trading rule; a pool of four workers
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { readFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
import { pathSums, pairedTestOfSums } from './campaign/tools/engine.mjs';
const { abs, max, min, pow, cbrt } = Math, M=8, J=2, S=5;
export const BASE={A:38,R:55,Rd:0,hold:67,ht:1/3,he:0,wind:100,sh:.28,sa:1.3,nu:4.1e-5,nd:0,ns:1,ms:1,mp:0,xk:1,tf:1,hz:0,nz:0,cap:1,capz:0,W:504};
// cost of a move up (ku) and of a move down (kd) from the held weight may differ
function leg(g,v,ku,kd,held,price){ const a=v*held, side=(h)=>held+(h>ku?h-ku:h<-kd?h+kd:0)/v, loss=(x)=>x*(.5*v*x-g)+(x>held?ku*(x-held):kd*(held-x))+price*abs(x); const l=max(0,side(g-price-a)), s=min(0,side(g+price-a)); return loss(l)<=loss(s)?l:s; }
const w=new Float64Array(M);
function bookAt(price,q){ const {mu,v,ku,kd,held,beta,factor,cross}=q; let low=-2*factor,high=2*factor;
  for(let r=0;r<16;r++){ const c=.5*(low+high); for(let i=0;i<M;i++) w[i]=leg(mu[i]-c*beta[i],v[i],ku[i],kd[i],held[i],price);
    for(let z=0;z<3;z++){ w[J]=leg(mu[J]-c*beta[J]-cross*w[S],v[J],ku[J],kd[J],held[J],price); w[S]=leg(mu[S]-c*beta[S]-cross*w[J],v[S],ku[S],kd[S],held[S],price); }
    let e=0; for(let i=0;i<M;i++)e+=w[i]*beta[i]; if(factor*e>c)low=c; else high=c; } let g=0; for(let i=0;i<M;i++)g+=abs(w[i]); return g; }
function best(q,nu,cap,gm,nm){ const g0=bookAt(-nu,q); if(gm&&g0<gm){ let lo=nu,hi=nm; if(bookAt(-nm,q)>gm){ for(let r=0;r<9;r++){const p=.5*(lo+hi); if(bookAt(-p,q)<gm)lo=p; else hi=p;} bookAt(-hi,q); } return Float64Array.from(w); } if(g0<=cap) return Float64Array.from(w); let low=-nu,high=1e-4; while(bookAt(high,q)>cap){low=high;high*=2;} for(let r=0;r<8;r++){const p=.5*(low+high); if(bookAt(p,q)>cap)low=p; else high=p;} bookAt(high,q); return Float64Array.from(w); }
export function play(path,p){ const {log,mv,k}=path,W=mv.length; let held=new Float64Array(M),prev=held,di=0,g=0,to=0; const r=new Array(W),r2=new Array(W); const mu=new Float64Array(M),v=new Float64Array(M),ku=new Float64Array(M),kd=new Float64Array(M);
  for(let q=0;q<W;q++){ while(di<log.length&&log[di].e<=q){ const d=log[di++],st=d.s,rel=(d.n+1)/168; const zr=p.Rz||p.Rs!==undefined?(()=>{let z=0;for(let i=0;i<M;i++)z+=d.mu[i]*d.mu[i]/d.v[i];return pow(min(8,max(.05,z/.004)),-(p.Rz||0))*(st?(p.Rs??1):1);})():1, Rk=p.R*pow(rel,-p.Rd)*zr, a=p.A*(st?p.sa:1)+Rk; let z=0; for(let i=0;i<M;i++)z+=d.mu[i]*d.mu[i]/d.v[i]; const zz=min(8,max(.05,z/.004));
      const hold=p.hold*pow(rel,p.ht)*min(1,max(.1,(p.W-d.e)/p.wind))*(st?p.sh:1)*pow(zz,p.hz), sc=pow(zz,p.mp)*(st?p.ms:1);
      for(let i=0;i<M;i++){ mu[i]=d.mu[i]*sc+Rk*d.im[i]; v[i]=a*d.v[i]; const c=d.c[i]/hold/(p.he?pow((d.c[i]/.0062)**2/(d.v[i]/1.1e-5),p.he/3):1); ku[i]=held[i]<0?c*p.xk:c; kd[i]=held[i]>0?c*p.xk:c; }
      const nx=best({mu,v,ku,kd,held,beta:d.b,factor:a*d.m,cross:a*d.sh},p.nu*(st?p.ns:1)*pow(rel/2.4,p.nd)*pow(zz,p.nz),min(1,p.cap*pow(zz,p.capz)),p.gm,p.nm||2e-4);
      if(p.tf<1) for(let i=0;i<M;i++) nx[i]=held[i]+p.tf*(nx[i]-held[i]); if(nx.every(Number.isFinite)) held=nx; }
    let m=0,c=0; for(let i=0;i<M;i++){ m+=held[i]*mv[q][i]; const dw=abs(held[i]-prev[i]); c+=dw*k[q][i]; to+=dw; g+=abs(held[i]); } prev=held; r[q]=m-c; r2[q]=m-2*c; }
  return {r,r2,g:g/W,to:to/W}; }
if(!isMainThread&&workerData?.tags){ const P=workerData.tags.map(t=>JSON.parse(readFileSync(`cache_${t}_${workerData.j}.json`,'utf8'))); parentPort.on('message',(L)=>parentPort.postMessage(L.map(p=>P.map(T=>T.map(x=>{const b=play(x,p);if(p.lam!==undefined){const l=p.lam;for(let q=0;q<b.r.length;q++){b.r[q]=l*b.r[q]+(1-l)*x.h[q];b.r2[q]=l*b.r2[q]+(1-l)*x.h2[q];}b.g=l*b.g+(1-l)*x.g;b.to=l*b.to+(1-l)*x.to;}return {s:pathSums(b.r,x.h),s2:pathSums(b.r2,x.h2),g:b.g,to:b.to,hg:x.g,hto:x.to};}))))); }
if(isMainThread) (await import("node:events")).setMaxListeners(0);
const srOf=(L,m,q)=>{let N=0,a=0,b=0;for(const x of L){N+=x.n;a+=x[m];b+=x[q];}const u=a/N;return u/Math.sqrt(b/N-u*u)*Math.sqrt(8760);};
export function judge(all){ const n=all.length,m=k=>all.reduce((s,x)=>s+x[k],0)/n,T=pairedTestOfSums(all.map(x=>x.s),{critical:4.25}),T2=pairedTestOfSums(all.map(x=>x.s2),{critical:4.25}),se=T.se*Math.sqrt(n/256); return {sr:srOf(all.map(x=>x.s),'a','aa'),d:T.delta,se,t:(T.delta-T.margin)/se,rho:T.rho,d2:T2.delta,g:m('g'),to:m('to')/m('hto'),n}; }
export function pool(tags){ const ws=[0,1,2,3].map(j=>new Worker(fileURLToPath(import.meta.url),{workerData:{tags,j}}));
  return { run:async(L)=>{ const P=L.map(o=>({...BASE,...o})); const R=await Promise.all(ws.map(x=>new Promise((ok,no)=>{x.once('message',ok);x.once('error',no);x.postMessage(P);}))); return P.map((_,i)=>tags.map((_,t)=>R.flatMap(r=>r[i][t]))); }, close:()=>ws.forEach(x=>x.terminate()) }; }
export const fmt=(x)=>`SR ${x.sr.toFixed(2)} d ${x.d.toFixed(3)} se ${x.se.toFixed(3)} t ${x.t.toFixed(2)} rho ${x.rho.toFixed(3)} d2 ${x.d2.toFixed(3)} gross ${x.g.toFixed(3)} to ${x.to.toFixed(2)}`;
if(isMainThread&&process.argv[1]===fileURLToPath(import.meta.url)){ const tags=process.argv[2].split(','),L=JSON.parse(process.argv[3]),P=pool(tags),R=await P.run(L); L.forEach((o,i)=>{ console.log(JSON.stringify(o)); R[i].forEach((a,t)=>console.log('   ',tags[t].padEnd(8),fmt(judge(a)))); }); P.close(); }
