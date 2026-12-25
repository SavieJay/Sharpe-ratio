import re,os,shutil,random,sys
random.seed(11); src='hist/h4'
# constants of the sleeve: file, pattern, how to nudge (log-scale factor)
C=[('drift.js',r'(DRIFT_DECAY = Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(ALPHA_COV = 1 - Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(ALPHA_VS = 1 - Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(ALPHA_VF_UP = 1 - Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(ALPHA_VF_DN = 1 - Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(ALPHA_DEP = 1 - Math.exp\(-Math.LN2 / )([\d.]+)',.5),('drift.js',r'(STUDENT_NU = )([\d.]+)',.5),('drift.js',r'(DRIFT_DEPTH_BETA = )([\d.]+)',.5),('drift.js',r'(COV_SHRINK = )([\d.]+)',.5),('drift.js',r'(COV_CLIP = )([\d.]+)',.3),('drift.js',r'(SYM_DEPTH_BETA = )([\d.]+)',.5),('drift.js',r'(MKT_DEPTH_BETA = )([\d.]+)',.5),('drift.js',r'(SHADOW_CLIP = )([\d.]+)',.3),('drift.js',r'(0\.72 \+ )(0\.4)',.4),('index.js',r'(const GAMMA = )([\d.]+)',.3),('index.js',r'(const COST_MULT = )([\d.]+)',.5),('index.js',r'(INIT_COST_MULT = )([\d.]+)',.5)]
N=int(sys.argv[1]); os.system('rm -rf v/n4 v/n4_*')
def build(name,f):
    d='v/'+name; shutil.copytree(src,d); T={}
    for x in ('drift.js','index.js'): T[x]=open(f'{d}/{x}').read()
    T['index.js']=T['index.js'].replace('const HEAD_SHARE = 0.2;','const HEAD_SHARE = 0;')
    for k,(x,p,s) in enumerate(C):
        assert len(re.findall(p,T[x]))==1,(p,len(re.findall(p,T[x]))); T[x]=re.sub(p,lambda m:m[1]+repr(round(float(m[2])*f(k,s),5)),T[x])
    for x in T: open(f'{d}/{x}','w').write(T[x])
build('n4',lambda k,s:1)
for i in range(N): z=[random.gauss(0,1) for _ in C]; build(f'n4_{i:02d}',lambda k,s:2.718281828**(s*z[k]))
