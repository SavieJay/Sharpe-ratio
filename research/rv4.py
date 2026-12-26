# Joint prior of drift strength and pull on the samples (EM, lightly held), with controls; and evidence per path.
import json,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
exec(open('rv3.py').read().split("P=(.1,.2")[0].replace("L=np.array(L);M_=L.max();return M_+np.log(np.exp(L-M_).sum())+q","return np.array(L)-np.log(PT)+q"))
KS=[.002,.003,.0045,.0065,.009,.013,.019];MEM=[48,96,200,400,1e9]
def job(d): b=one(d,1e9,0,{});return np.array([b]+[one(d,H,k,dict(lim=5)) for H in MEM for k in KS])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: A=np.array(list(ex.map(job,D)))   # path x (none + pulls) x tau
    np.save('rv4.npy',A);n=len(A);S=A.reshape(n,-1)
    pr=np.concatenate([[.75],np.full(35,.25/35)])[:,None]*np.array([.22,.13,.25,.25,.12,.03]);w=pr.ravel().copy()
    for it in range(400):
        R=w*np.exp(S-S.max(1,keepdims=True));R/=R.sum(1,keepdims=True);w=(R.sum(0)+4*pr.ravel())/(n+4)
    W=w.reshape(36,6);print('share of paths without a pull %.2f'%W[0].sum());print('drift strengths 0/3/4.2/5.8/8/11 without a pull',np.round(W[0]/W[0].sum(),2),'with one',np.round(W[1:].sum(0)/W[1:].sum(),2))
    G=W[1:].sum(1).reshape(5,7);print('pull (cols)',KS);[print('  memory %5.0f'%min(H,9999),np.round(g*100,1)) for H,g in zip(MEM,G)]
    p=R.reshape(n,36,6)[:,1:].sum((1,2));print('posterior of a pull by path',np.round(np.sort(p)[::-1],2))
