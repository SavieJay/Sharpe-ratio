# Extra predictors of the own moves, on top of drift and pull. Log likelihood gain on the samples against five sets of 32 simulated paths.
import numpy as np,json,sys
exec(open('rv3.py').read().split("def one(")[0].replace("D=[base(f) for f in FB]",""))
G=[(1e9,0,.72),(400,.0045,.06),(400,.0065,.1),(400,.009,.06),(60,.0065,.04),(1e9,.004,.02)]
def ema(x,H): 
    p=2**(-1/H);o=np.zeros_like(x);a=np.zeros(x.shape[1:])
    for t in range(len(x)-1): a=p*a+x[t];o[t+1]=a
    return o
def feats(e,iv,fac,mv,st,up):
    sd=np.sqrt(iv);z=np.clip(e/sd,-6,6);m=np.clip(fac/np.sqrt(mv),-6,6)[:,None]*np.ones((1,8));n=len(z);F={}
    for H in (3,6,12,24): F[f'own memory {H} h']=ema(z,H)/np.sqrt(H*.72)
    F['delay 5-9 h']=sum(np.vstack([np.zeros((k,8)),z[:-k]]) for k in range(5,10))/5**.5
    for H in (6,48): F[f'market memory {H} h']=ema(m,H)/np.sqrt(H*.72)
    J=np.where(abs(z)>3.2,z,0);F['after own jumps 12 h']=ema(J,12);F['after own jumps 72 h']=ema(J,72);JM=np.where(abs(m)>3.2,m,0);F['after market jumps 24 h']=ema(JM,24)
    g=np.zeros_like(z)
    for a in ([1,3,7],[0,6],[2,4,5]):
        for i in a: g[:,i]=z[:,[j for j in a if j!=i]].mean(1)*len(a)**.5
    for H in (6,48): F[f'peers memory {H} h']=ema(g,H)/np.sqrt(H*.72)
    a2=ema(z*z-1,12)/4;F['own swing x direction 24 h']=np.clip(a2,-1,3)*np.sign(ema(z,24));F['wild own hours']=np.clip(a2,-1,3);F['wild market hours']=np.clip(ema(m*m-1,12)/4,-1,3)
    F['since start of stress']=np.where(st,1.,0.)[:,None]*np.sign(ema(z,48))
    F['skew: own memory squared']=ema(z,24)**2/17-1
    return F
def prep2(f):
    n,e,iv,ok,st,w2,own=prep(f);r=np.array(f['r']).reshape(n,8);b=np.array(f['beta']);mv=np.array(f['mv']);q=1/iv;fac=((r-e)/b)[:,0]
    up=np.concatenate([np.full(x['h'],1/(1+np.exp(-x['o']/(.025*x['h'])))) for x in f['bl']]) if 'bl' in f else .5+.5*np.tanh(6*(np.array(f['lift'])-1))
    return n,e,iv,ok,st,w2,own,up,fac,mv
def run(d,cs):
    n,e,iv,ok,st,w2,own,up,fac,mv=d;c=np.where(st,.2,.65+.7*up)[:,None];s=c*np.sqrt(own/8760);ec=np.clip(e,-5*np.sqrt(iv),5*np.sqrt(iv));z=w2*e/iv*ok[:,None];I=(9/11)*.9/iv*ok[:,None];F=feats(e,iv,fac,mv,st,up);H=[]
    for h,k,_ in G: ph=2**(-1/h);x=np.zeros((n,8));y=np.zeros((n,8)); H.append((k,ema(ec,h) if k else x,ema(s*np.ones((1,8)),h) if k else y))
    out=np.zeros((len(F)+1,len(cs)))
    for a,X in enumerate([None]+list(F.values())):
        for b_,cc in enumerate(cs if X is not None else [0]):
            L=[]
            for (k,x,y),(_,_,p) in zip(H,G):
                g=s+k*y;m=-k*x+(cc*X*np.sqrt(iv) if X is not None else 0);A=(I*g*g).sum(0);h=((z-I*m)*g).sum(0);q=(z*m-.5*I*m*m).sum()
                L+=[np.log(p*P)+q+(0 if t==0 else (.5*h*h/(A+1/t)-.5*np.log(1+t*A)).sum()) for t,P in zip(T2,PT)]
            L=np.array(L);M_=L.max();out[a,b_]=M_+np.log(np.exp(L-M_).sum())
    out[0]=out[0,0];return out
CS=[-.03,-.015,-.007,.007,.015,.03]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial
    A=[prep2(f) for f in FB];B=[prep2(f) for f in json.load(open('fw0n.json'))[:160]];nm=list(feats(*[A[0][i] for i in (1,2,8,9,4,7)]))
    with ProcessPoolExecutor(2) as ex: a=np.array(list(ex.map(partial(run,cs=CS),A)));b=np.array(list(ex.map(partial(run,cs=CS),B)))
    a=a[:,1:]-a[:,:1];b=b[:,1:]-b[:,:1];mix=lambda x:max(np.log(1-p+p*np.exp(x)).sum() for p in (.15,.3,.6,1))
    print('gain on samples: all paths at the best coefficient | on a share of paths | same on five simulated sets')
    for i,n in enumerate(nm):
        s=a[:,i].sum(0);j=int(s.argmax());print(f'{n:28} {s[j]:+5.1f} at {CS[j]:+.3f} | {max(mix(a[:,i,c]) for c in range(len(CS))):+5.1f} |',np.round(sorted(max(mix(b[g:g+32,i,c]) for c in range(len(CS))) for g in range(0,160,32)),1))
