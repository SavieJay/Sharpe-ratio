import json,numpy as np
for f in ('br_smp.json','br_sim.json'):
    A=[];
    for p in json.load(open(f)):
        B=np.array(p['B']); n=len(p['mv']); iv=np.array(p['iv']).reshape(n,8); mv=np.array(p['mv']); b=np.array(p['beta']); ok=np.array(p['ok'],bool); r=B[:,:,3]; w=b/iv; fa=(r*w).sum(1)/((w*b).sum(1)+1/mv); e=(r-np.outer(fa,b))/np.sqrt(iv); tv=iv+b*b*mv[:,None]
        u=(B[:,:,0]-r/12)/np.sqrt(tv*11/144); zt=r/np.sqrt(tv); up=(B[:,:,1]-np.maximum(np.maximum(r,B[:,:,0]),0))/np.sqrt(tv); dn=(np.minimum(np.minimum(r,B[:,:,0]),0)-B[:,:,2])/np.sqrt(tv); zf=np.abs(fa)/np.sqrt(mv)
        for t in np.where(ok)[0]:
            for i in range(8): A.append((u[t,i],e[t,i],zt[t,i],up[t,i]+dn[t,i],zf[t]))
    A=np.array(A); print(f,len(A),'first-step noise: variance %.3f kurtosis %.2f'%((A[:,0]**2).mean(),(A[:,0]**4).mean()/(A[:,0]**2).mean()**2)); 
    for nm,c in (('own shock',1),('market move',4)):
        x=np.abs(A[:,c]); q=[0,.5,1,1.5,2,3,99]; print('  by size of',nm,[f'{(A[(x>=a)&(x<b_),0]**2).mean():.2f}' for a,b_ in zip(q,q[1:])],'overshoot',[f'{A[(x>=a)&(x<b_),3].mean():.2f}' for a,b_ in zip(q,q[1:])])
