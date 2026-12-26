# Same random nudge of every hand-set constant of the older sleeves in the head and in a candidate: python3 nudge2.py N candidate [size]
import re,random,shutil,sys,os,glob
N=int(sys.argv[1]);cand=sys.argv[2];size=float(sys.argv[3]) if len(sys.argv)>3 else .2;random.seed(5)
FILES=['anchor.js','challenger.js','challenger-state.js','drift.js','execution.js','index.js','posterior.js','reversal.js','risk.js']
SKIP=re.compile(r'IDX|GRID|_MS|QP_CAP|MIN_WARMUP|GK_OC|SP_DECAY_X|^M$|HOURS|DAYS|^N$')
one=re.compile(r'^(const ([A-Z_0-9]+) = (?:1 - )?(?:Math\.exp\(-Math\.LN2 / )?)(-?\d+(?:\.\d+)?(?:e-?\d+)?)(\)?;)',re.M)
def move(v,z,half):
    f=2.718281828**(size*z)
    if half: return v*f
    if .9<v<1: return 1-(1-v)*f
    if 0<v<1: q=v/(1-v)*f; return q/(1+q)
    return v*f
names=[(f,m[2]) for f in FILES for m in one.finditer(open('v/head/'+f).read()) if not SKIP.search(m[2]) and not (m[3] in('0','1','8') )]
print(len(names),'constants nudged')
for d in glob.glob('v/nh_*')+glob.glob('v/nc_*'): shutil.rmtree(d)
for i in range(N):
    Z={k:random.gauss(0,1) for k in names}
    for src,pre in (('v/head','nh'),(cand,'nc')):
        d=f'v/{pre}_{i:02d}';shutil.copytree(src,d)
        for f in FILES:
            t=open(f'{d}/{f}').read();t=one.sub(lambda m:m[1]+repr(round(move(float(m[3]),Z[(f,m[2])],'LN2' in m[1]),6))+m[4] if (f,m[2]) in Z else m[0],t);open(f'{d}/{f}','w').write(t)
