# Who closes the JITOSOL-SOL gap, and does the gap say anything about the other symbols or the market?
import sys; sys.path.insert(0,'.')
import numpy as np, json
def rows(fn):
    o=[]
    for f in json.load(open(fn)):
        n=f['n'];r=np.array(f['r']).reshape(n,8);iv=np.array(f['iv']).reshape(n,8);mv=np.array(f['mv']);b=np.array(f['beta']);ok=np.array(f['ok'],bool)
        w=b/iv;fm=(w*r).sum(1)/((w*b).sum(1)+1/mv);e=np.clip((r-np.outer(fm,b))/np.sqrt(iv),-4,4);e[~ok]=0
        s=r[:,2]-r[:,5];sd=np.sqrt(np.median(s*s)/.455);g=np.cumsum(s)/sd;o.append((e,np.clip(fm/np.sqrt(mv),-4,4),g))
    return o
def reg(D,H,j):
    B=[]
    for e,m,g in D:
        a=1-.5**(1/H);ema=0;x=np.zeros(len(g))
        for t in range(len(g)-1): ema+=a*(g[t]-ema);x[t+1]=g[t]-ema
        x[:24]=0;y=m if j==8 else e[:,j];B.append(((x*y).sum(),(x*x).sum()))
    B=np.array(B);s=B[:,0].sum()/B[:,1].sum();return s,np.sqrt(((B[:,0]-s*B[:,1])**2).sum())/B[:,1].sum(),B
A=rows('fit.json');C=rows('fw0.json');N=['CBBTC','FART','JITO','POPCAT','RAY','SOL','WETH','WIF','MARKET']
for H in (12,48,200):
    print('gap to its',H,'h mean → next own move:',' '.join(f'{N[j]} {(a:=reg(A,H,j))[0]*1e3:+.1f}±{a[1]*1e3:.1f} (sim {reg(C,H,j)[0]*1e3:+.1f})' for j in (2,5,8,0,1,3,4,6,7)))
print('JITO return speed by path, samples', np.round(np.sort(reg(A,48,2)[2][:,0]/reg(A,48,2)[2][:,1]*1e3)[:8],0),' sim quantiles',np.round(np.quantile(reg(C,48,2)[2][:,0]/reg(C,48,2)[2][:,1]*1e3,[.02,.05,.1,.25,.5]),0))
print('SOL speed by path, samples', np.round(np.sort(reg(A,48,5)[2][:,0]/reg(A,48,5)[2][:,1]*1e3)[-8:],0),' sim quantiles',np.round(np.quantile(reg(C,48,5)[2][:,0]/reg(C,48,5)[2][:,1]*1e3,[.5,.75,.9,.95,.98]),0))
