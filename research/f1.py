# Structure tests on the public samples: carried hours, inside-bar shape, one-hour lags, calendar, volatility and return.
import numpy as np
from load import load
P=load(); S=P[0]['S']; print(S, 'paths',len(P),'hours',P[0]['n'])
# carried hours
F=np.array([p['fil'] for p in P]); r=F.mean(); a=(F[:,:,:-1]&F[:,:,1:]).sum(); print('carried share %.5f, n %d, by symbol'%(r,F.sum()),F.sum((0,2)),'per path',F.sum((1,2)))
print('carried right after a carried hour',a,'expected if independent %.2f'%(F.sum()*r),'| hours with 2+ symbols carried',(F.sum(1)>=2).sum(),'expected %.1f'%(32*672*28*r*r))
# after a carried hour: next open against last close
L=[{k:np.log(p['P'][k]) for k in 'ohlc'} for p in P]
def sc(p,l):
    # demeaned market return by simple beta-weighting
    c=l['c']; ret=np.diff(c,axis=1,prepend=c[:,:1]); return ret
def test(name,xs,ys):
    # path-clustered slope t on standardised x,y
    b=[];num=[];den=[]
    for x,y in zip(xs,ys):
        x=x.ravel();y=y.ravel();num.append((x*y).sum());den.append((x*x).sum())
    num=np.array(num);den=np.array(den); s=num.sum()/den.sum(); e=np.sqrt(((num-s*den)**2).sum()*32/31)/den.sum(); print(f'{name:46} {s:+.4f} ± {e:.4f}  z {s/e:+.1f}')
def prep(p,l):
    n=p['n']; o,h,lo,c=[l[k] for k in 'ohlc']; ok=~p['fil']; ok2=np.ones_like(ok); ok2[:,1:]=ok[:,1:]&ok[:,:-1]
    oo=o[:,2:]-o[:,1:-1]              # return earned by an answer after hour k: open k+1 to open k+2, k=0..n-3
    good=ok2[:,:-2]&ok2[:,1:-1]&ok2[:,2:]
    cc=c[:,1:]-c[:,:-1]; sd=np.sqrt(np.median(cc**2,1)/.455)[:,None]
    mk=np.median(cc/sd,0); b=np.array([(cc[i]/sd[i]*mk).sum()/(mk*mk).sum() for i in range(8)])[:,None]
    return dict(o=o,h=h,l=lo,c=c,sd=sd,mk=mk,b=b,good=good,oo=np.clip(oo/sd,-5,5))
Q=[prep(p,l) for p,l in zip(P,L)]
def run(name,f,own=True):
    xs=[];ys=[]
    for q in Q:
        x=f(q)[:,:-2]; y=q['oo'].copy()
        if own:
            m=np.median(y,0); y=y-q['b']*m
        g=q['good'][:,1:] if False else q['good']
        x=np.where(g,x,0); y=np.where(g,y,0); x=np.clip(x,-5,5); xs.append(x[:,170:]);ys.append(y[:,170:])
    test(name+(' own' if own else ' raw'),xs,ys)
pad=lambda a:np.pad(a,((0,0),(1,0)))
for own in (True,False):
    run('close within range (c-mid)/sd',lambda q:(q['c']-(q['h']+q['l'])/2)/q['sd'],own)
    run('upper minus lower wick',lambda q:((q['h']-np.maximum(q['o'],q['c']))-(np.minimum(q['o'],q['c'])-q['l']))/q['sd'],own)
    run('first five minutes (o - prev c)',lambda q:pad(q['o'][:,1:]-q['c'][:,:-1])/q['sd'],own)
    run('rest of the hour (c - o)',lambda q:(q['c']-q['o'])/q['sd'],own)
    run('last hour own',lambda q:pad(np.diff(q['c'],axis=1))/q['sd']-q['b']*np.pad(q['mk'],(1,0)),own)
    run('last hour market',lambda q:np.repeat(np.pad(q['mk'],(1,0))[None],8,0),own)
    run('two hours ago own',lambda q:np.pad(np.diff(q['c'],axis=1)/q['sd']-q['b']*q['mk'],((0,0),(2,0)))[:,:-1],own)
