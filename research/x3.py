import json,numpy as np
from x2 import load,MID
from d1 import unpack,M
F=json.load(open('fitb.json')); D=load('smp')
def smooth(path,gap,sig,turn):
    x=path['x']; st=path['st']; n=len(x); m=MID[:,None]; lv=np.array([-gap,gap])[None]; s=.5*(1-np.exp(-2/turn)); A=np.array([[1-s,s],[s,1-s]])
    E=np.ones((n,len(MID),2)); a=np.zeros((n,len(MID),2)); p=np.full((len(MID),2),.5); L=np.zeros(len(MID))
    for t in range(n):
        if st[t]: p=np.full((len(MID),2),.5); a[t]=p; continue
        p=p@A
        if x[t] is not None and t>=12: z=(max(min(x[t],1.2),-1.2)-m-lv)/sig; E[t]=np.exp(-.5*z*z)
        p=p*E[t]; c=p.sum(1,keepdims=True); p=p/c; L+=np.log(c[:,0]); a[t]=p
    b=np.full((len(MID),2),.5); up=np.zeros(n); w=L-.5*(MID/.15)**2; w=np.exp(w-w.max()); w/=w.sum()
    for t in range(n-1,-1,-1):
        if st[t]: b=np.full((len(MID),2),.5); up[t]=.5; continue
        g=a[t]*b; g/=g.sum(1,keepdims=True); up[t]=w@g[:,1]
        b=(E[t]*b)@A; b/=b.sum(1,keepdims=True)
    return up
taus=np.array([1.5,2,3,4.2,5.8,8,11,15])
def paths(f):
    out=[]
    for i,q in enumerate(F):
        u=f(i); b=q['bl']; k=0; up=[]
        for z in b: up.append(np.mean(u[k:k+z['h']])); k+=z['h']
        out.append((np.array([z['s'] for z in b]),np.array(up),np.array([z['sc'] for z in b]),np.array([unpack(z['I']) for z in b])))
    return out
def table(P,wk,sg,stress=.2):
    A=np.zeros((len(P),len(taus)+1))
    for p,(st,up,S,I) in enumerate(P):
        m=np.where(st==1,stress,wk+(sg-wk)*up); q=np.where(st==1,stress**2,wk**2+(sg**2-wk**2)*up); T=np.tensordot(q,I,1); w,V=np.linalg.eigh(T); y=V.T@(m@S); w=np.maximum(w,0)
        for j,t in enumerate(taus): A[p,j+1]=.5*np.sum(y*y/(w+1/t**2))-.5*np.sum(np.log1p(t*t*w))
    return A
def mix(A):
    w=np.ones(A.shape[1])/A.shape[1]
    for _ in range(800): R=w*np.exp(A-A.max(1,keepdims=True)); s=R.sum(1,keepdims=True); w=(R/s).mean(0)
    return (np.log(s[:,0])+A.max(1)).sum(),w
head=lambda i: np.repeat([1/(1+np.exp(-z['o']/(.025*z['h']))) for z in F[i]['bl']],[z['h'] for z in F[i]['bl']])
C={'head reader':head}
for g,s,t in ((.113,.32,345),(.164,.325,52),(.16,.325,120),(.16,.325,250),(.2,.325,250),(.2,.325,100),(.14,.45,250)): C[f'gap {g} sig {s} turn {t}']=(lambda U:lambda i:U[i])([smooth(p,g,s,t) for p in D])
if __name__=='__main__':
    for n,f in C.items():
        P=paths(f); u=np.concatenate([x[1][x[0]==0] for x in P]); print(f'{n:32} sure {np.mean((u<.1)|(u>.9)):.2f} up {u.mean():.2f} | drift LL by calm multiple:',' '.join(f'{w}:{mix(table(P,w,1))[0]:.1f}' for w in (0,.15,.3,.48,.65,.8,1)))
