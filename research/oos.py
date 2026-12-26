import json,numpy as np
def score(fn,H=12):
    out=[]
    for d in json.load(open(fn)):
        a=np.zeros(5);ps=[]
        for r in d['rows']:
            y=np.array(r['y']);b=np.array(r['beta']);v=np.array(r['own'])*1.38*H;w=b/v;f=(w*y).sum()/((w*b).sum()+1/(r['mk']*1.13*H));e=np.clip((y-b*f)/np.sqrt(v),-3.5,3.5)
            P=np.array(r['plain'])*H/np.sqrt(v);Q=np.array(r['pulled'])*H/np.sqrt(v);a+=[(P*e-.5*P*P).sum(),(Q*e-.5*Q*Q).sum(),(P*e).sum(),(Q*e).sum(),0];ps.append((P*P).sum());a[4]+=(Q*Q).sum()
        out.append(np.r_[a,sum(ps)])
    return np.array(out)
for n,f in (('samples','oos_smp.json'),('simulated','oos_sim.json')):
    s=score(f);k=len(s);m=s.mean(0)*32;e=s.std(0,ddof=1)/k**.5*32;d=s[:,1]-s[:,0];print(f'{n:10} per 32 paths: plain {m[0]:.1f}±{e[0]:.1f}  pulled {m[1]:.1f}±{e[1]:.1f}  difference {d.mean()*32:+.1f}±{d.std(ddof=1)/k**.5*32:.1f} | calibration (forecast x move)/(forecast^2): plain {m[2]/m[5]:.2f} pulled {m[3]/m[4]:.2f}')
    if k==32: print('   by path',' '.join(f'{i}:{x:+.1f}' for i,x in enumerate(d) if abs(x)>.35))
