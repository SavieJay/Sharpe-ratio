// Own stand-in market generator, from DESIGN.md's words and what the public samples show. Not the house's.
const SY = ['CBBTC','FARTCOIN','JITOSOL','POPCAT','RAY','SOL','WETH','WIF'];
const VEN = { CBBTC:'orca-whirlpool',JITOSOL:'orca-whirlpool',WETH:'orca-whirlpool' };
const USDCQ = new Set(['CBBTC','RAY','SOL']);
const SC = 8, PX = [100000,1,200,.3,2,180,3500,.5], DEP = [1.5e6,4e6,2.4e6,1.7e6,2.8e6,9e6,2.4e6,2.4e6];
const BETA = [0.5,1.36,0.9,1.24,1.19,0.9,0.7,1.21], OWN = [24,49,20,46,50,20,22,43];
export function rng(seed){ let a=seed>>>0||1,b=0x9e3779b9^seed,c=0x243f6a88,d=1; const u=()=>{ a|=0;b|=0;c|=0;d|=0; const t=(a+b|0)+d|0; d=d+1|0; a=b^b>>>9; b=c+(c<<3)|0; c=(c<<21|c>>>11); c=c+t|0; return ((t>>>0)+.5)/4294967296; }; for(let i=0;i<20;i++)u();
 let sp=null; const n=()=>{ if(sp!==null){const x=sp;sp=null;return x;} const r=Math.sqrt(-2*Math.log(u())),t=2*Math.PI*u(); sp=r*Math.sin(t); return r*Math.cos(t); };
 const chi=(k)=>{let s=0;for(let i=0;i<k;i++){const x=n();s+=x*x;}return s;}; return {u,n,t8:()=>n()/Math.sqrt(chi(8)/8)}; }
