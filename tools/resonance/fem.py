"""Ten-node tetrahedra: stiffness, mass, ties between parts, and a check on a bar with known frequencies."""
import hashlib, json, pathlib
import numpy as np, scipy.sparse as sp, meshio
HERE=pathlib.Path(__file__).resolve().parent
def inputs_mark():
    """A fingerprint of everything the geometry, meshes and shapes depend on: the model, its shared sizes and inputs.json, less what only report.py uses."""
    model=HERE.parents[1]/'model'; h=hashlib.sha256()
    for f in sorted((model/'source').rglob('*.txt'))+[model/'shared.json']:
        if not f.name.endswith(('.mesh.txt','.stress.txt')): h.update(str(f.relative_to(model)).encode()+f.read_bytes())
    own={k:v for k,v in json.loads((HERE/'inputs.json').read_text()).items() if k not in('_note','lug_stiffness','damping','speeds','thrust_height')}
    h.update(json.dumps(own,sort_keys=True).encode()); return h.hexdigest()
def same_inputs(work):
    """Stop if the files in the work folder were made from another model or other inputs."""
    f=pathlib.Path(work)/'inputs.sha256'
    if not f.exists() or f.read_text().strip()!=inputs_mark(): raise SystemExit(f'{work} was filled from a different model or inputs. Give engine.py a new, empty folder.')
EDG=[(0,1),(1,2),(2,0),(0,3),(2,3),(1,3)]
a_,b_=.5854101966249685,.1381966011250105
GP=[(b_,b_,b_),(a_,b_,b_),(b_,a_,b_),(b_,b_,a_)]
def shp(r,s,t):
    l=1-r-s-t
    return np.array([[-(4*l-1)]*3,[4*r-1,0,0],[0,4*s-1,0],[0,0,4*t-1],[4*(l-r),-4*r,-4*r],[4*s,4*r,0],[-4*s,4*(l-s),-4*s],[-4*t,-4*t,4*(l-t)],[0,4*t,4*s],[4*t,0,4*r]])
def read(f):
    m=meshio.read(f); X=m.points.astype(float); T=np.vstack([c.data for c in m.cells if c.type=='tetra10']).astype(np.int64)
    T=T[:,[0,1,2,3,4,5,6,7,9,8]]; mid=(X[T[:,[i for i,_ in EDG]]]+X[T[:,[j for _,j in EDG]]])/2
    if np.abs(X[T[:,4:]]-mid).mean()>np.abs(X[T[:,[4,5,6,7,9,8]]]-mid).mean(): T=T[:,[0,1,2,3,4,5,6,7,9,8]]
    u=np.unique(T); mp=-np.ones(len(X),int); mp[u]=np.arange(len(u)); return X[u],mp[T]
def grads(X,T):
    for k in range(20):
        XT=X[T]; B=np.empty((len(T),4,10,3)); W=np.empty((len(T),4))
        for q,g in enumerate(GP):
            dN=shp(*g); J=np.einsum('eia,ib->eab',XT,dN); W[:,q]=np.linalg.det(J)/24; 
            ok=np.abs(W[:,q])>1e-9; Ji=np.zeros_like(J); Ji[ok]=np.linalg.inv(J[ok]); B[:,q]=np.einsum('ib,ebc->eic',dN,Ji)
        bad=W.min(1)<=.15*W.max(1)
        if not bad.any(): return B,W
        for a,(i,j) in enumerate(EDG): X[T[bad][:,4+a]]=(X[T[bad][:,i]]+X[T[bad][:,j]])/2
    raise SystemExit('bad elements left')
MM=np.zeros((10,10))
from math import factorial as F
def _m():   # consistent mass of a straight ten-node tetrahedron, per unit mass, from exact polynomial integrals
    import itertools
    def poly(i):
        if i<4: e=[0]*4; e[i]=2; f=[0]*4; f[i]=1; return [(2.,e),(-1.,f)]
        p,q=EDG[i-4]; e=[0]*4; e[p]=1; e[q]=1; return [(4.,e)]
    for i in range(10):
        for j in range(10):
            s=0
            for (c,e),(d,f) in itertools.product(poly(i),poly(j)):
                g=[x+y for x,y in zip(e,f)]; s+=c*d*6*np.prod([F(x) for x in g])/F(sum(g)+3)
            MM[i,j]=s
