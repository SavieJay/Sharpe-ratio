# Evidence for reversion, two forms: A pulls the price back to its own past level, B pulls shocks back to a fair value that carries the drift.
import json,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
exec(open('rv1.py').read().split('def evid')[0])
KS=[.001,.002,.003,.0045,.0065,.009,.013,.02]
def evid(f,ends=(168,336,503)):
    n,e,iv,ok,st,w2,own=prep(f);s=np.where(st,.2,1.)[:,None]*np.sqrt(own/8760)*np.ones((n,8));lim=6*np.sqrt(iv);ec=np.clip(e,-lim,lim)
    z=w2*e/iv*ok[:,None];I=(9/11)*.9/iv*ok[:,None];c=[t-1 for t in ends];out=np.zeros((2,3,len(MEM),len(KS)))
    def marg(a,h,q):
        R=[]
        for t in c:
            L=np.array([0 if t2==0 else (.5*h[t]**2/(a[t]+1/t2)-.5*np.log(1+t2*a[t])).sum() for t2 in T2])+np.log(PT);m=L.max();R.append(m+np.log(np.exp(L-m).sum())+q[t])
        return np.array(R)
    b0=marg(np.cumsum(I*s*s,0),np.cumsum(z*s,0),np.zeros(n))
    for i,H in enumerate(MEM):
        ph=2**(-1/H)
        for j,k in enumerate(KS):
            for form in (0,1):
                X=np.zeros((n,8));Z=np.zeros((n,8));x=np.zeros(8);y=np.zeros(8);keep=ph if form==0 else ph
                for t in range(n-1):
                    x=ph*x+ec[t];X[t+1]=x
                    if form: y=ph*y+s[t];Z[t+1]=y
                # mean of move = d*s - k*(X - d*Z) = d*g - kX, g = s + k Z
                g=s+k*Z;m=-k*X;a=np.cumsum(I*g*g,0);h=np.cumsum((z-I*m)*g,0);q=np.cumsum((z*m-.5*I*m*m).sum(1));out[form,:,i,j]=marg(a,h,q)-b0
    return out
if __name__=='__main__':
    sets=(('samples','fit.json',32),('sim none','fw0n.json',256),('sim slow','fr1.json',96),('sim 72h','fr2.json',96));D={}
    with ProcessPoolExecutor(4) as ex:
        for nm,fn,N in sets: D[nm]=np.array(list(ex.map(evid,json.load(open(fn))[:N],chunksize=4)));np.save('rv2_'+nm.replace(' ','_')+'.npy',D[nm])
    P=(0,.05,.1,.15,.2,.3,.4,.5,.7,1);f=lambda A:max((np.log(1-p+p*np.exp(A)).sum(),p) for p in P)
    for form in (0,1):
        A=D['samples'][:,form,2];print('form','AB'[form],'samples gain@share, memory rows, pull cols',KS)
        for i,H in enumerate(MEM): print('  %6.0f'%min(H,99999),' '.join('%5.1f@%.2f'%f(A[:,i,j]) for j in range(len(KS))))
        N=D['sim none'][:,form,2];b=[max(f(N[g:g+32,i,j])[0] for i in range(len(MEM)) for j in range(len(KS))) for g in range(0,256,32)];print('   best gain anywhere: samples %.1f; eight no-reversion sets of 32:'%max(f(A[:,i,j])[0] for i in range(len(MEM)) for j in range(len(KS))),np.round(np.sort(b),1))
