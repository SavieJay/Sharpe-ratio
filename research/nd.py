import re,sys,numpy as np
for f in sys.argv[1:]:
    R={l.split()[0]:float(re.search(r'SR\s+(-?[\d.]+)',l)[1]) for l in open(f) if ' SR ' in l};k=sorted(x[3:] for x in R if x.startswith('nh_'));h=np.array([R['nh_'+i] for i in k]);c=np.array([R['nc_'+i] for i in k]);d=c-h
    print(f'{f:12} published head {R["head"]:.2f}, nudged heads mean {h.mean():.2f} sd {h.std():.2f} (published beats {np.mean(h<R["head"]):.0%}) | candidate published {R["fin"]:.2f}, nudged mean {c.mean():.2f} | candidate - head: published {R["fin"]-R["head"]:+.2f}, nudged {d.mean():+.2f} (from {d.min():+.2f} to {d.max():+.2f})')
