import json,numpy as np,sys
src=open('a3.py').read().split("def LL")[0]; exec(src)
MEM=[12,24,48,96,192,1e9]; KS=[.004,.008,.014,.022,.035,.055]
T2=np.array([0,9,17.6,33.6,64,121]); PT=np.array([.15,.15,.25,.25,.15,.05])
def LLG(f,mode='own'):
    n,e,iv,ok,st,b,fac=prep(f); own=np.array(f['own']); r=np.array(f['r']).reshape(n,8)
    z=9/(8+e*e/iv)*e/iv; info=(9/11)/iv*.9; s=np.where(st,.2,1.)[:,None]*np.sqrt(own/8760); z=z*ok[:,None]; info=info*ok[:,None]
    zd=(z*s).sum(0); dd=(info*s*s).sum(0); src=e if mode=='own' else r if mode=='price' else r-r.mean(1,keepdims=True)
    def marg(h):
        L=np.array([0 if t==0 else (.5*h*h/(dd+1/t)-.5*np.log(1+t*dd)).sum() for t in T2])+np.log(PT); m=L.max(); return m+np.log(np.exp(L-m).sum())
    b0=marg(zd); out=np.zeros((len(MEM),len(KS)))
    lim=6*np.sqrt(iv)
    for a,H in enumerate(MEM):
        m=2**(-1/H); X=np.zeros((n,8)); x=np.zeros(8)
        for t in range(n-1): x=m*x+np.clip(src[t],-lim[t],lim[t]); X[t+1]=-x
        c1=(z*X).sum(); c2=(info*X*X).sum(); xs=(info*X*s).sum(0)
        for c,k in enumerate(KS): out[a,c]=k*c1-.5*k*k*c2+marg(zd-k*xs)-b0
    return out
def em(A):
    Q=np.hstack([np.zeros((len(A),1)),A.reshape(len(A),-1)]); w=np.full(Q.shape[1],.5/(Q.shape[1]-1)); w[0]=.5
    for _ in range(3000): R=w*np.exp(Q); t=R.sum(1,keepdims=True); w=(R/t).mean(0)
    return np.log(t).sum(),w
if __name__=='__main__':
    kind,mode=sys.argv[1:3]; FF=json.load(open(kind)); A=np.array([LLG(f,mode) for f in FF]); L,w=em(A); cols=[(h if h<1e8 else 'inf',k) for h in MEM for k in KS]
    print(kind,mode,'free mixture LL %.1f none %.2f'%(L,w[0]),[(cols[i-1],round(float(w[i]),2)) for i in np.argsort(-w) if i and w[i]>.015]); g=lambda a,c,p:np.log(1-p+p*np.exp(A[:,a,c])).sum()
    print('  best prevalence LL by memory(rows) x speed(cols):'); [print('  ',str(h if h<1e8 else 'inf').rjust(4),' '.join('%6.1f'%max(g(a,c,p) for p in (.03,.06,.1,.2,.3,.5,.8)) for c in range(len(KS)))) for a,h in enumerate(MEM)]
    B=np.log(np.exp(A).mean((1,2))); print('  flat-grid evidence sorted',np.round(np.sort(B)[::-1][:9],1),'LL at prevalence .1/.2/.35/.5:',[round(float(np.log(1-p+p*np.exp(B)).sum()),1) for p in (.1,.2,.35,.5)])
