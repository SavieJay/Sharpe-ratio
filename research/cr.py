import json,numpy as np
S=['CBBTC','FART','JITO','POPC','RAY','SOL','WETH','WIF']; np.set_printoptions(precision=2,suppress=True,linewidth=150)
def cc(fn,lag=0,agg=1):
    A=[]
    for p in json.load(open(fn)):
        r=np.diff(np.array(p['c']),axis=0); L=p['log'][-1]; b=np.array(L['b']); v=np.array(L['v']); m=L['m']; E=np.zeros_like(r)
        for i in range(8):
            o=[j for j in range(8) if j!=i]; w=b[o]/v[o]; E[:,i]=r[:,i]-b[i]*(r[:,o]@w)/(w@b[o]+1/m)
        w=b/v; f=(r@w)/(w@b+1/m); e=np.clip((r-np.outer(f,b))/np.sqrt(v),-3,3); n=len(e)//agg*agg; e=e[:n].reshape(-1,agg,8).sum(1); A.append(np.corrcoef(e.T))
    A=np.array(A); return A.mean(0),A.std(0)/np.sqrt(len(A)),A
for agg in (1,24):
    a,ea,_=cc('ft_smp.json',agg=agg); s,es,_=cc('ft_sim.json',agg=agg); z=(a-s)/np.hypot(ea,es); i=np.triu_indices(8,1); print('own-shock correlations at',agg,'h: samples minus simulator, largest gaps:',[(S[i[0][k]]+'-'+S[i[1][k]],round(float((a-s)[i][k]),3),round(float(z[i][k]),1)) for k in np.argsort(-np.abs(z[i]))[:6]],'rms z %.2f'%np.sqrt((z[i]**2).mean()))
