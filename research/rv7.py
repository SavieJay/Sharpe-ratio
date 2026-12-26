# Is the pull on the samples one speed for a whole path, or tied to the phase of the day, the level of drift, or a hard band? Also the pair with a drifting level.
import numpy as np,json
from concurrent.futures import ProcessPoolExecutor
src=open('rv3.py').read().split("P=(.1,.2")[0]
src=src.replace("g=s+a*Z;","\n    if 'nl' in o: sdx=np.sqrt(own/(2*(k+1-ph)));q0=np.abs(X)/sdx;a=a*np.clip(q0,.2,3)**o['nl']\n    if 'half' in o: hf=np.arange(n)<n//2;a=a*np.where(hf,o['half'][0],o['half'][1])[:,None]\n    if 'day' in o: a=a*(1+o['day']*np.cos(2*np.pi*(np.arange(n)+1)/24))[:,None]\n    g=s+a*Z;")
exec(src)
P=(.1,.2,.3,.4,.5,.7,1);MEM=[96,300,1e9];KS=[.002,.003,.0045,.0065,.009,.013,.019]
def job(o):
    b=np.array([one(d,1e9,0,{}) for d in D]);best=(-9,)
    for H in MEM:
        for k in KS:
            v=np.array([one(d,H,k,dict(o,lim=5)) for d in D])-b
            for p in P: best=max(best,(np.log(1-p+p*np.exp(v)).sum(),min(H,9999),k,p))
    return best
T=[('one speed',{})]+[('pull grows with distance ^%s'%x,dict(nl=x)) for x in (-.5,.5,1,2)]+[('first/second half %s'%(x,),dict(half=x)) for x in ((1,0),(0,1),(1,.5),(.5,1))]+[('time of day %s'%x,dict(day=x)) for x in (-.7,.7)]
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        for (n,_),r in zip(T,ex.map(job,[o for _,o in T])): print(f'{n:32} gain {r[0]:5.1f}  memory {r[1]:.0f} pull {r[2]} share {r[3]}')
