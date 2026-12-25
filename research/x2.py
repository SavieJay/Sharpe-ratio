import json,numpy as np,sys
from scipy.optimize import minimize
def load(k): return json.load(open(f'x_{k}.json'))
MID=np.linspace(-.35,.35,29)
def ll(path,gap,sig,turn,ret=False):
    x=path['x']; st=path['st']; m=MID[:,None]; lv=np.array([-gap,gap])[None]
    s=.5*(1-np.exp(-2/turn)); A=np.array([[1-s,s],[s,1-s]]); p=np.full((len(MID),2),.5); L=np.zeros(len(MID)); F=[]
    for t in range(len(x)):
        if st[t]: p=np.full((len(MID),2),.5); F.append(None); continue
        p=p@A
        if x[t] is not None and t>=12:
            z=(max(min(x[t],1.2),-1.2)-m-lv)/sig; e=np.exp(-.5*z*z)/sig; p=p*e; c=p.sum(1,keepdims=True); p=p/c; L+=np.log(c[:,0])
        F.append(p)
    pr=-.5*(MID/.15)**2; w=L+pr; top=w.max(); tot=top+np.log(np.exp(w-top).mean())
    return tot
def nll(th,D): g,s,t=np.exp(th); return -sum(ll(p,g,s,t) for p in D)
if __name__=='__main__':
    D=load(sys.argv[1]); r=minimize(nll,np.log([.12,.3,300]),args=(D,),method='Nelder-Mead',options=dict(xatol=.02,fatol=.1,maxiter=60))
    print(sys.argv[1],'gap %.3f sigma %.3f turning %.0f'%tuple(np.exp(r.x)),'LL %.1f'%-r.fun,'| gap 0: %.1f'%-nll(np.log([1e-4,.33,300]),D),'| head-like gap .113 sigma .577: %.1f'%-nll(np.log([.113,.577,345]),D),'gap .113 best sigma: %.1f'%max(-nll(np.log([.113,s,345]),D) for s in (.3,.32,.34)))
