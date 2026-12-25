import json,numpy as np,sys
F=json.load(open('fitb.json')); M=8; idx=np.tril_indices(M)
def unpack(I): A=np.zeros((M,M)); A[idx]=I; return A+A.T-np.diag(np.diag(A))
P=[[(b['s'],b['h'],b['o'],np.array(b['sc']),unpack(b['I'])) for b in f['bl']] for f in F]
def loglik(path,tau,H,stress=.2,trend=0.):
    # information-filter for d ~ AR1(half-life H hours), sd tau; obs per block: score s, info I at location mult*d
    m=np.zeros(M); C=np.eye(M)*tau*tau; L=0
    for (s,h,o,sc,I) in path:
        phi=2**(-h/H) if H else 1.
        m=phi*m; C=phi*phi*C+(1-phi*phi)*tau*tau*np.eye(M)
        c=stress if s else 1+trend*np.tanh(o/2)   # odds of the trend phase from bar width
        A=c*c*I; b=c*sc-A@m; L+=c*sc@m-.5*m@A@m
        S=np.eye(M)+C@A; Ci=np.linalg.solve(S,C)
        L+=.5*b@Ci@b-.5*np.linalg.slogdet(S)[1]
        m=m+Ci@b; C=(Ci+Ci.T)/2
    return L
taus=[2,3,4.2,5.8,8,11]
def mix(H,**k):
    A=np.array([[0]+[loglik(p,t,H,**k) for t in taus] for p in P]); w=np.ones(A.shape[1])/A.shape[1]
    for _ in range(800): R=w*np.exp(A); s=R.sum(1,keepdims=True); w=(R/s).mean(0)
    return np.log(s).sum(),w,A
if __name__=='__main__':
    for H in (0,4000,2000,1000,500,250,120,60): L,w,_=mix(H); print('half-life',H or 'const','LL %.2f'%L,'weights none/2/3/4.2/5.8/8/11',np.round(w,2))
