# shape of the drifts across a path's eight symbols: likelihood on the samples, with simulated truths as the control
import json,numpy as np,itertools,sys
from e1 import P,mix
taus=np.array([1.5,2,3,4.2,5.8,8,11]); rng=np.random.default_rng(5); H=np.array(list(itertools.product([-1,1],repeat=8)),float)
N=4000; Z=rng.standard_normal((N,8)); Z=np.vstack([Z,-Z])
def lse(a): m=a.max(); return m+np.log(np.exp(a-m).mean())
lg=lambda m,t:-.5*(m/t)**2-np.log(t)-.9189385
SH={'uniform':lambda m,t:np.where(np.abs(m)<=np.sqrt(3)*t,-np.log(2*np.sqrt(3)*t),-60.),
 'laplace':lambda m,t:-np.abs(m)*np.sqrt(2)/t-np.log(np.sqrt(2)*t),
 'half off':lambda m,t:np.logaddexp(np.log(.5)+lg(m,np.sqrt(2)*t),np.log(.5)+lg(m,.12)),
 'two humps':lambda m,t:np.logaddexp(lg(m-.9*t,.436*t),lg(m+.9*t,.436*t))-np.log(2)}
names=['gauss','signs only',*SH]
def rows(s,T):
    R={n:np.zeros(len(taus)+1) for n in names}
    w,V=np.linalg.eigh(T); w=np.maximum(w,0); y=V.T@s
    qs=.5*np.einsum('ij,jk,ik->i',H,T,H); hs=H@s
    for j,t in enumerate(taus):
        R['gauss'][j+1]=.5*np.sum(y*y/(w+1/t**2))-.5*np.sum(np.log1p(t*t*w)); R['signs only'][j+1]=lse(t*hs-t*t*qs)
        tp=1.5*t; pr=w+1/tp**2; m=(Z/np.sqrt(pr)+y/pr)@V.T; lq=-.5*(Z**2).sum(1)+.5*np.log(pr).sum()-8*.9189385; ll=m@s-.5*np.einsum('ij,jk,ik->i',m,T,m)
        for n,f in SH.items(): R[n][j+1]=lse(ll+f(m,t).sum(1)-lq)
    return R
def test(data):
    X=[rows(s,T) for s,T in data]; return {n:mix(np.array([x[n] for x in X])) for n in names}
D=[]
for st,up,S,I in P:
    m=np.where(st==1,.2,.65+.7*up); q=np.where(st==1,.04,.4225+up*(1.8225-.4225)); T=np.tensordot(q,I,1); T=(T+T.T)/2; D.append((m@S,T))
b=test(D); g=b['gauss'][0]; print('samples: log likelihood against a bell curve:',{n:round(b[n][0]-g,2) for n in names}); print('  tau weights (signs only)',np.round(b['signs only'][1],2),'(gauss)',np.round(b['gauss'][1],2))
def sim(kind,seed):
    r=np.random.default_rng(seed); out=[]
    for s,T in D:
        t=0 if r.random()<.25 else r.choice([3,4.2,5.8,8],p=[.16,.39,.34,.11]); z=r.standard_normal(8) if kind=='gauss' else np.sign(r.standard_normal(8)); w,V=np.linalg.eigh(T); out.append((T@(t*z)+V@(np.sqrt(np.maximum(w,0))*r.standard_normal(8)),T))
    return out
if len(sys.argv)>1:
    k=sys.argv[1]; R=[test(sim(k,100+i)) for i in range(int(sys.argv[2]))]
    for n in names[1:]: x=np.array([r[n][0]-r['gauss'][0] for r in R]); print(f'truth {k:6} {n:11} minus bell curve: mean {x.mean():+.2f} sd {x.std():.2f}')
