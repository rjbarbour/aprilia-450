import numpy as np
def lift_fn(L,beta,a,b):
    # nose decel a, flank accel b, const velocity v between; solve v for L
    lo,hi=1.0,40.0
    for _ in range(80):
        v=(lo+hi)/2; d3=v/a; d1=v/b; d2=beta-d1-d3
        Lc=a*d3*d3/2+v*d2+b*d1*d1/2
        if d2<0 or Lc>L: hi=v
        else: lo=v
    v=(lo+hi)/2; d3=v/a; d1=v/b; d2=beta-d1-d3
    def s(p):
        p=abs(p)
        if p<=d3: return L-a*p*p/2, -a*p
        if p<=d3+d2: return L-a*d3*d3/2-v*(p-d3), -v
        if p<=beta: return b*(beta-p)**2/2, -b*(beta-p)
        return 0.0,0.0
    return s,v,(d1,d2,d3)
def contour(rb,L,beta_deg,rho_nose=2.5,b=128.0,n_lobe=41,n_base=17):
    beta=np.radians(beta_deg); a=rb+L-rho_nose
    s,v,d=lift_fn(L,beta,a,b)
    pts=[]
    th=np.linspace(-beta,beta,n_lobe)
    for t in th:
        sv,sp=s(t); sp=sp*np.sign(t) if t!=0 else 0.0
        n=np.array([np.cos(t),np.sin(t)]); tt=np.array([-np.sin(t),np.cos(t)])
        p=(rb+sv)*n+sp*tt
        pts.append(p)
    for t in np.linspace(beta,2*np.pi-beta,n_base+2)[1:-1]:
        pts.append(rb*np.array([np.cos(t),np.sin(t)]))
    return np.array(pts),v,d,a
for name,L,beta in (('inlet',7.8,57.0),('exhaust',7.2,57.5)):
    P,v,d,a=contour(14.0,L,beta)
    print(name,'v max mm/rad',round(v,2),'phases deg',[round(np.degrees(x),1) for x in d],'nose decel',a,'max r',np.hypot(P[:,0],P[:,1]).max().round(3))
    print('let %s_lobe = [%s]'%(name,', '.join('[%.3f, %.3f]'%(x,y) for x,y in P)))
