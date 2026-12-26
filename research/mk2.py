# Likelihood of a market factor that comes back to a fair value: move = -k * (level - fair), fair = running mean of half-life H (or the start).
import sys; sys.path.insert(0,'.')
import numpy as np, json
def series(fn):
    o=[]
    for f in json.load(open(fn)):
        n=f['n'];r=np.array(f['r']).reshape(n,8);iv=np.array(f['iv']).reshape(n,8);mv=np.array(f['mv']);b=np.array(f['beta']);ok=np.array(f['ok'],bool)
        w=b/iv;p=(w*b).sum(1);fm=(w*r).sum(1)/p;v=mv+1/p; o.append((fm,v,ok,np.array(f['stress'],bool)))   # unshrunk market reading and its variance
    return o
Hs=[12,24,48,96,200,1e9];Ks=[0,.0015,.003,.006,.01,.015,.02,.03,.05]
def tab(D,raw=False):
    T=np.zeros((len(D),len(Hs),len(Ks)))
    for p,(m,v,ok,st) in enumerate(D):
        n=len(m);gap=np.zeros((len(Hs),n))
        for a,H in enumerate(Hs):
            g=0;ph=2**(-1/H)
            for t in range(n): gap[a,t]=g; g=ph*(g+m[t])     # level less its running mean, before hour t
        for a in range(len(Hs)):
            for c,k in enumerate(Ks):
                z2=(m+k*gap[a])**2/v; T[p,a,c]=-(4.5+.5)*np.log1p(z2/8)[ok].sum()
    return T-T[:,:,:1]
A=tab(series('fit.json'));B=tab(series('fw0.json'))
print('log likelihood gain, one k for all paths (samples | simulated without it, per 32 paths)')
for a,H in enumerate(Hs): print(f'fair value half-life {H:>6}',np.round(A[:,a].sum(0)[1:],1),'|',np.round(B[:,a].sum(0)[1:]/8,1))
def mix(T):  # share s of paths revert at k
    best=(0,)
    for a in range(len(Hs)):
        for c in range(1,len(Ks)):
            for s in (.1,.2,.3,.5,.7,1): 
                L=np.log1p(s*(np.exp(T[:,a,c])-1)).sum(); best=max(best,(L,Hs[a],Ks[c],s))
    return best
print('best mixture on samples',mix(A)); rng=np.random.default_rng(1); q=[mix(B[i:i+32])[0] for i in range(0,256,32)]; print('best mixture gain on 8 simulated sets of 32 without market reversion',np.round(q,1))
