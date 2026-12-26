# Lagged products of standardised own moves, 12-hour blocks, every delay, samples against 256 simulated paths.
import json,numpy as np
def load(fn):
    out=[]
    for f in json.load(open(fn)):
        n=f['n'];r=np.array(f['r']).reshape(n,8);iv=np.array(f['iv']).reshape(n,8);mv=np.array(f['mv']);b=np.array(f['beta']);ok=np.array(f['ok'],bool)
        w=b/iv;den=(w*b).sum(1)+1/mv;fm=(w*r).sum(1)/den;e=(r-np.outer(fm,b))/np.sqrt(iv); s=9/(8+e*e)*e/ (9/11)**.5; s[~ok]=0
        z=fm/np.sqrt(mv);z=9/(8+z*z)*z;z[~ok]=0
        out.append(dict(e=s,m=z,st=np.array(f['stress'],bool),lift=np.array(f['lift']),n=n))
    return out
A=load('fit.json');B=load('fw0.json')
def blocks(x,k): n=len(x)//k*k; return x[len(x)-n:].reshape(-1,k,*x.shape[1:]).sum(1)/np.sqrt(k)
def lagprod(D,k,L,key='e'):
    R=[]
    for d in D:
        x=blocks(d[key],k); R.append([(x[l:]*x[:-l]).mean() for l in range(1,L)])
    return np.array(R)
def show(name,a,b):
    ma,mb=a.mean(0),b.mean(0);ea,eb=a.std(0,ddof=1)/np.sqrt(len(a)),b.std(0,ddof=1)/np.sqrt(len(b));z=(ma-mb)/np.hypot(ea,eb)
    print(name);print('  samples',np.round(ma*100,1));print('  sim    ',np.round(mb*100,1));print('  gap z  ',np.round(z,1))
if __name__=='__main__':
    for k,L in ((1,13),(3,13),(12,16),(24,16),(48,9)): show(f'own, {k} h blocks, delays 1..{L-1} blocks (x100)',lagprod(A,k,L),lagprod(B,k,L))
    for k,L in ((1,13),(12,12),(24,12)): show(f'market, {k} h blocks',lagprod(A,k,L,'m'),lagprod(B,k,L,'m'))
