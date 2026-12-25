import json,numpy as np
from e1 import P,F,taus,mix,M
S0=['CBBTC','FART','JITO','POPCAT','RAY','SOL','WETH','WIF']
own=np.array([f['own'] for f in F]); beta=np.array([f['beta'] for f in F]); mk=np.array([f['market'] for f in F])
def suff(wk=.65,sg=1.35,stress=.2):
    out=[]
    for st,up,S,I in P:
        m=np.where(st==1,stress,wk+(sg-wk)*up); q=np.where(st==1,stress**2,wk**2+(sg**2-wk**2)*up); out.append((m@S,np.tensordot(q,I,1)))
    return out
U=suff()
def L(covf):
    A=np.zeros((32,len(taus)+1))
    for p,(s,T) in enumerate(U):
        for j,t in enumerate([0,*taus]):
            C=covf(p,t); K=np.eye(M)+C@T; A[p,j]=.5*s@np.linalg.solve(K,C@s)-.5*np.linalg.slogdet(K)[1]
    return mix(A)
b0,w0=L(lambda p,t:t*t*np.eye(M)); print('base %.2f'%b0,np.round(w0,2)); 
def show(n,f): l,w=L(f); print(f'{n:32}{l-b0:+7.2f}',np.round(w,2))
for k in (1,2,3,4.2,6): 
    show(f'market drift tau {k} (own market vol)',lambda p,t:t*t*np.eye(M)+k*k*np.outer(u:=beta[p]*np.sqrt(mk[p]/own[p]),u))
for r in (-.5,.3,.6,.9,.99):
    def f(p,t): C=np.eye(M); C[2,5]=C[5,2]=r; return t*t*C
    show(f'JITO-SOL drift corr {r}',f)
for r in (-.1,.1,.25,.5): show(f'all drifts corr {r}',lambda p,t:t*t*((1-r)*np.eye(M)+r))
med=np.median(own)
for a in (-1,-.5,.5,1): show(f'drift ~ vol^(1+{a})',lambda p,t:t*t*np.diag((own[p]/med)**a))
tot=beta**2*mk[:,None]+own
show('drift ~ total vol',lambda p,t:t*t*np.diag(tot[p]/own[p]*.6))
# demeaned drift (cross-sectional sum zero)
show('drifts demeaned',lambda p,t:t*t*(np.eye(M)-np.ones((M,M))/M)*M/(M-1))
# per symbol tau
for i in range(8):
    r=[]
    for m in (.5,.75,1.33,2): 
        d=np.ones(M); d[i]=m*m; r.append(L(lambda p,t:t*t*np.diag(d))[0]-b0)
    print(S0[i].ljust(8),'strength x.5 .75 1.33 2:',np.round(r,2))
