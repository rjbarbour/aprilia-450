import numpy as np, re
pts=[]
with open('/home/claude/in/engine/Engine.igs',errors='ignore') as f:
    for line in f:
        if len(line)>72 and line[72]=='P' and line.startswith('116'):
            a=line[:64].split(',')
            pts.append((float(a[1]),float(a[2]),float(a[3].rstrip('; '))))
P=np.array(pts); print(P.shape, P.min(0), P.max(0))
u,v,w,o=np.load('basis.npy')
Q=np.c_[(P-o)@u,(P-o)@v,(P-o)@w]
np.save('cloud.npy',Q); print(Q.min(0),Q.max(0))
# frame stl
import struct
d=open('/home/claude/in/frame/SXV Frame.stl','rb').read()
n=struct.unpack('<I',d[80:84])[0]; print('tris',n, len(d), 84+50*n)
a=np.frombuffer(d,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n,offset=84)
V=a['v'].reshape(-1,3); print(V.min(0),V.max(0))
np.save('frame.npy',a['v'])
