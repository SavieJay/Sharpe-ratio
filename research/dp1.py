# One symbol on its own: the best possible trading rule under a learning forecast and proportional costs, by dynamic
# programming, against the head's rule. Units: per hour. mu ~ posterior mean, V(t) its known rate of change.
import numpy as np,sys
from numpy.polynomial.hermite_e import hermegauss
def run(sig,kap,tau,lam,H0=67,N0=168,T=504,dt=6,verbose=0):
    v=sig**2*1.3; s2=sig**2/1.27; prior=(tau/np.sqrt(8760))**2*sig**2  # drift variance per hour^2
    P=lambda t:1/(1/prior+t/s2)
    wmax=3*np.sqrt(prior)/(lam*v); W=np.linspace(-wmax,wmax,161); dw=W[1]-W[0]
    sm=lambda t:np.sqrt(max(prior-P(t),1e-30))
    X=np.linspace(-4,4,121); z,q=hermegauss(9); q=q/q.sum(); K=T//dt
    Vn=np.zeros((len(X),len(W))); pol=[None]*K; Vh=np.zeros_like(Vn); C=kap*np.abs(W[:,None]-W[None,:])
    def ev(V,k): # expectation of next value over the posterior mean's move
        t=N0+k*dt; a,b=sm(t),sm(t+dt); sd=np.sqrt(max(P(t)-P(t+dt),0)); out=np.zeros_like(V)
        for zz,qq in zip(z,q):
            x=np.clip((X*a+sd*zz)/b,-4,4); i=np.minimum(((x+4)/(X[1]-X[0])).astype(int),len(X)-2); f=(x-X[i])/(X[1]-X[0]); out+=qq*((1-f)[:,None]*V[i]+f[:,None]*V[i+1])
        return out
    Vm=np.zeros_like(Vn); thr=[]
    G={'head':lambda k,n:H0*np.cbrt(n/168)*min(1,max(.1,(T-k*dt)/100)),}
    vals={}
    def heur(hold):
        V=np.zeros_like(Vn)
        for k in range(K-1,-1,-1):
            t=N0+k*dt; mu=X*sm(t); U=dt*(mu[:,None]*W[None,:]-.5*lam*v*W[None,:]**2); Q=U+(ev(V,k) if k<K-1 else 0); g=kap/hold(k,t)
            lo=(mu-g)/(lam*v); hi=(mu+g)/(lam*v); new=np.clip(W[None,:],lo[:,None],hi[:,None]); new=np.clip(new,-wmax,wmax); j=np.minimum(((new+wmax)/dw).astype(int),len(W)-2); f=(new-W[j])/dw
            r=np.arange(len(X))[:,None]; V=(1-f)*Q[r,j]+f*Q[r,j+1]-kap*np.abs(new-W[None,:])
        return start(V)
    def start(V): i0=len(W)//2; p=np.exp(-.5*X**2); return (p*V[:,i0]).sum()/p.sum()
    V=np.zeros_like(Vn)
    for k in range(K-1,-1,-1):
        t=N0+k*dt; mu=X*sm(t); U=dt*(mu[:,None]*W[None,:]-.5*lam*v*W[None,:]**2); Q=U+(ev(V,k) if k<K-1 else 0)
        # best new position from each held one: max over W' of Q - k|W'-W|
        A=np.maximum.accumulate(Q+kap*W[None,:],1)-kap*W[None,:]*1; B=np.maximum.accumulate((Q-kap*W[None,:])[:,::-1],1)[:,::-1]+kap*W[None,:]; Vn2=np.maximum(np.maximum.accumulate(Q+kap*W[None,:]*1,1)-kap*W[None,:],B); V=Vn2
        if k%14==0:
            i0=len(W)//2; m=X>0; stay=np.isclose(V[:,i0],Q[:,i0],atol=1e-15); xb=X[m][stay[m]]; thr.append((k*dt,(xb.max() if len(xb) else 0)*sm(t)))
    free=0
    for k in range(K): free+=dt*sm(N0+k*dt)**2/(2*lam*v)
    return start(V),heur,free,thr,(prior,s2,P)
if __name__=='__main__':
    print('value per path of each rule as a share of the value with free trading (one symbol alone)')
    for name,sig,kap in (('CBBTC',24e-4,73e-4),('SOL',20e-4,38e-4),('JITOSOL',20e-4,59e-4),('WIF',43e-4,76e-4),('FARTCOIN',49e-4,63e-4)):
        for tau in (4.2,5.8,8):
            best,heur,free,thr,_=run(sig,kap,tau,50); th=[kap/g if g>0 else 9999 for _,g in thr]
            hs={h:heur(lambda k,n,h=h:h*np.cbrt(n/168)*min(1,max(.1,(504-k*6)/100))) for h in (35,50,67,90,120,170)}; bh=max(hs,key=hs.get)
            print(f'{name:9} strength {tau}: best {best/free:.2f} | head rule (67h) {hs[67]/free:.2f} | best single patience {bh}h {hs[bh]/free:.2f} | patience implied from flat, every 84h: {[int(x) for x in th]}')
