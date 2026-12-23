import numpy as np, re, sys
from paths import HERE, POINTS, need, out
# circles
C={}
import subprocess
parsed=subprocess.run([sys.executable,str(HERE/'parse.py'),str(need(POINTS))],capture_output=True,text=True,check=True).stdout
for l in parsed.splitlines():
    m=re.match(r"(CIR\d+)\s+c=\(\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+)\) r=\s*([\d.]+) d=\s*([\d.]+) n=\(([-+\d.]+),([-+\d.]+),([-+\d.]+)\)",l)
    C[m.group(1)]=(np.array([float(m.group(i)) for i in (2,3,4)]),float(m.group(6)),np.array([float(m.group(i)) for i in (7,8,9)]))
lat=[k for k in C if abs(abs(C[k][2][0])-0.983)<0.01]
u=np.mean([C[k][2]*np.sign(C[k][2][0]) for k in lat],axis=0); u/=np.linalg.norm(u)
zs=np.array([0,0,1.0]); w=zs-u*(zs@u); w/=np.linalg.norm(w)   # up-ish
v=np.cross(w,u)  # fore-aft-ish
print('u',u,'v',v,'w',w)
# origin: midpoint of pivot pair CIR3/4
o=(C['CIR3'][0]+C['CIR4'][0])/2
np.save(out('basis.npy'),np.array([u,v,w,o]))
for k in sorted(C,key=lambda s:int(s[3:])):
    c,d,n=C[k]; p=c-o
    print(f"{k:6s} lat={p@u:8.2f} fore={p@v:8.2f} up={p@w:8.2f}  d={d:6.2f}  n(lat,fore,up)=({n@u:+.3f},{n@v:+.3f},{n@w:+.3f})")
