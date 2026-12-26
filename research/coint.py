# Does any pair, or any symbol against the rest, come back? Error-correction slope of each standardised pair, against simulation.
import sys; sys.path.insert(0,'.')
import numpy as np
exec(open('lag.py').read().split("if __name__")[0])
S=['CBBTC','FART','JITO','POPCAT','RAY','SOL','WETH','WIF']
def ecm(x):  # t of regression dx_t on (x_{t-1}-mean) with constant
    X=np.cumsum(x); y=x[1:];z=X[:-1]-X[:-1].mean(); return (z*(y-y.mean())).sum()/np.sqrt((z*z).sum()*y.var())
def pairs(D):
    T=[]
    for d in D:
        e=d['e'];T.append([ecm((e[:,i]-e[:,j])/2**.5) for i in range(8) for j in range(i)]+[ecm(e[:,i]) for i in range(8)]+[ecm(d['m'])])
    return np.array(T)
a,b=pairs(A),pairs(B);nm=[S[j]+'-'+S[i] for i in range(8) for j in range(i)]+S+['MARKET']
z=(a.mean(0)-b.mean(0))/np.sqrt(a.var(0,ddof=1)/len(a)+b.var(0,ddof=1)/len(b)); o=np.argsort(z)
print('most returning against simulation:',[(nm[i],round(z[i],1),round(a.mean(0)[i],2)) for i in o[:6]]);print('least:',[(nm[i],round(z[i],1)) for i in o[-4:]]);print('rms z of all',round(np.sqrt((z**2).mean()),2))
lo=np.quantile(b,.02,axis=0);k=(a<lo);print('share of paths below the simulator\'s 2% point:',k.mean().round(3),'by path most:',np.sort(k.sum(1))[-6:],'pairs with most',[(nm[i],int(k[:,i].sum())) for i in np.argsort(-k.sum(0))[:6]])