// prior: options to bend the world
export function makePath(seed, window=504, pr={}) {
  const q={noDrift:.25,taus:[[3,.12],[4.2,.29],[5.8,.25],[8,.08],[11,.01]],rev:.2,revH:[24,144],revG:[.4,1],pair:.1,weak:.65,strong:1.35,calmH:172,trendH:172,stressShare:.35,stressH:60,trendVar:1.12,jump:.003,mktDrift:0,ownBridge:1,revMix:null,...pr};
  const R=rng(seed*7919+13), T=168+window, M=8;
  const mk=57e-4*Math.exp(.3*R.n()), os=Math.exp(.12*R.n());
  const own=OWN.map(x=>x*1e-4*os*Math.exp(.18*R.n())), beta=BETA.map(b=>b*(1+.08*R.n())), mb=beta.reduce((a,b)=>a+b)/8; for(let i=0;i<8;i++)beta[i]/=mb;
  const link=Math.min(.75,Math.max(0,.33+.15*R.n()));
  let tau=0; if(R.u()>=q.noDrift){ let u=R.u()*q.taus.reduce((s,x)=>s+x[1],0); for(const [t,p] of q.taus){ tau=t; if((u-=p)<0)break; } }
  const mu=own.map(s=>tau*R.n()*s*1.17/Math.sqrt(8760)), mm=q.mktDrift*R.n()*mk/Math.sqrt(8760);
  const revOn=R.u()<q.rev, pairOn=R.u()<q.pair, psp=1-2**(-1/[8,16,32,64,128][Math.floor(R.u()*5)]); const plev=.018*R.n();
  const stressMult=1.65*Math.exp(.12*R.n()), hasStress=R.u()<.72; const pc=-.12+.03*R.n(), ps=-.09+.03*R.n();
  // regimes: 0 calm 1 trend 2 stress
  const reg=new Uint8Array(T); let st=R.u()<.5?0:1, left=-Math.log(R.u())*(st?q.trendH:q.calmH);
  if(hasStress&&R.u()<.2){st=2;left=-Math.log(R.u())*q.stressH;}
  for(let t=0;t<T;t++){ reg[t]=st; if(--left<=0){ if(st===2)st=R.u()<.5?0:1; else st=hasStress&&R.u()<q.stressShare*1.6?2:1-st; left=-Math.log(R.u())*(st===2?q.stressH:st?q.trendH:q.calmH); } }
  let hm=1; const hi=new Float64Array(M).fill(1), lp=PX.map(Math.log), cum=new Float64Array(M), ema=new Float64Array(M), xs=new Float64Array(M), rphi=2**(-1/(q.revH[0]*(q.revH[1]/q.revH[0])**R.u())), rG=q.revG[0]+(q.revG[1]-q.revG[0])*R.u(); let spread=0; let mMem=0,mK=0; if(q.revMix){ let u=R.u(); for(const [p,h,k] of q.revMix){ if((u-=p)<0){ mMem=h>1e6?1:2**(-1/h); mK=k*(.7+.6*R.u()); break; } } }
  const dlog=DEP.map(d=>Math.log(d)+.35*R.n()), dn=new Float64Array(M);
  const bars={}; SY.forEach(s=>bars[s]=new Array(T)); const unit=10**SC;
  const start=Date.parse('2031-01-06T00:00:00Z'); const prevClose=lp.map(x=>Math.round(Math.exp(x)*unit)); const prevDep=new Array(M).fill(null);
  const truth={mMem,mK,psp,plev,spr:[],revOn,rphi,rG,pairOn,mu,reg,tau,own,beta,mk,drift:[],xs:[],stressMult,trendVar:q.trendVar,lvl:[],vm:[],his:[],hmNext:[],hiNext:[]};
  for(let t=0;t<T;t++){
    const h=t%24, lvl=Math.exp(2*(pc*Math.cos(Math.PI*h/12)+ps*Math.sin(Math.PI*h/12)))*(reg[t]===2?stressMult**2:reg[t]===1?q.trendVar:1/q.trendVar);
    const vm=mk*mk*hm*lvl, sm=Math.sqrt(vm), str=reg[t]===2?.2:reg[t]===1?q.strong:q.weak;
    truth.lvl.push(lvl);truth.vm.push(vm);truth.his.push(Float64Array.from(hi)); const zf=R.n(); const e=new Float64Array(M), zz=new Float64Array(M); for(let i=0;i<M;i++)zz[i]=R.t8(); 
    { const g=Math.sqrt(link), a=R.t8(); for(const i of [2,5]) zz[i]=g*a+Math.sqrt(1-link)*zz[i]; }
    let jm=0; if(R.u()<q.jump*(reg[t]===2?3:1)) jm=(R.u()<.5?-1:1)*sm*(3+3*R.u()); const js=Math.floor(R.u()*12);
    const dr=new Float64Array(M);
    for(let i=0;i<M;i++){ const so=own[i]*Math.sqrt(hi[i]*lvl); e[i]=so*zz[i]; dr[i]=mu[i]*str+beta[i]*mm*str+(q.revMix?-mK*xs[i]:revOn?-(1-rphi)*xs[i]:0); }
    if(pairOn) dr[2]=dr[5]-psp*(spread-plev);
    truth.drift.push(dr);
    const mkt=sm*zf, clos=new Float64Array(M);
    // bridge over 12 five-minute steps: common and own
    const N1=[],mean=(a)=>a.reduce((x,y)=>x+y)/12; const br=(tot,sd)=>{const x=Array.from({length:12},()=>R.n()*sd/Math.sqrt(12)),m=mean(x);return x.map(v=>v-m+tot/12);};
    const bm=q.ownBridge?new Array(12).fill(mkt/12):br(mkt,sm); 
    const depNew=new Array(M);
    for(let i=0;i<M;i++){ dn[i]=.985*dn[i]+.02*R.n(); depNew[i]=Math.exp(dlog[i]+dn[i]-(reg[t]===2?.45:0)); }
    const oD=depNew.map((d,i)=>{const pl=t&&prevDep[i]?prevDep[i]:d; const sw=t&&((reg[t]===2)!==(reg[t-1]===2)); return sw? pl*Math.exp(reg[t]===2?-.45:.45):pl;});
    const o=[],hh=[],ll=[],c=[];
    for(let i=0;i<M;i++){ const be=br(e[i],Math.sqrt(own[i]*own[i]*hi[i]*lvl+(q.ownBridge?beta[i]*beta[i]*vm:0))); let x=lp[i],mx=-1e9,mn=1e9; const jb=jm*(.6+.8*((i*37%8)/8))*beta[i];
      for(let s=0;s<12;s++){ x+=beta[i]*bm[s]+be[s]+dr[i]/12+(s===js?jb:0); if(s===0)o[i]=x; if(x>mx)mx=x; if(x<mn)mn=x; } hh[i]=mx;ll[i]=mn;c[i]=x; clos[i]=x-lp[i]; }
    for(let i=0;i<M;i++){ const s=SY[i], fill=t>0&&R.u()<.0018, tt=start+(t+1)*3600000;
      const hop=(arr)=>USDCQ.has(s)?[Math.round(arr[i])*1e6]:[Math.round(arr[i])*1e6,Math.round(arr[5])*1e6];
      if(fill){ const p=bars[s][t-1]; bars[s][t]={t:tt,o:p.c,h:p.c,l:p.c,c:p.c,oDepth:p.cDepth.slice(),cDepth:p.cDepth.slice(),filled:true}; }
      else { const I=(x)=>Math.max(1,Math.round(Math.exp(x)*unit)); bars[s][t]={t:tt,o:I(o[i]),h:I(hh[i]),l:I(ll[i]),c:I(c[i]),filled:false,oDepth:hop(oD),cDepth:hop(depNew)}; }
      const own_i=e[i]+dr[i]+0; cum[i]+=own_i; xs[i]=q.revMix?mMem*xs[i]+e[i]-mK*xs[i]:rphi*xs[i]+rG*e[i]; lp[i]=c[i]; prevDep[i]=depNew[i]; }
    truth.xs.push(Float64Array.from(xs)); spread+=clos[2]-clos[5]; truth.spr.push(spread);
    hm=1-.105-.855+hm*(.855+.105*zf*zf); for(let i=0;i<M;i++)hi[i]=1-.07*1.27-.877+hi[i]*(.877+.07*Math.min(14,zz[i]*zz[i]));
    truth.hmNext.push(hm); truth.hiNext.push(Float64Array.from(hi));
  }
  return { market:{symbols:SY,venues:SY.map(s=>VEN[s]||'raydium-amm-v4'),scales:SY.map(()=>SC),hops:SY.map(s=>USDCQ.has(s)?[s]:[s,'SOL']),warmup:168,window,hours:T,warmupFrom:start,from:start+168*36e5,to:start+T*36e5,times:Array.from({length:T},(_,k)=>start+(k+1)*36e5),bars}, truth };
}
