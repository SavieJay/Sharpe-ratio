import json,numpy as np,sys
def build(fn,H=24):
    Y=[];X=[];G=[];names=None
    for p in json.load(open(fn)):
        c=np.array(p['c']); o=np.array(p['o']); r=np.diff(c,axis=0); L=p['log']; last=L[-1]; b=np.array(last['b']); v=np.array(last['v']); m=last['m']
        w=b/v; f=(r@w)/(w@b+1/m); e=r-np.outer(f,b); sd=np.sqrt(v); e=np.clip(e/sd,-4,4); cs=np.vstack([np.zeros(8),np.cumsum(e,0)]) # cs[t]: through close of hour t
        tot=np.vstack([np.zeros(8),np.cumsum(np.clip(r/sd,-5,5),0)]); dm=np.vstack([np.zeros(8),np.cumsum(r-r.mean(1,keepdims=True),0)])
        for d in L:
            if d['e']%12 or d['s']: continue
            t=167+d['e']
            if t+1+H>=len(o): continue
            y=(o[t+1+H]-o[t+1]); fy=(y@w)/(w@b+1/m/1); y=(y-b*fy)/sd/np.sqrt(H)
            mu=np.array(d['mu'])-.5*(np.array(d['v'])+np.array(d['b'])**2*d['m']); g=(mu@w)/(w@b+1/m); z=(mu-b*g)/sd*np.sqrt(H)
            im=np.array(d['im']); g=(im@w)/(w@b+1/m); q=(im-b*g)/sd*np.sqrt(H)*55
            F={'model':z,'reference':q}
            for a in (3,12,24,48,96,168): F[f'own past {a}h']=(cs[t]-cs[t-a])/np.sqrt(a)
            F['own past all']=cs[t]/np.sqrt(t)
            for a in (24,96,168): F[f'total past {a}h']=(tot[t]-tot[t-a])/np.sqrt(a)
            k=cs[t]-cs[t-168]; F['own rank 168h']=(np.argsort(np.argsort(k))-3.5)/2.3
            k=dm[t]-dm[t-168]; F['dollar rank 168h']=(np.argsort(np.argsort(k))-3.5)/2.3
            hi=np.array([1,3,4,7]); lo=np.array([0,2,5,6]); s=(cs[t]-cs[t-96])/np.sqrt(96); pe=np.zeros(8)
            for grp in (hi,lo):
                for i in grp: pe[i]=s[[j for j in grp if j!=i]].mean()
            F['own group peers 96h']=pe; F['last hour']=e[t-1]; F['jump 24h']=(e[t-24:t]*(np.abs(e[t-24:t])>2.8)).sum(0)
            F['high-vol dummy x sign']=np.isin(np.arange(8),hi)*z; F['model^3']=z**3/ .02
            names=list(F); X.append(np.array([F[n] for n in names]).T); Y.append(y); G+= [p['id']]*8
    return np.concatenate(Y),np.concatenate(X),np.array(G),names
def fit(Y,X,G,cols):
    x=X[:,cols]; A=np.linalg.inv(x.T@x); b=A@(x.T@Y); u=Y-x@b; S=np.zeros((len(cols),)*2)
    for g in np.unique(G): k=x[G==g].T@u[G==g]; S+=np.outer(k,k)
    return b,np.sqrt(np.diag(A@S@A))
for H in ((12,48) if __name__=='__main__' else ()):
    a=build('ft_smp.json',H); s=build('ft_sim.json',H); n=a[3]; print('horizon',H,'obs',len(a[0]),len(s[0])); 
    for i,k in enumerate(n):
        c=[0] if i==0 else [0,i]; ba,ea=fit(*a[:3],c); bs,es=fit(*s[:3],c); print(f'  {k:24} samples {ba[-1]:+.3f}±{ea[-1]:.3f}  sim {bs[-1]:+.3f}±{es[-1]:.3f}  gap z {(ba[-1]-bs[-1])/np.hypot(ea[-1],es[-1]):+.1f}   (model slope beside it {ba[0]:.2f} / {bs[0]:.2f})')
