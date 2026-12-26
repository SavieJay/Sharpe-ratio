# Prequential: does the pull's evidence come from the hours that are scored? Per path and by window, at the best form.
import numpy as np
from concurrent.futures import ProcessPoolExecutor
exec(open('rv3.py').read().split("P=(.1,.2")[0])
def cut(d,T): n,e,iv,ok,st,w2,own,up=d;return T,e[:T],iv[:T],ok[:T],st[:T],w2[:T],own,up[:T]
G=[(400,.0045,.06),(400,.0065,.1),(400,.009,.06),(60,.0065,.05),(1e9,.004,.03)]
def job(d):
    o=[]
    for T in (84,168,252,336,420,503): c=cut(d,T);b=one(c,1e9,0,{});v=[one(c,H,k,dict(lim=5))-b for H,k,_ in G];o.append(v)
    return o
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: A=np.array(list(ex.map(job,D)))
    w=np.array([g[2] for g in G]);L=np.log(1-w.sum()+(np.exp(A)*w).sum(2));print('log likelihood gain of the reader\'s own prior through hour 84,168,252,336,420,503:',np.round(L.sum(0),2))
    post=1-(1-w.sum())/np.exp(L);print('paths with posterior > 0.5 at each time',(post>.5).sum(0));o=np.argsort(-post[:,-1])
    for p in o[:12]: print(p,'posterior',np.round(post[p],2),'gain',np.round(L[p],1))
