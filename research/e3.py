import numpy as np
from e1 import table,taus,mix
A=table(.65,1.35,.2); print('taus',[0,*taus]); L,w=mix(A); print('MLE mixture LL %.2f'%L,np.round(w,2))
def fixed(p): p=np.array(p)/sum(p); m=A.max(1); return (np.log((p*np.exp(A-m[:,None])).sum(1))+m).sum()
# columns: none 1.5 2 3 4.2 5.8 8 11 15
C={'head prior':[.25,0,0,.12,.29,.25,.08,.01,0],'no zero':[0,0,0,.12,.29,.25,.08,.01,0],'stronger':[.1,0,0,.12,.2,.25,.25,.08,0],'stronger, none .25':[.25,0,0,.1,.15,.2,.22,.08,0],'log-flat 3-11':[.1,0,0,.18,.18,.18,.18,.18,0],'uniform tau 0-10':[.08,.1,.1,.14,.16,.2,.22,0,0]}
for n,p in C.items(): print(n.ljust(20),'%.2f'%fixed(p))
P=np.exp(A-A.max(1,keepdims=True))*np.array([.1,.05,.05,.14,.16,.2,.2,.08,.02]); P/=P.sum(1,keepdims=True); print('posterior mean strength by path',np.round(P@np.array([0,*taus]),1))
