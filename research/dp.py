import json,numpy as np
D=json.load(open('depth.json')); F=json.load(open('fit.json')); from x3 import smooth; X=json.load(open('x_smp.json'))
gaps=[];lead={l:[] for l in (1,3,12,24)}; reg=[];lev=[]
for p,(d,f,xx) in enumerate(zip(D,F,X)):
    o,c,pr=map(np.array,(d['o'],d['c'],d['p'])); g=o[1:]-c[:-1]; med=np.median(g,1); gaps+=list(med); st=np.array(f['stress'],bool)
    dc=c-c.mean(0); 
    iv=np.array(f['iv']).reshape(-1,8); mv=np.array(f['mv']); b=np.array(f['beta']); r=np.diff(pr,axis=0); w=b/iv; fac=(w*r).sum(1)/((w*b).sum(1)+1/mv); e=(r-np.outer(fac,b))/np.sqrt(iv)
    chg=np.diff(c,axis=0); chg=chg-np.where(np.abs(np.median(chg,1,keepdims=True))>.1,np.median(chg,1,keepdims=True),0)
    for l in lead:
        a=np.array([chg[max(0,t-l+1):t+1].sum(0) for t in range(len(chg)-1)]); lead[l].append((np.clip(a/a.std(),-4,4)*np.clip(e[1:],-4,4)).ravel())
    up=smooth(xx,.14,.33,250); ns=~st; cd=c[1:].mean(1); 
    for q in range(30,len(up)):
        pass
    hi=ns&(up>.85); lo=ns&(up<.15)
    if hi.sum()>30 and lo.sum()>30: lev.append(cd[hi].mean()-cd[lo].mean()); reg.append(chg[hi].std()/chg[lo].std())
g=np.abs(np.array(gaps)); print('common open-depth gap |x| quantiles 50/90/99/99.5/99.9',np.quantile(g,[.5,.9,.99,.995,.999]).round(4),'counts >.003,.01,.03,.1:',[(g>x).sum() for x in (.003,.01,.03,.1)],'of',len(g))
for l in lead: x=np.concatenate(lead[l]); print(f'depth change over {l}h vs next own return: corr {x.mean():+.4f} ± {x.std()/np.sqrt(len(x)):.4f}')
lev=np.array(lev); print('mean log depth trend minus calm %.4f ± %.4f'%(lev.mean(),lev.std()/np.sqrt(len(lev))),' depth-noise ratio %.3f ± %.3f'%(np.mean(reg),np.std(reg)/np.sqrt(len(reg))),'paths',len(lev))
