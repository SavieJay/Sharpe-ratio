import sys; sys.path.insert(0,'.')
import numpy as np
exec(open('lag.py').read().split("if __name__")[0])
S=['CBBTC','FART','JITO','POPCAT','RAY','SOL','WETH','WIF']
# ordered pairs: past window [a,b) of i against next hour of j, normalised so white noise gives sd 1 per hour
def pairmat(D,a,b,H=1):
    R=[]
    for d in D:
        x=np.hstack([d['e'],d['m'][:,None]]);c=np.vstack([np.zeros(9),np.cumsum(x,0)]);n=len(x)
        t=np.arange(b,n-H+1); past=(c[t-a]-c[t-b])/np.sqrt(b-a); fut=(c[t+H]-c[t])/np.sqrt(H); R.append(past.T@fut/len(t))
    return np.array(R)
al=[]
for a,b,H in ((0,1,1),(0,6,6),(0,24,24),(0,72,24),(24,168,24)):
    x,y=pairmat(A,a,b,H),pairmat(B,a,b,H); z=(x.mean(0)-y.mean(0))/np.sqrt(x.var(0,ddof=1)/len(x)+y.var(0,ddof=1)/len(y)); off=~np.eye(9,dtype=bool)
    print(f'past {a}-{b} h → next {H} h: rms z of the 72 cross pairs {np.sqrt((z[off]**2).mean()):.2f}, own/market diag',np.round(np.diag(z),1))
    N=S+['MARKET']; o=[(z[i,j],N[i]+'→'+N[j],x.mean(0)[i,j]) for i in range(9) for j in range(9) if i!=j]; o.sort(key=lambda q:-abs(q[0])); print('    largest:',[(q[1],round(q[0],1),round(q[2],3)) for q in o[:5]])
    # sector mean: rows majors/memes
# regime splits: product of past 24h and next 24h by phase now
def split(D,H=24):
    out=[]
    for d in D:
        x=d['e'];c=np.vstack([np.zeros(8),np.cumsum(x,0)]);n=len(x);t=np.arange(72,n-H,6);st=d['st'][t-1];lf=d['lift'][t-1]
        for past in (24,72): pass
        p=(c[t]-c[t-72])/np.sqrt(72);f=(c[t+H]-c[t])/np.sqrt(H);q=(p*f).sum(1)
        med=np.median(d['lift'][~d['st']]) if (~d['st']).any() else 1
        out.append([q[st].sum(),st.sum()*8,q[~st&(lf<med)].sum(),(~st&(lf<med)).sum()*8,q[~st&(lf>=med)].sum(),(~st&(lf>=med)).sum()*8])
    return np.array(out)
for nm,D in (('samples',A),('sim',B)):
    q=split(D);r=[]
    for k in (0,2,4):
        s=q[:,k].sum()/q[:,k+1].sum();e=np.sqrt(((q[:,k]-s*q[:,k+1])**2).sum())/q[:,k+1].sum();r.append(f'{s:+.3f}±{e:.3f}')
    print(nm,'past 72 h × next 24 h in stress / quiet half / wide half:',r)
