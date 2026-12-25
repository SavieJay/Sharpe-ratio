import json,numpy as np
from ft import build,fit
fit_=json.load(open('fit.json')); pw=np.array([f['pw'] for f in fit_]); print('head: chance the spread reverts, by sample path (sorted):',np.round(np.sort(pw)[::-1][:12],2))
b=pw/.1/((1-pw)/.9); print('evidence ratio; LL at prevalence .05/.1/.2/.3/.45/.6:',[round(float(np.log(1-p+p*b).sum()),2) for p in (.05,.1,.2,.3,.45,.6)])
for n in ('fs0','fs1'): q=np.array([f['pw'] for f in json.load(open(n+'.json'))]); print(' simulated (10% revert):',np.round(np.sort(q)[::-1][:8],2))
def extra(fn,H):
    out={k:[] for k in ('market past 24h -> own','market past 6h -> own','market past 24h -> market','market past 96h -> market','hour-of-day split','after stress 48h x model','spread 48h -> JITO','spread 168h -> JITO')}
    for p in json.load(open(fn)):
        c=np.array(p['c']);o=np.array(p['o']);r=np.diff(c,axis=0);L=p['log'];d0=L[-1];b=np.array(d0['b']);v=np.array(d0['v']);m=d0['m'];w=b/v;f=(r@w)/(w@b+1/m);e=np.clip((r-np.outer(f,b))/np.sqrt(v),-4,4);F=np.concatenate([[0],np.cumsum(np.clip(f/np.sqrt(m),-4,4))]);sp=c[:,2]-c[:,5];acc={k:[0.,0.] for k in out}
        S={d['e']:d['s'] for d in L}; st=np.zeros(len(o)); cur=0
        for q in range(len(o)-168): cur=S.get(q,cur); st[168+q]=cur
        for t in range(180,len(o)-1-H,6):
            y=o[t+1+H]-o[t+1]; fy=(y@w)/(w@b+1/m); u=(y-b*fy)/np.sqrt(v*H); g=fy/np.sqrt(m*H)
            def add(k,x,z): acc[k][0]+=np.sum(x*z);acc[k][1]+=np.sum(x*x)
            for a in (24,6): add(f'market past {a}h -> own',np.full(8,(F[t]-F[t-a])/np.sqrt(a))*np.array([-1,1,-1,1,1,-1,-1,1]),u)
            for a in (24,96): add(f'market past {a}h -> market',np.array([(F[t]-F[t-a])/np.sqrt(a)]),np.array([g]))
            add('hour-of-day split',np.full(8,1. if t%24<12 else -1.)*np.sign(e[max(0,t-168):t].sum(0)),u)
            if st[t]==0 and st[max(168,t-48):t].any(): add('after stress 48h x model',np.sign(e[max(0,t-168):t].sum(0)),u)
            for a in (48,168): add(f'spread {a}h -> JITO',np.array([(sp[t]-sp[t-a:t].mean())/np.sqrt(v[2]*a)]),np.array([(y[2]-y[5])/np.sqrt((v[2]+v[5])*H)]))
        for k in out: out[k].append(acc[k])
    R={}
    for k,a in out.items(): a=np.array(a); s=a[:,0].sum()/a[:,1].sum(); R[k]=(s,np.sqrt(((a[:,0]-s*a[:,1])**2).sum())/a[:,1].sum())
    return R
if __name__=='__main__':
    A,B=extra('ft_smp.json',24),extra('ft_sim.json',24)
    for k in A: print(f'  {k:28} samples {A[k][0]:+.3f}±{A[k][1]:.3f}  sim {B[k][0]:+.3f}±{B[k][1]:.3f}  gap z {(A[k][0]-B[k][0])/np.hypot(A[k][1],B[k][1]):+.1f}')
