import struct
import numpy as np
from paths import CLOUD, FRAME, OUT, out

if not CLOUD.is_file() and not FRAME.is_file():
    raise SystemExit(f'missing {CLOUD}\nand {FRAME}\nSee tools/scan/README.md.')

# engine point cloud, turned into the frame of reference that an.py defines
if CLOUD.is_file():
    if not (OUT/'basis.npy').is_file():
        raise SystemExit('run an.py first: it writes basis.npy')
    pts=[]
    with open(CLOUD,errors='ignore') as f:
        for line in f:
            if len(line)>72 and line[72]=='P' and line.startswith('116'):
                a=line[:64].split(',')
                pts.append((float(a[1]),float(a[2]),float(a[3].rstrip('; '))))
    P=np.array(pts); print(P.shape, P.min(0), P.max(0))
    u,v,w,o=np.load(OUT/'basis.npy')
    Q=np.c_[(P-o)@u,(P-o)@v,(P-o)@w]
    np.save(out('cloud.npy'),Q); print(Q.min(0),Q.max(0))
else:
    print(f'no {CLOUD.name}: engine cloud skipped')

# frame stl
if FRAME.is_file():
    d=FRAME.read_bytes()
    n=struct.unpack('<I',d[80:84])[0]; print('tris',n, len(d), 84+50*n)
    a=np.frombuffer(d,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n,offset=84)
    V=a['v'].reshape(-1,3); print(V.min(0),V.max(0))
    np.save(out('frame.npy'),a['v'])
else:
    print(f'no {FRAME.name}: frame skipped')
