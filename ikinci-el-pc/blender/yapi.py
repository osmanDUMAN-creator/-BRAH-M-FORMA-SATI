# Geometri kurucu: dortgen, kutu, boru, torna, cokgen. +y yukari, on yuz +z. UV'ler metre cinsindendir (yuzeyin tekrar boyu malzemede).
import numpy as np,math,json,os
A=np.asarray
def yaw(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
class Yapi:
    def __init__(s): s.v={}; s.R=np.eye(3); s.T=np.zeros(3); s.par='0'
    def yer(s,x=0,y=0,z=0,a=0,R=None): s.R=yaw(a) if R is None else R; s.T=np.array([x,y,z],float); return s
    def cephe(s,p0,p1,y=0):   # p0->p1: disaridan bakinca soldan saga; yerel x duvar boyunca, z disari
        t=np.array([p1[0]-p0[0],0,p1[1]-p0[1]],float); L=np.linalg.norm(t); t/=L; n=np.cross(t,[0,1,0]); s.R=np.stack([t,[0,1,0],n],1); s.T=np.array([p0[0],y,p0[1]],float); return L
    def dun(s,p): return A(p,float)@s.R.T+s.T
    def aci(s): return math.atan2(s.R[0,2],s.R[2,2])
    def ham(s,mat,p,n,u,i,c=(1,1,1)):   # yerel noktalar
        p=A(p,float); n=A(n,float); c=A(c,float); c=np.broadcast_to(np.atleast_2d(c),(len(p),c.shape[-1])); 
        if c.shape[1]==3: c=np.hstack([c,np.ones((len(p),1))])
        s.v.setdefault((s.par,mat),[]).append((s.dun(p),n@s.R.T,A(u,float),c,A(i,int).reshape(-1,3)))
    def dort(s,mat,a,b,c,d,uv=None,renk=(1,1,1),n=None):   # onden bakinca saatin tersi
        P=A([a,b,c,d],float); m=np.cross(P[1]-P[0],P[3]-P[0]); 
        if np.linalg.norm(m)<1e-9: m=np.cross(P[2]-P[1],P[3]-P[1])
        m=m/(np.linalg.norm(m) or 1)
        if uv is None: uv=s.oto(P,m)
        elif len(uv)==4 and np.ndim(uv)==1: u0,v0,u1,v1=uv; uv=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]]   # atlas: a sol alt, c sag ust
        s.ham(mat,P,np.repeat([m if n is None else n],4,0),uv,[0,1,2,0,2,3],renk)
    def oto(s,P,m):
        w=s.dun(P); k=m@s.R.T
        if abs(k[1])>.75: return np.stack([w[:,0],w[:,2]],1)
        t=np.array([k[2],0,-k[0]]); t/=np.linalg.norm(t); return np.stack([w@t,-w[:,1]],1)
    def kutu(s,mat,cx,cy,cz,sx,sy,sz,renk=(1,1,1),pah=0,a=0,yuz='sagon arka sol ust alt',uv=None):
        x,y,z=sx/2,sy/2,sz/2; c,q=math.cos(a),math.sin(a); f=lambda p:[cx+p[0]*c+p[2]*q,cy+p[1],cz-p[0]*q+p[2]*c]; b=min(pah,x*.9,y*.9,z*.9)
        Y={'on':([-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z],(0,0,1)),'arka':([x,-y,-z],[-x,-y,-z],[-x,y,-z],[x,y,-z],(0,0,-1)),'sag':([x,-y,z],[x,-y,-z],[x,y,-z],[x,y,z],(1,0,0)),'sol':([-x,-y,-z],[-x,-y,z],[-x,y,z],[-x,y,-z],(-1,0,0)),'ust':([-x,y,z],[x,y,z],[x,y,-z],[-x,y,-z],(0,1,0)),'alt':([-x,-y,-z],[x,-y,-z],[x,-y,z],[-x,-y,z],(0,-1,0))}
        for k,(p0,p1,p2,p3,n) in Y.items():
            if k not in yuz: continue
            n=A(n,float); P=[A(p,float) for p in(p0,p1,p2,p3)]
            if b: P=[p-(1-abs(n))*np.sign(p)*b for p in P]
            s.dort(mat,*[f(p) for p in P],renk=renk,uv=uv)
        if b:   # pah: kenar seritleri + kose ucgenleri
            nr=lambda v:[v[0]*c+v[2]*q,v[1],-v[0]*q+v[2]*c]
            for ax in range(3):
                o1,o2=[(1,2),(2,0),(0,1)][ax]; h=[x,y,z]
                for s1 in(-1,1):
                    for s2 in(-1,1):
                        def pt(e,w): p=[0,0,0]; p[ax]=e*(h[ax]-b); p[o1]=s1*(h[o1]-(0 if w==0 else b)); p[o2]=s2*(h[o2]-(b if w==0 else 0)); return p
                        n0=[0,0,0]; n1=[0,0,0]; n0[o1]=s1; n1[o2]=s2; P=[pt(-1,0),pt(1,0),pt(1,1),pt(-1,1)]; N=[n0,n0,n1,n1]; m=np.cross(A(P[1])-A(P[0]),A(P[3])-A(P[0]))
                        if m@(A(n0)+A(n1))<0: P=P[::-1]; N=N[::-1]
                        W=[f(p) for p in P]; k=A(nr(A(n0,float)+A(n1)))/1.4142; s.ham(mat,W,[nr(v) for v in N],s.oto(A(W),k),[0,1,2,0,2,3],renk)
            for s1 in(-1,1):
                for s2 in(-1,1):
                    for s3 in(-1,1):
                        P=[[s1*x,s2*(y-b),s3*(z-b)],[s1*(x-b),s2*y,s3*(z-b)],[s1*(x-b),s2*(y-b),s3*z]]; N=[[s1,0,0],[0,s2,0],[0,0,s3]]
                        if np.cross(A(P[1])-A(P[0]),A(P[2])-A(P[0]))@A([s1,s2,s3])<0: P=P[::-1]; N=N[::-1]
                        W=[f(p) for p in P]; s.ham(mat,W,[nr(v) for v in N],s.oto(A(W),A(nr([s1,s2,s3]))/1.732),[0,1,2],renk)
    def boru(s,mat,pts,r,n=8,renk=(1,1,1),kapak=True):
        P=[A(p,float) for p in pts]; r=[r]*len(P) if np.isscalar(r) else r; p=[];N=[];U=[];I=[]; L=0; t0=None; e=None
        for i,q in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t) or 1
            if e is None: e=np.cross(t,[0,0,1] if abs(t[2])<.9 else [1,0,0])
            else: e=e-t*(e@t)
            e/=np.linalg.norm(e) or 1; g=np.cross(t,e)
            if i: L+=np.linalg.norm(q-P[i-1])
            for k in range(n+1): a=2*math.pi*k/n; d=e*math.cos(a)+g*math.sin(a); p.append(q+d*r[i]); N.append(d); U.append([k/n*2*math.pi*max(r[0],.02),-L])
        for i in range(len(P)-1):
            for k in range(n): a=i*(n+1)+k; b=a+n+1; I+=[a,a+1,b,a+1,b+1,b]
        s.ham(mat,p,N,U,I,renk)
        if kapak:
            for i,sg in((0,-1),(len(P)-1,1)):
                if r[i]<.004: continue
                q=p[i*(n+1):i*(n+1)+n]; t=np.cross(A(q[1])-A(q[0]),A(q[2])-A(q[0])); t/=np.linalg.norm(t) or 1; I=[x for k in range(1,n-1) for x in((0,k,k+1) if sg>0 else (0,k+1,k))]; s.ham(mat,q,[t*sg]*n,[[v[0],v[2]] for v in q],I,renk)
    def torna(s,mat,prof,n=24,cx=0,cy=0,cz=0,renk=(1,1,1),a0=0,a1=2*math.pi,uvk=None):   # prof: [(r,y)] asagidan yukari
        pr=A(prof,float); m=len(pr); d=np.gradient(pr,axis=0) if m>2 else np.repeat([pr[1]-pr[0]],2,0); no=np.stack([d[:,1],-d[:,0]],1); no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-9; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; p=[];N=[];U=[];I=[]; R=max(pr[:,0])
        for k in range(n+1):
            a=a0+(a1-a0)*k/n; c,q=math.cos(a),math.sin(a)
            for i in range(m): p.append([cx+pr[i,0]*q,cy+pr[i,1],cz+pr[i,0]*c]); N.append([no[i,0]*q,no[i,1],no[i,0]*c]); U.append([(a-a0)*R,-L[i]] if uvk is None else [(k/n)*uvk[0],-L[i]/L[-1]*uvk[1]])
        for k in range(n):
            for i in range(m-1): a=k*m+i; b=a+m; I+=[a,b,b+1,a,b+1,a+1]
        s.ham(mat,p,N,U,I,renk)
    def cokgen(s,mat,pts,y,renk=(1,1,1),alt=False):   # dis bukey, xz duzlemi; ustten saat yonunun tersi
        P=A([[x,y,z] for x,z in pts],float); m=np.cross(P[1]-P[0],P[2]-P[0]); n=len(P); up=1 if not alt else -1; I=[x for k in range(1,n-1) for x in((0,k,k+1) if m[1]*up>0 else (0,k+1,k))]; w=s.dun(P); s.ham(mat,P,[[0,up,0]]*n,np.stack([w[:,0],w[:,2]],1),I,renk)
    def topla(s,par):
        o=[]
        for (p,m),l in s.v.items():
            if p!=par: continue
            k=0; I=[]
            for q in l: I.append(q[4]+k); k+=len(q[0])
            o.append((m,dict(p=np.vstack([q[0] for q in l]),n=np.vstack([q[1] for q in l]),u=np.vstack([q[2] for q in l]),c=np.vstack([q[3] for q in l]),i=np.vstack(I))))
        return o
    def parcalar(s): return sorted({k[0] for k in s.v})
