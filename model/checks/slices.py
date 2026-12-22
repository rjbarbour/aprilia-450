import sys, numpy as np
body=sys.argv[1]; tag=sys.argv[2]; step=2.5
d=np.load('/home/claude/gen/q/thick_%s_%s.txt.npy'%(body,tag))
xs=np.arange(step/2,96,step); ys=np.arange(-152+step/2,230,step); zs=np.arange(-102+step/2,188,step)
for xv in [float(a) for a in sys.argv[3:]]:
    i=int(np.argmin(abs(xs-xv))); sl=-d[i]; n=3
    print('slice at |x| = %.1f: depth below surface in mm (blank = no metal); y from -150 left, z from 185 top; 7.5 mm cells'%xs[i])
    print('     '+''.join('%3d'%ys[j] if (j//n)%4==0 else '   ' for j in range(0,len(ys)-n+1,n))[:150])
    for k in range(len(zs)-n,-1,-n):
        row=''
        for j in range(0,len(ys)-n+1,n):
            v=sl[j:j+n,k:k+n].max(); row+='  ' if v<=0 else '%2d'%min(99,round(v))
        if row.strip(): print('%4d '%zs[k]+row)
