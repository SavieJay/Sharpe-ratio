import json,numpy as np
F=json.load(open('fit.json')); D=json.load(open('depth.json')); sh=[];ep=[];ln=[]
for f in F:
    s=np.array(f['stress']); sh.append(s.mean()); d=np.diff(np.concatenate([[0],s,[0]])); a=np.where(d==1)[0]; b=np.where(d==-1)[0]; ep.append(len(a)); ln+=list(b-a)
print('samples:   stress share %.3f episodes per path %.2f mean length %.0f h; paths with stress %.2f; stressed vol multiple %.2f'%(np.mean(sh),np.mean(ep),np.mean(ln),np.mean(np.array(sh)>0),np.mean([f['stressed'] for f in F if sum(f['stress'])])))
print('   stress share by path',np.round(np.sort(sh)[::-1],2))
def slope(x,y): # path-clustered
    n=np.array([ (a*b).sum() for a,b in zip(x,y)]); d=np.array([(a*a).sum() for a in x]); s=n.sum()/d.sum(); return s,np.sqrt(((n-s*d)**2).sum())/d.sum()
for L in (24,120):
    X=[];Y=[];XM=[];YM=[];SX=[];SY=[];DS=[];DY=[]
    for f,d in zip(F,D):
        c=np.array(d['c'])[1:]; st=np.array(f['stress'],bool); iv=np.array(f['iv']).reshape(-1,8); mv=np.array(f['mv']); b=np.array(f['beta']); v=np.array(f['v']).reshape(-1,8); r=np.array(f['r']).reshape(-1,8); w=b/iv; fac=(r*w).sum(1)/((w*b).sum(1)+1/mv); e=(r-np.outer(fac,b))/np.sqrt(iv); lw=np.log(np.maximum(.05,v/(iv+b*b*mv[:,None])))
        c=c+np.where(st,.45,0)[:,None]*0; a=1-2**(-1/L); m=c[0].copy(); dev=np.zeros_like(c)
        off=np.where(st,1,0); jump=np.median(np.diff(c,axis=0),1); 
        adj=c.copy(); 
        if st.any() and (~st).any(): adj[st]+= (np.median(c[~st],0)-np.median(c[st],0))
        for t in range(len(c)): dev[t]=adj[t]-m; m=m+a*(adj[t]-m)
        ok=~st; ok[:24]=False; ok[-1]=False; idx=np.where(ok)[0]; idx=idx[idx+1<len(c)]
        own=dev[idx]-dev[idx].mean(1,keepdims=True); lwn=lw[idx+1]-lw[idx+1].mean(0); X.append((own-own.mean(0)).ravel()); Y.append(lwn.ravel()); XM.append(dev[idx].mean(1)-dev[idx].mean()); YM.append(lwn.mean(1))
        past=np.vstack([np.zeros(8),np.cumsum(np.clip(e,-4,4),0)]); sg=np.sign(past[idx+1]-past[np.maximum(0,idx-167)]); DS.append((sg*(own-own.mean(0))).ravel()); DY.append(np.clip(e[idx+1],-4,4).ravel())
    print(f'memory {L}h: own depth -> next hour log bar width %+.3f±%.3f | all depths -> all widths %+.3f±%.3f | trend x depth -> next return %+.3f±%.3f'%(*slope(X,Y),*slope(XM,YM),*slope(DS,DY)))
