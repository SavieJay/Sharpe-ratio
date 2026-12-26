# Likelihood of drift models neither the head nor gen.mjs has. Same scores and information as the head's blocks.
import json,numpy as np
from concurrent.futures import ProcessPoolExecutor
M=8;idx=np.tril_indices(M)
def unpack(I): A=np.zeros((M,M));A[idx]=I;return A+A.T-np.diag(np.diag(A))
F=json.load(open('fitb.json'));P=[]
for f in F:
    n=f['n'];iv=np.array(f['iv']).reshape(n,8);own=np.array(f['own']);t=0;b=[]
    for x in f['bl']:
        h=x['h'];lv=np.log(iv[t:t+h].mean(0)/own);up=1/(1+np.exp(-x['o']/(.025*h)));b.append((x['s'],h,.2 if x['s'] else .65+.7*up,np.array(x['sc']),unpack(x['I']),lv,t+h/2,up));t+=h
    med=np.median([q[5] for q in b],0);P.append([(s,h,c,sc,I,lv-med,t0/n,up,t0) for s,h,c,sc,I,lv,t0,up in b])
TA=[2,3,4.2,5.8,8,11]
def ll(path,tau,gam=0,fast=0,Hf=96,edge=1,G=None,rho=0,ramp=0,flip=1,hod=(0,0)):
    K=M*(2 if fast else 1);m=np.zeros(K);C0=np.eye(M)*tau*tau
    if G is not None: C0=tau*tau*((1-rho)*np.eye(M)+rho*G)
    C=np.zeros((K,K));C[:M,:M]=C0
    if fast: C[M:,M:]=np.eye(M)*fast*fast
    L=0;ps=0;pu=None
    for s,h,c,sc,I,lv,u,up,t0 in path:
        if fast: f=2**(-h/Hf);m[M:]*=f;C[M:,:]*=f;C[:,M:]*=f;C[M:,M:]+=np.eye(M)*(1-f*f)*fast*fast
        if ps and not s and edge<1: m[:M]*=edge;C[:M]*=edge;C[:,:M]*=edge;C[:M,:M]+=(1-edge*edge)*C0
        hi=up>.5
        if pu is not None and not s and hi!=pu and flip<1: m[:M]*=flip;C[:M]*=flip;C[:,:M]*=flip;C[:M,:M]+=(1-flip*flip)*C0
        if not s: pu=hi
        ps=s;v=c*np.exp(gam*lv/2)*(1+ramp*(2*u-1))*(1+hod[0]*np.cos(2*np.pi*t0/24)+hod[1]*np.sin(2*np.pi*t0/24))
        A=v[:,None]*v*I;b=v*sc
        if fast: A=np.block([[A,A],[A,A]]);b=np.concatenate([b,b])
        r=b-A@m;L+=b@m-.5*m@A@m;S=np.eye(K)+C@A;Ci=np.linalg.solve(S,C);L+=.5*r@Ci@r-.5*np.linalg.slogdet(S)[1];m=m+Ci@r;C=(Ci+Ci.T)/2
    return L
def job(a):
    k=a;A=np.array([[0 if not k.get('fast') else ll(p,1e-3,**k)]+[ll(p,t,**k) for t in TA] for p in P]);w=np.ones(7)/7
    for _ in range(800): R=w*np.exp(A);s=R.sum(1,keepdims=True);w=(R/s).mean(0)
    return np.log(s).sum()
sets=lambda *g:sum(np.outer(v,v) for v in [np.isin(np.arange(8),x).astype(float) for x in g])
g1=sets([1,3,7],[0,6],[2,5],[4]);g2=sets([1,3,4,7],[0,2,5,6]);g3=np.ones((8,8));g4=sets([2,5],[0],[1],[3],[4],[6],[7])
T=[('base',{})]+[(f'drift follows present volatility, power {g}',dict(gam=g)) for g in (-1,-.5,.5,1,1.5)]+[(f'plus a fast drift, half-life {h} h, size {f}',dict(fast=f,Hf=h)) for h in (24,48,96,168) for f in (1.5,3,5)]+[(f'part kept after stress {e}',dict(edge=e)) for e in (.8,.5,0,-.5)]+[(f'part kept when the phase flips {e}',dict(flip=e)) for e in (.8,.5,0)]+[(f'{n} share a drift, rho {r}',dict(G=g,rho=r)) for n,g in (('memes/majors/SOL pair',g1),('risky/major',g2),('all',g3),('SOL pair only',g4)) for r in (.2,.5)]+[(f'grows along the path {r}',dict(ramp=r)) for r in (-.6,-.3,.3,.6)]+[(f'time of day {h}',dict(hod=h)) for h in ((.5,0),(-.5,0),(0,.5),(0,-.5))]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,[k for _,k in T]))
    print('base LL %.2f'%R[0]); [print(f'{n:48} {r-R[0]:+.2f}') for (n,_),r in zip(T[1:],R[1:])]
