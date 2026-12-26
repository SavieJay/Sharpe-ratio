# Drift settings refitted with the pull in the model. Total log likelihood over the no-drift, no-pull model.
import numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
src=open('rv3.py').read().split("P=(.1,.2")[0].replace("c=np.where(st,.2,.65+.7*up)[:,None]","c=np.where(st,o.get('cs',.2),o.get('cw',.65)+(o.get('ct',1.35)-o.get('cw',.65))*up)[:,None]").replace("L=np.array(L);M_=L.max();return M_+np.log(np.exp(L-M_).sum())+q","return np.array(L)-np.log(PT)+q")
exec(src.replace("T2=np.array([0,9,17.6,33.6,64,121]);PT=np.array([.25,.12,.29,.25,.08,.01])",""))
T2=np.array([0,4,9,17.6,33.6,64,121,196]);PT=np.ones(8)/8
G=[(400,.0045,.06),(400,.0065,.1),(400,.009,.06),(60,.0065,.05),(1e9,.004,.03)];w=np.array([.7]+[g[2] for g in G])
def job(o):
    A=np.array([[one(d,1e9,0,dict(o,lim=5))]+[one(d,H,k,dict(o,lim=5)) for H,k,_ in G] for d in D]) # path,pull,tau
    if o.get('sep'):   # own strength prior for pulled paths
        W=np.concatenate([np.full((1,8),.7/8),np.repeat(w[1:,None]/8,8,1)])
        for _ in range(300): R=W*np.exp(A-A.max((1,2),keepdims=True));s=R.sum((1,2),keepdims=True);W=(R/s).mean(0)
        return (np.log(s[:,0,0])+A.max((1,2))).sum(),W[0]/W[0].sum(),W[1:].sum(0)/W[1:].sum()
    p=np.ones(8)/8
    for _ in range(300): R=w[:,None]*p*np.exp(A-A.max((1,2),keepdims=True));s=R.sum((1,2),keepdims=True);p=(R/s).mean(0).sum(0)
    return (np.log(s[:,0,0])+A.max((1,2))).sum(),p,None
T=[('as in the head',{})]+[('calm %s trend %s'%x,dict(cw=x[0],ct=x[1])) for x in ((1,1),(.8,1.2),(.5,1.5),(.35,1.6),(.2,1.7),(0,1.8))]+[('stress %s'%x,dict(cs=x)) for x in (0,.4,.7,1)]+[('separate mixes',dict(sep=1))]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,[o for _,o in T]))
    for (n,_),r in zip(T,R): print(f'{n:22} {r[0]:7.2f} ({r[0]-R[0][0]:+.2f})  strengths 0/2/3/4.2/5.8/8/11/14',np.round(r[1],2),'' if r[2] is None else np.round(r[2],2))
