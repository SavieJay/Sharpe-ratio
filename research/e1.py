import json,numpy as np,itertools
from d1 import unpack,M
F=json.load(open('fitb.json')); taus=np.array([1.5,2,3,4.2,5.8,8,11,15])
P=[]
for f in F:
    b=f['bl']; L=np.array([x['o']/(.025*x['h']) for x in b]); up=1/(1+np.exp(-L)); st=np.array([x['s'] for x in b])
    P.append((st,up,np.array([x['sc'] for x in b]),np.array([unpack(x['I']) for x in b])))
def table(wk,sg,stress):
    A=np.zeros((len(P),len(taus)+1))
    for p,(st,up,S,I) in enumerate(P):
        m=np.where(st==1,stress,wk+(sg-wk)*up); q=np.where(st==1,stress**2,wk**2+(sg**2-wk**2)*up)
        s=m@S; T=np.tensordot(q,I,1); w,V=np.linalg.eigh(T); y=V.T@s; w=np.maximum(w,0)
        for j,t in enumerate(taus): A[p,j+1]=.5*np.sum(y*y/(w+1/t**2))-.5*np.sum(np.log1p(t*t*w))
    return A
def mix(A):
    w=np.ones(A.shape[1])/A.shape[1]
    for _ in range(1500): R=w*np.exp(A-A.max(1,keepdims=True)); s=R.sum(1,keepdims=True); w=(R/s).mean(0)
    return (np.log(s[:,0])+A.max(1)).sum(),w
if __name__=='__main__':
    allup=np.concatenate([u[s==0] for s,u,_,_ in P]); print('share of blocks up<.1 / .1-.9 / >.9',[round(x,2) for x in ((allup<.1).mean(),((allup>=.1)&(allup<=.9)).mean(),(allup>.9).mean())])
    print('LL by calm multiple (trend=1, stress .2)')
    for wk in (0,.15,.3,.48,.65,.8,1,1.25): L,w=mix(table(wk,1,.2)); print(f'{wk:5} {L:7.2f}',np.round(w,2))
    print('LL by stress multiple (trend=1), calm .3 and .48')
    for s in (-.3,0,.2,.4,.7,1): print(s,*['%.2f'%mix(table(wk,1,s))[0] for wk in (.3,.48)])
