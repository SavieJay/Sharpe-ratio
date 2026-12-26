# The market factor's own past: where the daily reversal on the samples sits, and whether it holds in halves.
import sys; sys.path.insert(0,'.')
import numpy as np
exec(open('lag.py').read().split("if __name__")[0])
def prof(D,k=3,L=33): return lagprod(D,k,L,'m')
a,b=prof(A),prof(B); ca,cb=np.cumsum(a,1),np.cumsum(b,1)
f=lambda x:(x.mean(0),x.std(0,ddof=1)/np.sqrt(len(x)))
for h in (12,24,36,48,72,96): j=h//3-1; m,e=f(ca);M,E=f(cb); print(f'sum of market autocorrelation to {h} h (3 h blocks): samples {m[j]:+.3f}±{e[j]:.3f}  sim {M[j]:+.3f}±{E[j]:.3f}')
def sig(D,p,H):
    o=[]
    for d in D:
        c=np.concatenate([[0],np.cumsum(d['m'])]);n=d['n'];t=np.arange(p,n-H+1);x=(c[t]-c[t-p])/p**.5;y=(c[t+H]-c[t])/H**.5;o.append((x*y).mean())
    return np.array(o)
for p,H in ((12,12),(24,12),(24,24),(48,24),(24,48),(96,48)):
    x,y=sig(A,p,H),sig(B,p,H); q=[x[:16].mean(),x[16:].mean(),x[::2].mean(),x[1::2].mean()]; print(f'past {p} → next {H}: samples {x.mean():+.3f}±{x.std(ddof=1)/32**.5:.3f} sim {y.mean():+.3f}±{y.std(ddof=1)/16:.3f}  halves',np.round(q,3))
