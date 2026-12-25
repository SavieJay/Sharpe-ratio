import json,numpy as np
src=open('a7.py').read().split("if __name__")[0]; exec(src)
def stat(FF):
    A=np.array([LLH(f) for f in FF]); s=[A[:,3:5,1:].reshape(len(FF),-1), A.reshape(len(FF),-1)]
    slow=np.log(np.mean(np.exp(A[:,2:5,1:].reshape(len(FF),-1)),1)); fast=np.log(np.mean(np.exp(A[:,0:2,:3].reshape(len(FF),-1)),1)); return slow,fast,A
R={}
for n,p in (('samples','fit.json'),('none','fs0.json'),('strong','fs1.json'),('weak','fs2.json')): R[n]=stat(json.load(open(p)))[:2]
for n,(s,f) in R.items(): print(f'{n:8} n={len(s)} slow-reversion evidence (nats): mean {s.mean():6.2f} share>1 {np.mean(s>1):.2f} >2 {np.mean(s>2):.2f} >4 {np.mean(s>4):.2f} top {np.round(np.sort(s)[::-1][:6],1)} | fast mean {f.mean():.2f} >1 {np.mean(f>1):.2f} >2 {np.mean(f>2):.2f}')
from scipy.stats import gaussian_kde
s=R['samples'][0]; k0=gaussian_kde(np.clip(R['none'][0],-6,8)); 
for n in ('strong','weak'):
    k1=gaussian_kde(np.clip(R[n][0],-6,8)); L=[np.log((1-p)*k0(np.clip(s,-6,8))+p*k1(np.clip(s,-6,8))).sum() for p in (0,.05,.1,.15,.2,.3,.4,.6)]; print('prevalence',n,'at 0/.05/.1/.15/.2/.3/.4/.6: LL',np.round(np.array(L)-L[0],2))
