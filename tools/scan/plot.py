import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, subprocess, re, sys
from paths import HERE, OUT, out

if not (OUT/'cloud.npy').is_file() and not (OUT/'frame.npy').is_file():
    raise SystemExit('nothing to plot: run cloud.py first')

if (OUT/'cloud.npy').is_file():
    Q=np.load(OUT/'cloud.npy')
    lab={'CIR1':'IN front','CIR2':'IN rear','CIR3':'A d17','CIR5':'B d10.6','CIR7':'C d10.6','CIR10':'EX front','CIR11':'d10 (out?)','CIR12':'EX rear','CIR13':'D d10.6','CIR15':'d12.5 (shift?)'}
    analysed=subprocess.run([sys.executable,str(HERE/'an.py')],capture_output=True,text=True,check=True).stdout
    pts={}
    for l in analysed.splitlines():
        m=re.match(r"(CIR\d+)\s+lat=\s*([-\d.]+) fore=\s*([-\d.]+) up=\s*([-\d.]+)",l)
        if m: pts[m.group(1)]=[float(m.group(i)) for i in (2,3,4)]
    fig,ax=plt.subplots(1,2,figsize=(18,9))
    for a,(i,j,sel,t) in zip(ax,[(1,2,Q[:,0]>0,'left half (lat>0) side view'),(1,2,Q[:,0]<0,'right half (lat<0) side view')]):
        a.scatter(Q[sel,i],Q[sel,j],s=0.3,c=np.abs(Q[sel,0]),cmap='viridis')
        for k,(x,y,z) in pts.items():
            if k in lab:
                a.plot(y,z,'r+',ms=14,mew=2); a.annotate(lab[k],(y,z),color='red',fontsize=10,xytext=(5,5),textcoords='offset points')
        a.set_aspect('equal'); a.set_title(t); a.grid(True)
    plt.tight_layout(); plt.savefig(out('engine_side.png'),dpi=70)

if (OUT/'frame.npy').is_file():
    F=np.load(OUT/'frame.npy').mean(1)
    fig,ax=plt.subplots(1,3,figsize=(21,8))
    for a,(i,j) in zip(ax,[(1,2),(0,2),(0,1)]):
        a.scatter(F[::3,i],F[::3,j],s=0.2,c=F[::3,3-i-j],cmap='viridis'); a.set_aspect('equal'); a.grid(True); a.set_xlabel('xyz'[i]); a.set_ylabel('xyz'[j])
    plt.tight_layout(); plt.savefig(out('frame_views.png'),dpi=60)
