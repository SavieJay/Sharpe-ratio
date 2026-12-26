# What form does the reversion take on the samples? Likelihood gain over no reversion, best over pull, memory and share.
import json,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
exec(open('rv1.py').read().split('def evid')[0])
FB=json.load(open('fitb.json'));KS=[.002,.003,.0045,.0065,.009,.013,.019];MEM=[96,300,1e9]
def base(f):
    n,e,iv,ok,st,w2,own=prep(f);up=np.concatenate([np.full(b['h'],1/(1+np.exp(-b['o']/(.025*b['h'])))) for b in f['bl']]);return n,e,iv,ok,st,w2,own,up
D=[base(f) for f in FB]
def one(d,H,k,o):
    n,e,iv,ok,st,w2,own,up=d;c=np.where(st,.2,.65+.7*up)[:,None]
    s=c*np.sqrt(own/8760);lim=o.get('lim',6)*np.sqrt(iv);ec=np.clip(e,-lim,lim) if not o.get('cut') else np.where(abs(e)>lim,0,e)
    z=w2*e/iv*ok[:,None];I=(9/11)*.9/iv*ok[:,None]
    a=np.where(st,o.get('st',1),o.get('calm',1)*(1-up)+o.get('trend',1)*up)*k   # pull by regime
    if 'vol' in o: a=a[:,None]*(iv/np.exp(np.log(iv).mean(0)))**o['vol']
    else: a=np.repeat(a[:,None],8,1)
    a=a*np.array(o.get('sym',[1]*8));ph=2**(-1/H);X=np.zeros((n,8));Z=np.zeros((n,8));x=np.zeros(8);y=np.zeros(8);dr=o.get('carry',1)
    for t in range(n-1): x=ph*x+ec[t];y=ph*y+dr*s[t];X[t+1]=x;Z[t+1]=y
    g=s+a*Z;m=-a*X;A=(I*g*g).sum(0);h=((z-I*m)*g).sum(0);q=(z*m-.5*I*m*m).sum()
    if 'start' in o:  # unknown distance at the start, sd in units of the stationary one: enters as -a*x0*ph^t
        w=a*ph**np.arange(n)[:,None];v0=o['start']**2*own/(2*(k+1-ph));sc=-((z-I*m)*w).sum(0);J=(I*w*w).sum(0);B=-(I*g*w).sum(0)
    L=[]
    for t2,p in zip(T2,PT):
        if 'start' in o:
            P11=A+(1/t2 if t2 else 1e12);P22=J+1/v0;det=P11*P22-B*B;qv=(P22*h*h-2*B*h*sc+P11*sc*sc)/det;L.append(np.log(p)+(.5*qv-.5*np.log(det)-.5*np.log((t2 if t2 else 1e-12)*v0)).sum())
        else: L.append(np.log(p)+(0 if t2==0 else (.5*h*h/(A+1/t2)-.5*np.log(1+t2*A)).sum()))
    L=np.array(L);M_=L.max();return M_+np.log(np.exp(L-M_).sum())+q
P=(.1,.2,.3,.4,.5,.7,1)
def job(o):
    b=np.array([one(d,1e9,0,{}) for d in D]);best=(-9,)
    for H in MEM:
        for k in KS:
            v=np.array([one(d,H,k,o) for d in D])-b
            for p in P: best=max(best,(np.log(1-p+p*np.exp(v)).sum(),min(H,9999),k,p))
    return best
S=lambda *x:[1 if i in x else 0 for i in range(8)]
T=[('plain',{}),('fair value without the drift',dict(carry=0)),('half the drift',dict(carry=.5)),('no pull in stress',dict(st=0)),('double in stress',dict(st=2)),('no pull while trending',dict(trend=0)),('half while trending',dict(trend=.5)),('no pull while calm',dict(calm=0)),('half while calm',dict(calm=.5)),
 ('jumps clipped at 3',dict(lim=3)),('jumps clipped at 12',dict(lim=12)),('jumps left out',dict(lim=4,cut=1)),('unknown start 0.5',dict(start=.5)),('unknown start 1',dict(start=1)),('pull follows variance ^0.5',dict(vol=.5)),('pull follows variance ^1',dict(vol=1)),('pull follows variance ^-0.5',dict(vol=-.5)),
 ('majors only',dict(sym=S(0,2,5,6))),('memes + RAY only',dict(sym=S(1,3,4,7)))]+[('without '+n,dict(sym=[0 if j==i else 1 for j in range(8)])) for i,n in enumerate(['CBBTC','FART','JITO','POPCAT','RAY','SOL','WETH','WIF'])]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for (n,_),r in zip(T,ex.map(job,[o for _,o in T])): print(f'{n:32} gain {r[0]:5.1f}  memory {r[1]:.0f} pull {r[2]} share {r[3]}')
