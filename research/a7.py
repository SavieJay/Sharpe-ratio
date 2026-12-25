import json,numpy as np
src=open('a3.py').read().split("def LL")[0]; exec(src)
Hs=[6,12,24,48,96,192]; Ks=[.15,.3,.5,.75,1.]
def LLH(f,which=None):
    n,e,iv,ok,st,b,fac=prep(f); own=np.array(f['own'])
    z=9/(8+e*e/iv)*e/iv; info=(9/11)/iv
    s=np.where(st,.2,1.)[:,None]*np.sqrt(own/8760); z=z*ok[:,None]; info=info*ok[:,None]*(7/8)
    out=np.zeros((len(Hs),len(Ks)))
    zd=(z*s).sum(0); dd=(info*s*s).sum(0)
    def marg(h): 
        L=[]
        for t2 in tau2s: L.append(0 if t2==0 else (.5*h*h/(dd+1/t2)-.5*np.log(1+t2*dd)).sum())
        L=np.array(L); m=L.max(); return m+np.log((ptau*np.exp(L-m)).sum())
    base=marg(zd)
    for a,H in enumerate(Hs):
        phi=2**(-1/H)
        X=np.zeros((n,8)); acc=np.zeros(8)
        for t in range(n-1): acc=phi*acc+e[t]; X[t+1]=-acc
        for c,K in enumerate(Ks):
            k=(1-phi)*K; out[a,c]=k*(z*X).sum()-.5*k*k*(info*X*X).sum()+marg(zd-k*(info*X*s).sum(0))-base
    return out
if __name__=='__main__':
    A=np.array([LLH(f) for f in F]); Q=np.hstack([np.zeros((len(F),1)),A.reshape(len(F),-1)]); w=np.ones(Q.shape[1])/Q.shape[1]; w[0]=.5; w/=w.sum()
    for _ in range(4000): R=w*np.exp(Q); tot=R.sum(1,keepdims=True); w=(R/tot).mean(0)
    cols=[(h,k) for h in Hs for k in Ks]; print('LL gain %.2f'%np.log(tot).sum(),'none %.2f'%w[0],[(cols[i-1],round(float(w[i]),2)) for i in np.argsort(-w) if i and w[i]>.02])
    for a,h in enumerate(Hs): print(h,[round(max(float(np.log(1-p+p*np.exp(A[:,a,c])).sum()) for p in (.05,.1,.2,.3,.5,.7)),1) for c in range(len(Ks))])
    for name,W in (('flat30',.3/30),('flat15',.15/30)):
        v=np.full(31,W); v[0]=1-W*30; print(name,'LL gain %.2f'%np.log((v*np.exp(Q)).sum(1)).sum(), 'P(on) top',np.round(np.sort(1-v[0]/((v*np.exp(Q)).sum(1)))[::-1][:10],2))
    print('best paths',[(int(p),round(float(A[p].max()),1),cols[int(A[p].argmax())]) for p in np.argsort(-A.max((1,2)))[:9]])
