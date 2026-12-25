import re,sys,numpy as np
R=[]
for f in sys.argv[1:3]: R.append({l.split()[0]:float(re.search(r'SR\s+(-?[\d.]+)',l)[1]) for l in open(f)})
base=sys.argv[3]; ks=[k for k in R[0] if k.startswith(base+'_')]
for n,r in zip(('samples','simulator'),R): a=np.array([r[k] for k in ks]); print(f'{n:10} published {r[base]:.2f} | nudged: mean {a.mean():.2f} sd {a.std():.2f} best {a.max():.2f} | published beats {np.mean(a<r[base]):.0%} of {len(a)}, {(r[base]-a.mean())/a.std():+.1f} sd above their mean')
a,b=[np.array([r[k] for k in ks]) for r in R]; print('correlation of the nudges\' effect, samples vs simulator: %.2f'%np.corrcoef(a,b)[0,1])