_m()
def matrices(X,T,E,nu,rho):
    """E in MPa, rho in t/mm3: forces in N, frequencies in rad/s."""
    B,W=grads(X,T); N=len(X); lam=E*nu/((1+nu)*(1-2*nu)); mu=E/(2*(1+nu)); I=np.repeat(T,10,1).ravel(); Jn=np.tile(T,(1,10)).ravel()
    G=np.einsum('eq,eqia,eqjb->eijab',W,B,B,optimize=True); tr=np.trace(G,axis1=3,axis2=4)
    K=lam*G+mu*G.swapaxes(3,4)
    for c in range(3): K[...,c,c]+=mu*tr
    r=[];c=[];v=[]
    for a in range(3):
        for b in range(3): r.append(3*I+a); c.append(3*Jn+b); v.append(K[...,a,b].ravel())
    Kg=sp.coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(3*N,3*N)).tocsr()
    V=W.sum(1); m=sp.coo_matrix(((rho*V[:,None,None]*MM).ravel(),(I,Jn)),shape=(N,N)).tocsr()
    return Kg,sp.kron(m,sp.eye(3),format='csr'),V
def surface(T):
    f=T[:,np.array([[0,2,1,6,5,4],[0,1,3,4,9,7],[0,3,2,7,8,6],[1,2,3,5,8,9]])].reshape(-1,6)
    _,ix,ct=np.unique(np.sort(f[:,:3],1),axis=0,return_index=True,return_counts=True); return f[ix[ct==1]]
def tri6(L):
    a,b,c=L.T; return np.stack([a*(2*a-1),b*(2*b-1),c*(2*c-1),4*a*b,4*b*c,4*c*a],1)
def tie(Xs,nodes,Xm,faces,tol,normal=None):
    """For each slave node, the master face it sits on and the shape values there. Nodes further than tol from every face, or beside it, are left free."""
    from scipy.spatial import cKDTree
    P=Xm[faces[:,:3]]; e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; n=np.cross(e1,e2); n/=np.linalg.norm(n,axis=1)[:,None]
    if normal is not None: k=np.abs(n@normal)>.98; faces,P,e1,e2,n=faces[k],P[k],e1[k],e2[k],n[k]
    t=cKDTree(P.mean(1)); _,near=t.query(Xs[nodes],k=min(24,len(P))); near=near.reshape(len(nodes),-1)
    d=Xs[nodes][:,None]-P[near,0]; h=np.einsum('ijk,ijk->ij',d,n[near]); a=e1[near]; b=e2[near]
    aa,bb,ab=[np.einsum('ijk,ijk->ij',x,y) for x,y in ((a,a),(b,b),(a,b))]; da,db=[np.einsum('ijk,ijk->ij',d,x) for x in (a,b)]
    D=aa*bb-ab**2; u=(bb*da-ab*db)/D; v=(aa*db-ab*da)/D; L=np.stack([1-u-v,u,v],2); out=np.maximum(-L.min(2),0)+1e3*(np.abs(h)>tol)
    j=out.argmin(1); i=np.arange(len(nodes)); ok=out[i,j]<.08
    L=np.clip(L[i,j],0,None); L/=L.sum(1)[:,None]
    return nodes[ok],faces[near[i,j]][ok],tri6(L[ok])
def spread(X,nodes,p,w=None):
    """3 (or 6) x 3n matrix: average movement and turn of the nodes, taken to point p."""
    n=len(nodes); A=np.zeros((3*n,6)); r=X[nodes]-p
    for c in range(3): A[c::3,c]=1
    A[1::3,3]=-r[:,2];A[2::3,3]=r[:,1];A[0::3,4]=r[:,2];A[2::3,4]=-r[:,0];A[0::3,5]=-r[:,1];A[1::3,5]=r[:,0]
    S=np.diag([1,1,1]+[1/20.]*3); return S@np.linalg.pinv(A@S,rcond=1e-6)   # 20 mm scales the turns; a set with no width gets none
