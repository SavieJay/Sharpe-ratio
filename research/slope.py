import re,random,numpy as np
random.seed(11); src=open('nudge.py').read(); C=eval(src[src.index('C=[')+2:src.index('\nN=')]); names=['drift memory','cov memory','slow var memory','fast var up','fast var down','depth memory','tail weight nu','stress discount (depth)','cov shrink','cov clip','risk by own depth','risk by market depth','shadow clip','confidence slope','risk aversion','cost weight','first-trade cost weight']
Z=np.array([[random.gauss(0,1) for _ in C] for _ in range(100)])
def sr(f): R={l.split()[0]:float(re.search(r'SR\s+(-?[\d.]+)',l)[1]) for l in open(f)}; return np.array([R[f'n4_{i:02d}'] for i in range(100)]),R['n4']
(a,pa),(b,pb)=sr('na.txt'),sr('nb.txt'); X=np.column_stack([np.ones(100),Z,Z**2-1]); 
def ols(y):
    A=np.linalg.pinv(X.T@X); w=A@X.T@y; u=y-X@w; return w,np.sqrt(np.diag(A)*(u@u)/(100-X.shape[1])),1-u.var()/y.var()
(wa,ea,ra),(wb,eb,rb)=ols(a),ols(b); print('fit R2 %.2f / %.2f'%(ra,rb)); print('effect on Sharpe of raising a constant by one nudge: samples | simulator || curvature samples | simulator')
for i,n in enumerate(names): print(f'{n:26} {wa[1+i]:+.2f}±{ea[1+i]:.2f} | {wb[1+i]:+.2f}±{eb[1+i]:.2f} (z {(wa[1+i]-wb[1+i])/np.hypot(ea[1+i],eb[1+i]):+.1f}) || {wa[18+i]:+.2f}±{ea[18+i]:.2f} | {wb[18+i]:+.2f}±{eb[18+i]:.2f}')
