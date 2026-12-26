// cmf.mjs: cma.mjs with the exposure floor held in every training market. <train tags> <test tags> <seconds> <seed> <min gross> [start JSON] : search the rule's settings for the highest test score
import { pool, judge, fmt } from './pol.mjs'; import { writeFileSync } from 'node:fs'; import { rng } from './gen.mjs';
const [tr,te,secs,seed,gmin,st]=process.argv.slice(2), R=rng(+seed||1);
const S=[['A',45,.25,1],['R',25,.4,1],['Rd',0,.4,0],['hold',62,.2,1],['ht',.33,.2,0],['he',.2,.4,0],['wind',100,.3,1],['sh',.28,.4,1],['sa',1.3,.2,1],['nu',4.4e-5,.25,1],['nd',0,.4,0],['ns',1,.4,1],['ms',1,.25,1],['mp',0,.08,0],['xk',1,.25,1],['hz',0,.12,0],['nz',0,.2,0]];
if(process.env.LAM) S.push(['lam',.72,.2,1]); // share of the new book beside the head's own
const s0=st?JSON.parse(st):{}; const D=S.length, dec=(x)=>{const o={};S.forEach(([k,b,s,l],i)=>{const c=s0[k]??b;o[k]=l?c*Math.exp(s*x[i]):c+s*x[i];});o.he=Math.max(-1,Math.min(1.5,o.he));if(o.lam)o.lam=Math.min(1,o.lam);return o;};
const P=pool(tr.split(',')), G=+gmin||.512; const score=(sets)=>{const T=sets.map(judge); const t=judge(sets.flat()); return T.reduce((s,x)=>s+x.t-60*Math.max(0,G-x.g)-5*Math.max(0,.05-x.d2),0)/T.length;};
const lam=20,mu=10; const ww=Array.from({length:mu},(_,i)=>Math.log(mu+.5)-Math.log(i+1)); const sw=ww.reduce((a,b)=>a+b); for(let i=0;i<mu;i++)ww[i]/=sw; const me=1/ww.reduce((a,b)=>a+b*b,0);
const cc=(4+me/D)/(D+4+2*me/D),cs=(me+2)/(D+me+5),c1=2/((D+1.3)**2+me),cm=Math.min(1-c1,2*(me-2+1/me)/((D+2)**2+me)),ds=1+2*Math.max(0,Math.sqrt((me-1)/(D+1))-1)+cs,chi=Math.sqrt(D)*(1-1/(4*D)+1/(21*D*D));
let m=new Array(D).fill(0),sig=+(process.env.SIG||.5),C=Array.from({length:D},(_,i)=>Array.from({length:D},(_,j)=>+(i===j))),pc=new Array(D).fill(0),ps=new Array(D).fill(0),bestS=-1e9,bestO=null; const t0=Date.now(); let gen=0;
const chol=(A)=>{const L=A.map(r=>r.map(()=>0));for(let i=0;i<D;i++)for(let j=0;j<=i;j++){let s=A[i][j];for(let k=0;k<j;k++)s-=L[i][k]*L[j][k];L[i][j]=i===j?Math.sqrt(Math.max(s,1e-12)):s/L[j][j];}return L;};
while((Date.now()-t0)/1000<+secs){ const L=chol(C); const pop=Array.from({length:lam},()=>{const z=Array.from({length:D},()=>R.n());const y=L.map(r=>r.reduce((s,a,k)=>s+a*z[k],0));return {z,y,x:m.map((a,i)=>a+sig*y[i])};});
  const res=await P.run(pop.map(p=>dec(p.x))); pop.forEach((p,i)=>{p.f=score(res[i]);if(!Number.isFinite(p.f))p.f=-1e6;}); pop.sort((a,b)=>b.f-a.f);
  const yw=m.map((_,i)=>ww.reduce((s,w,k)=>s+w*pop[k].y[i],0)), zw=m.map((_,i)=>ww.reduce((s,w,k)=>s+w*pop[k].z[i],0)); m=m.map((a,i)=>a+sig*yw[i]); ps=ps.map((a,i)=>(1-cs)*a+Math.sqrt(cs*(2-cs)*me)*zw[i]); const pn=Math.sqrt(ps.reduce((s,a)=>s+a*a,0)),hs=pn/Math.sqrt(1-(1-cs)**(2*(gen+1)))/chi<1.4+2/(D+1)?1:0; pc=pc.map((a,i)=>(1-cc)*a+hs*Math.sqrt(cc*(2-cc)*me)*yw[i]);
  C=C.map((r,i)=>r.map((a,j)=>(1-c1-cm)*a+c1*pc[i]*pc[j]+cm*ww.reduce((s,w,k)=>s+w*pop[k].y[i]*pop[k].y[j],0))); sig*=Math.exp(cs/ds*(pn/chi-1)); gen++; }
const o=dec(m); for(const k in o)o[k]=+o[k].toPrecision(3); console.log(`seed ${seed}: ${gen} rounds`); console.log(JSON.stringify(o)); const a=(await P.run([o]))[0]; a.forEach((x,i)=>console.log('  searched',tr.split(',')[i],fmt(judge(x)))); P.close();
if(te){ const Q=pool(te.split(',')),b=(await Q.run([o]))[0]; b.forEach((x,i)=>console.log('  FRESH   ',te.split(',')[i],fmt(judge(x)))); Q.close(); } writeFileSync(`cmf_${seed}_${G}.json`,JSON.stringify(o));
