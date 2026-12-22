import sys, re, numpy as np
def pdata(path):
    P=[]
    for line in open(path, errors='ignore'):
        if len(line)>72 and line[72]=='P':
            P.append((line[:64], int(line[64:72])))
    # group by DE pointer
    ents={}
    order=[]
    for txt,de in P:
        if de not in ents: ents[de]=''; order.append(de)
        ents[de]+=txt.strip()
    return [(de,ents[de]) for de in order]
def names(path):
    D=[l for l in open(path,errors='ignore') if len(l)>72 and l[72]=='D']
    n={}
    for i in range(0,len(D),2):
        n[i+1]=D[i+1][56:64].strip()
    return n
if __name__=='__main__':
    p2=sys.argv[1]
    nm=names(p2)
    ents=pdata(p2)
    mats={}
    out=[]
    for de,txt in ents:
        v=[float(x) for x in txt.rstrip(';').split(',')[:13] if x.strip()!='']
        t=int(v[0])
        if t==124:
            R=np.array([[v[1],v[2],v[3]],[v[5],v[6],v[7]],[v[9],v[10],v[11]]]); T=np.array([v[4],v[8],v[12]])
            mats[de]=(R,T)
        elif t==100:
            zt,x1,y1,x2,y2=v[1:6]
            r=np.hypot(x2-x1,y2-y1)
            out.append((de,nm.get(de,''),zt,x1,y1,r))
    # match each circle to preceding matrix
    mk=sorted(mats)
    for de,n,zt,x1,y1,r in out:
        m=max(k for k in mk if k<de)
        R,T=mats[m]
        c=R@np.array([x1,y1,zt])+T
        nrm=R@np.array([0,0,1])
        print(f"{n:6s} c=({c[0]:8.2f},{c[1]:8.2f},{c[2]:8.2f}) r={r:6.2f} d={2*r:6.2f} n=({nrm[0]:+.3f},{nrm[1]:+.3f},{nrm[2]:+.3f})")
