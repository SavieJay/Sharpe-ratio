import json,numpy as np
F=json.load(open('fit.json'))
J,SO=2,5
tau2s=[0,3**2,4.2**2,5.8**2,8**2]; ptau=np.array([.25,.12,.29,.25,.09]); 
spans=[6,12,24,48,96,192]; ks=[0,.003,.006,.01,.015,.022,.03,.045,.065]
def prep(f):
    n=f['n']; r=np.array(f['r']).reshape(n,8); iv=np.array(f['iv']).reshape(n,8); mv=np.array(f['mv']); b=np.array(f['beta']); ok=np.array(f['ok'],bool); st=np.array(f['stress'],bool)
    fac=np.zeros(n); 
    w=1/iv; w2=np.ones((n,8))
    for _ in range(4):
        num=(w2*w*b*r).sum(1); den=1/mv+(w2*w*b*b).sum(1); fac=num/den; e=r-np.outer(fac,b); w2=9/(8+e*e/iv)
    return n,e,iv,ok,st,b,fac
def LL(f,mode):
    n,e,iv,ok,st,b,fac=prep(f); own=np.array(f['own'])
    z=9/(8+e*e/iv)*e/iv; info=(9/11)/iv   # score & info for location
    s=np.where(st,.2,1.)[:,None]*np.sqrt(own/8760)
    z=z*ok[:,None]; info=info*ok[:,None]*(7/8)
    raw=np.cumsum(e if mode!='price' else np.array(f['r']).reshape(n,8),0)
    if mode=='demean': 
        rr=np.cumsum(np.array(f['r']).reshape(n,8),0); raw=rr-rr.mean(1,keepdims=True)
    out=np.zeros((len(spans),len(ks)))
    for a,sp in enumerate(spans):
        al=1-.5**(1/sp); ema=np.zeros(8); x=np.zeros((n,8))
        for t in range(n-1):
            ema+=al*(raw[t]-ema); x[t+1]=ema-raw[t]
        x=np.clip(x,-60*np.sqrt(own),60*np.sqrt(own)); x[:24]=0
        zx=(z*x).sum(); xx=(info*x*x).sum(); xd=(info*x*s).sum(0); zd=(z*s).sum(0); dd=(info*s*s).sum(0)
        for c,k in enumerate(ks):
            h=zd-k*xd; L=[]
            for t2 in tau2s:
                L.append(k*zx-.5*k*k*xx+ (0 if t2==0 else (.5*h*h/(dd+1/t2)-.5*np.log(1+t2*dd)).sum()))
            L=np.array(L); m=L.max(); out[a,c]=m+np.log((ptau*np.exp(L-m)).sum())
    return out
for mode in ('own','demean','price'):
    A=np.array([LL(f,mode) for f in F]); A=A-A[:,:1,:1]
    # EM over mixture weights
    P=A.reshape(len(F),-1).copy(); cols=[(s,k) for s in spans for k in ks]
    keep=[i for i,(s,k) in enumerate(cols) if k>0]; Q=np.hstack([np.zeros((len(F),1)),P[:,keep]]); w=np.ones(Q.shape[1])/Q.shape[1]
    for _ in range(3000):
        R=w*np.exp(Q); tot=R.sum(1,keepdims=True); w=(R/tot).mean(0)
    print(mode,'mixture LL gain %.2f'%np.log(tot).sum(),'P(none)=%.2f'%w[0],[ (cols[keep[i-1]],round(w[i],2)) for i in np.argsort(-w) if i and w[i]>.02])
    # common-k
    S=A.sum(0); 
    print(' per span single-(k) 50/50 mix gain:'); 
    for a,sp in enumerate(spans): print('  ',sp,[round(float(np.log(.6+.4*np.exp(A[:,a,c])).sum()),1) for c in range(1,len(ks))])
    print(' max per path LLR',np.round(np.sort(A.max((1,2)))[::-1][:12],1))
