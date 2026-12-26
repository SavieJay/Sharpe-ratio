# Exact evidence for reversion to a fair value that drifts: given pull k and memory m the hour's move is linear in the drift, so it integrates out.
import json,numpy as np,sys
MEM=[48,96,192,1e9];KS=[.002,.004,.006,.009,.013,.02,.03]
T2=np.array([0,9,17.6,33.6,64,121]);PT=np.array([.25,.12,.29,.25,.08,.01])
def prep(f):
    n=f['n'];r=np.array(f['r']).reshape(n,8);iv=np.array(f['iv']).reshape(n,8);mv=np.array(f['mv']);b=np.array(f['beta']);ok=np.array(f['ok'],bool);st=np.array(f['stress'],bool);w=1/iv;w2=np.ones((n,8))
    for _ in range(4): num=(w2*w*b*r).sum(1);den=1/mv+(w2*w*b*b).sum(1);fac=num/den;e=r-np.outer(fac,b);w2=9/(8+e*e/iv)
    return n,e,iv,ok,st,w2,np.array(f['own'])
def evid(f,ends=(168,336,503)):
    n,e,iv,ok,st,w2,own=prep(f);s=np.where(st,.2,1.)[:,None]*np.sqrt(own/8760)*np.ones((n,8));info=w2/iv*ok[:,None]*(9/11)/np.mean(w2)
    lim=6*np.sqrt(iv);ec=np.clip(e,-lim,lim);out=np.zeros((len(ends),len(MEM),len(KS)))
    def marg(y,g,c):  # y = observed + pull part, g = loading of drift strength
        a=np.cumsum(info*g*g,0);h=np.cumsum(info*g*y,0);q=np.cumsum((info*y*y).sum(1));R=[]
        for t in c:
            t-=1;L=np.array([0 if t2==0 else (.5*h[t]**2/(a[t]+1/t2)-.5*np.log(1+t2*a[t])).sum() for t2 in T2])+np.log(PT);m=L.max();R.append(m+np.log(np.exp(L-m).sum())-.5*q[t])
        return np.array(R)
    b0=marg(ec,s,ends)
    for i,H in enumerate(MEM):
        ph=2**(-1/H)
        for j,k in enumerate(KS):   # x' = ph*x + e - k*x ; x = X - z*Z, with z the drift strength
            X=np.zeros((n,8));Z=np.zeros((n,8));x=np.zeros(8);z=np.zeros(8)
            for t in range(n-1): x=ph*x+ec[t];z=ph*z+s[t];X[t+1]=x;Z[t+1]=z
            out[:,i,j]=marg(ec+k*X,s+k*Z,ends)-b0
    return out
def summary(A,name):
    S=np.log(np.exp(A[:,:,:,1:6]).mean((2,3)))
    for c,t in enumerate((168,336,503)): print(f'{name:22} evidence after {t} h: mean {S[:,c].mean():+.1f}  share >1 {np.mean(S[:,c]>1):.2f} >2 {np.mean(S[:,c]>2):.2f} >4 {np.mean(S[:,c]>4):.2f}  top',np.round(np.sort(S[:,c])[::-1][:6],1))
    return S
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    D={}
    with ProcessPoolExecutor(4) as ex:
        for nm,fn,N in (('samples','fit.json',32),('sim: none','fs0.json',64),('sim: all slow .8%','fr1.json',96),('sim: all 72h 1.2%','fr2.json',96)): D[nm]=np.array(list(ex.map(evid,json.load(open(fn))[:N])));summary(D[nm],nm)
    A=D['samples'][:,2];np.save('rv1_smp.npy',D['samples'])
    print('samples, best share and gain by memory (rows) and pull (cols):');[print('  ',H,' '.join('%5.1f@%.2f'%max((np.log(1-p+p*np.exp(A[:,i,j])).sum(),p) for p in (0,.05,.1,.2,.3,.4,.5,.7,1)) for j in range(len(KS)))) for i,H in enumerate(MEM)]
