# lead.sh strategies... : gain over the first on the samples against the simulator's, with the gap in standard errors
timeout 50 node run.mjs 32 0 '{"samples":1}' "$@" > lead_a.txt; timeout 65 node run.mjs ${K:-160} ${SEED:-1300000} "${PRIOR:-{\"window\":336\}}" "$@" > lead_b.txt
paste -d'|' lead_a.txt lead_b.txt | python3 -c "
import sys,re
for l in sys.stdin:
    a,b=l.split('| ')[0],l; n=l.split()[0]; sr=re.findall(r'SR\s+(-?[\d.]+)',l); g=re.findall(r'gross ([\d.]+)',l); d=re.findall(r' d (-?[\d.]+) se ([\d.]+)',l)
    if len(d)<2: print(f'{n:12} samples SR {sr[0]}  sim SR {sr[1]}'); continue
    x,ex,y,ey=map(float,(*d[0],*d[1])); print(f'{n:12} samples SR {sr[0]:>5} vs forecast {x:+.2f}±{ex:.2f} | sim SR {sr[1]:>5} vs forecast {y:+.2f}±{ey:.2f} | gap {x-y:+.2f}, z {(x-y)/((ex*ex+ey*ey)**.5 or 1):+.1f} | gross {g[0]}/{g[1]}')"
