import json,glob,numpy as np
D='./campaign/data/samples/'
def load():
    out=[]
    for f in sorted(glob.glob(D+'*.json')):
        s=json.load(open(f)); S=[x['symbol'] for x in s['symbols']]
        P={k:np.array([s['bars'][x['symbol']][k] for x in s['symbols']],float)/np.array([10.0**x['price_scale'] for x in s['symbols']])[:,None] for k in 'ohlc'}
        n=P['c'].shape[1]; fil=np.zeros((8,n),bool)
        for i,x in enumerate(S): fil[i,s['bars'][x]['filled']]=True
        dep=np.array([s['pools'][x]['c'] for x in S],float)
        dop=np.array([s['pools'][x]['o'] for x in S],float)
        out.append(dict(S=S,P=P,fil=fil,dep=dep,dop=dop,n=n))
    return out
