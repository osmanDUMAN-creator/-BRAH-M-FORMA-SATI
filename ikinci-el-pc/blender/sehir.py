# Sehir ureticisi -> sehir.glb (parca parca geometri) + sehir.json (ornekler, carpisma, noktalar) + gorus.bin (ortam golgesi haritasi)
# Duzen: x dogu, y yukari, z guney (deniz). Yukseklik yalnizca z'ye baglidir: sahil duz, arka mahalle yokus yukari.
import sys,os,math,json,random,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from yapi import Yapi,A; from glb import Glb
V=sys.argv[-1]; UV=json.load(open(V+'/tabela.json')); Y=Yapi(); rn=random.Random(2027); pi=math.pi
XS=[-105,-35,35,105]; YAR=4.3; KX=2.3; ZS=[92,28,-38,-97]; ZY=[4.3,7.2,4.3,4.3]; KZ=[2.5,4.3,2.2,2.5]; KB=.13
BX=[(-150,-111.6),(-98.4,-41.6),(-28.4,28.4),(41.6,98.4),(111.6,150)]; BZ=[(39.5,85.2),(-31.5,16.5),(-90.2,-44.5)]
KN=[(400,0),(-12,0),(-31.5,2.8),(-50,2.8),(-90,8.6),(-104,8.6),(-175,15),(-400,24)]; _z=[k[0] for k in KN][::-1]; _y=[k[1] for k in KN][::-1]
H=lambda z: float(np.interp(z,_z,_y))
ORN={}; CARP=[]; LAMBA=[]; YUK=[]; KAP=[]; NOK={'satici':[],'vitrin':[],'stok':[]}; ISIK=[]; YURU=Yapi(); ORT=[]
r_=rn.uniform; sec=rn.choice
def orn(ad,x,y,z,a=0,s=1,c=(1,1,1),dunya=False):   # yerel cerceveye gore ornek
    p=A([x,y,z],float) if dunya else Y.dun([x,y,z]); s=(s,s,s) if np.isscalar(s) else s; a=a if dunya else a+Y.aci()
    ic=Y.par[0]=='i'; k=16 if ic else 50; ORN.setdefault((ad+('#' if ic else ''),int(p[0]//k),int(p[2]//k)),[]).append([round(float(v),3) for v in(*p,a,*s,*c)])
def lamba(x,y,z,tur,dunya=False): p=A([x,y,z],float) if dunya else Y.dun([x,y,z]); LAMBA.append([round(float(v),2) for v in p]+[tur])
def carp(x0,x1,y0,y1,z0,z1,a=0): CARP.append([round(float(v),3) for v in((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,a)])
def parca(x,z,on='c'): Y.par=f'{on}{int(x//50)}_{int(z//50)}'
def dilim(z0,z1,ad=12):   # kot kiriklarinda ve her ad metrede bol
    s={z0,z1}|{k[0] for k in KN if z0<k[0]<z1}; L=sorted(s); o=[L[0]]
    for a,b in zip(L,L[1:]): n=max(1,math.ceil((b-a)/ad)); o+=[a+(b-a)*(i+1)/n for i in range(n)]
    return o
def zemin(mat,x0,x1,z0,z1,dy=0,renk=(1,1,1),yuru=True,ad=12,yf=None):
    Y.yer(); yf=yf or H; L=dilim(z0,z1,ad); n=max(1,math.ceil((x1-x0)/50))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n
        for u,v in zip(L,L[1:]):
            parca((a+b)/2,(u+v)/2); P=[[a,yf(v)+dy,v],[b,yf(v)+dy,v],[b,yf(u)+dy,u],[a,yf(u)+dy,u]]; Y.dort(mat,*P,renk=renk)
            if yuru: YURU.dort('y',*P)
def cizgi(x0,x1,z0,z1,c=(.8,.8,.77),dy=.012): Y.yer(); parca((x0+x1)/2,(z0+z1)/2); Y.dort('cizgi',[x0,H(z1)+dy,z1],[x1,H(z1)+dy,z1],[x1,H(z0)+dy,z0],[x0,H(z0)+dy,z0],renk=c)
# ---------------------------------------------------------------- kaldirim adasi
def ada(x0,x1,z0,z1,sx,s0,s1,ic='beton2',kal='kaldirim',ic_ciz=True,sy=None):   # s0: kuzey, s1: guney kaldirim eni; sx: dogu-bati
    sb,sd=sx if isinstance(sx,tuple) else (sx,sx)
    for a in((x0,x1,z0-s0,z0),(x0,x1,z1,z1+s1),(x0-sb,x0,z0,z1),(x1,x1+sd,z0,z1)):
        if a[1]-a[0]>.01 and a[3]-a[2]>.01: zemin(kal,*a,dy=KB)
    if ic_ciz: zemin(ic,x0,x1,z0,z1,dy=KB)
    P=[]
    def kose(cx,cz,rx,rz,a0):
        for i in range(9): a=a0+pi/2*i/8; P.append((cx+math.sin(a)*rx,cz+math.cos(a)*rz))
    def kenar(a,b):
        L=dilim(min(a[1],b[1]),max(a[1],b[1]),8) if a[0]==b[0] else None
        if L: [P.append((a[0],z)) for z in(L if a[1]<b[1] else L[::-1])[1:-1]]
        else: n=max(1,int(abs(a[0]-b[0])/10)); [P.append((a[0]+(b[0]-a[0])*i/n,a[1])) for i in range(1,n)]
    kose(x1,z1,sd,s1,0); 
    kenar((x1+sd,z1),(x1+sd,z0)); kose(x1,z0,sd,s0,pi/2); kenar((x1,z0-s0),(x0,z0-s0)); kose(x0,z0,sb,s0,pi); kenar((x0-sb,z0),(x0-sb,z1)); kose(x0,z1,sb,s1,3*pi/2); kenar((x0,z1+s1),(x1,z1+s1))
    P=A(P); n=len(P); Q=np.roll(P,-1,0); t=(np.roll(P,-1,0)-np.roll(P,1,0)); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; no=np.stack([-t[:,1],t[:,0]],1)   # disa normal (saat yonunun tersi, ustten)
    if (no[0]@(P[0]-P.mean(0)))<0: no=-no
    for i in range(9*4):   # kose yelpazeleri
        k=[(x1,z1),(x1,z0),(x0,z0),(x0,z1)][i//9]
    def yel(cx,cz,rx,rz,a0):
        if rx<.01 or rz<.01: return
        parca(cx,cz); q=[(cx+math.sin(a0+pi/2*i/8)*rx,cz+math.cos(a0+pi/2*i/8)*rz) for i in range(9)]; y=H(cz)+KB
        for a,b in zip(q,q[1:]): Y.yer(); T=[[cx,y,cz],[a[0],H(a[1])+KB,a[1]],[b[0],H(b[1])+KB,b[1]]]; Y.ham(kal,T,[[0,1,0]]*3,[[p[0],p[2]] for p in T],[0,1,2]); YURU.ham('y',T,[[0,1,0]]*3,[[0,0]]*3,[0,1,2])
    yel(x1,z1,sd,s1,0); yel(x1,z0,sd,s0,pi/2); yel(x0,z0,sb,s0,pi); yel(x0,z1,sb,s1,3*pi/2); Y.yer()
    for i in range(n):   # bordur tasi: ust serit + dik yuz + yurume rampasi
        j=(i+1)%n; a,b=P[i],P[j]; 
        if np.linalg.norm(b-a)<.02: continue
        ai,bi=a-no[i]*.17,b-no[j]*.17; ya,yb=H(a[1]),H(b[1]); parca(*a); g=lambda p,y:[p[0],y,p[1]]
        q=[g(a,ya+KB+.004),g(b,yb+KB+.004),g(bi,yb+KB+.004),g(ai,ya+KB+.004)]
        if np.cross(A(q[1])-A(q[0]),A(q[3])-A(q[0]))[1]<0: q=[q[1],q[0],q[3],q[2]]
        k=.82+.2*rn.random(); Y.dort('granit',*q,renk=(k,k,k)); d=[g(a,ya-.02),g(b,yb-.02),g(b,yb+KB+.004),g(a,ya+KB+.004)]
        nn=np.cross(A(d[1])-A(d[0]),A(d[3])-A(d[0])); d=d if nn@A([no[i][0],0,no[i][1]])>0 else [d[1],d[0],d[3],d[2]]; Y.dort('granit',*d,renk=(k,k,k))
        ao,bo=a+no[i]*.34,b+no[j]*.34; q=[g(ao,H(ao[1])-.005),g(bo,H(bo[1])-.005),g(b,yb+KB),g(a,ya+KB)]
        if np.cross(A(q[1])-A(q[0]),A(q[3])-A(q[0]))[1]<0: q=[q[1],q[0],q[3],q[2]]
        YURU.dort('y',*q)
# ---------------------------------------------------------------- cephe parcalari: dx duzeltme, delikler (merkez, en, alt, yukseklik), girinti, dis kenar derinligi
PEN={'pen_b':(1.5,[(0,1.9,0,2.2)],0,0),'pen_c':(1.5,[(-.755,.9,0,2.2),(.755,.9,0,2.2)],0,0),'pen_k':(1.5,[(0,.92,0,2.2)],0,0),'kapi':(1.5,[(0,1.3,0,2.7)],0,0),'kapi_b':(1.5,[(0,1.9,0,2.7)],0,0),
 'fpen_b':(1.5,[(0,2.1,.66,1.6)],0,.22),'fpen_o':(1.5,[(0,1.44,.66,1.6)],0,.22),'fpen_c':(1.5,[(-.75,.8,.66,1.6),(.75,.8,.66,1.6)],0,.22),'fkapi':(1.5,[(0,1.5,0,2.22)],0,.2),'fgaraj':(3,[(0,3.0,0,2.6)],0,.2),
 'pvc':(0,[(0,1.56,.9,1.46)],-.13,.15),'pvc3':(0,[(0,2.16,.9,1.46)],-.13,.15),'pvck':(0,[(0,.66,1.5,.66)],-.13,.15),'fransiz':(0,[(0,1.66,.1,2.31)],-.16,.18),'ahsp':(0,[(0,.91,.75,1.71)],-.08,.1),'bkapi':(0,[(0,1.66,.02,2.16)],-.13,.15)}
def sira(mat,x0,x1,y0,y1,del_,renk,girinti=0):   # delikli duvar seridi
    x=x0
    for cx,w,a,h in sorted(del_):
        l,r,b,t=cx-w/2,cx+w/2,y0+a,y0+a+h
        if l>x+.001: Y.dort(mat,[x,y0,0],[l,y0,0],[l,y1,0],[x,y1,0],renk=renk)
        if b>y0+.001: Y.dort(mat,[l,y0,0],[r,y0,0],[r,b,0],[l,b,0],renk=renk)
        if t<y1-.001: Y.dort(mat,[l,t,0],[r,t,0],[r,y1,0],[l,y1,0],renk=renk)
        if girinti: g=-girinti; Y.dort(mat,[l,b,g],[l,b,0],[l,t,0],[l,t,g],renk=renk); Y.dort(mat,[r,b,0],[r,b,g],[r,t,g],[r,t,0],renk=renk); Y.dort(mat,[l,t,0],[r,t,0],[r,t,g],[l,t,g],renk=renk); Y.dort(mat,[l,b,g],[r,b,g],[r,b,0],[l,b,0],renk=renk)
        x=r
    if x<x1-.001: Y.dort(mat,[x,y0,0],[x1,y0,0],[x1,y1,0],[x,y1,0],renk=renk)
def delik(ad,cx): return [(cx+d[0],d[1],d[2],d[3]) for d in PEN[ad][1]]
def tak(ad,cx,y,c=(1,1,1),sx=1): dx,_,z,_=PEN[ad]; alt={'pvc':.88,'pvc3':.88,'pvck':1.48,'fransiz':.08,'ahsp':.73,'bkapi':0}.get(ad,0); orn(ad,cx+dx*sx,y+alt,z,0,(sx,1,1),c)
URUN={7:'manav',6:'manav',4:'kitap',43:'kitap',22:'elek',23:'elek',28:'elek',29:'elek',30:'elek',31:'elek',32:'elek',33:'elek',1:'elek',3:'kahve',19:'kahve',10:'kahve',39:'kahve',12:'kahve',20:'kahve',8:'kitap',9:'bez',40:'bez',44:'bez',24:'kutu',25:'mobilya',26:'mobilya',11:'cicek',15:'alet',34:'alet',36:'alet',17:'kahve',27:'elek',21:'kutu',5:'berber',14:'berber'}
SOKAK_TAB=[4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,24,25,26,27,38,39,40,41,42,43,44,45,46,47]; _tb=[]
def yeni_tab(l=None):
    global _tb
    if l: return l.pop(0) if l else 16
    if not _tb: _tb=SOKAK_TAB[:]; rn.shuffle(_tb)
    return _tb.pop()
def dukkan(x0,x1,h,t,derin=4.6,acik=False,tente=None,kapi=None,ic=None,yk=2.95):   # yerel cephe cercevesinde bir dukkan onu + ici
    w=x1-x0; c0=sec([(.05,.055,.06),(.16,.07,.04),(.05,.12,.1),(.5,.48,.42),(.07,.09,.16)]); m=(x0+x1)/2; k=ic or URUN.get(t,'kutu'); on=Y.par
    for s in(x0+.14,x1-.14): Y.kutu('boya',s,yk/2,.02,.28,yk,.16,c0,.015)
    Y.kutu('boya',m,(yk+h)/2,.04,w,h-yk,.2,c0,.02); tw=min(w-.6,4.9); Y.kutu('metal',m,yk+.36,.2,tw+.12,.64,.12,(.1,.1,.11),.02); u=UV[f'tab{t}']; Y.dort('tabela_i',[m-tw/2,yk+.08,.264],[m+tw/2,yk+.08,.264],[m+tw/2,yk+.64,.264],[m-tw/2,yk+.64,.264],uv=u)
    kx=kapi if kapi is not None else sec([x0+1.0,x1-1.0]); a,b=x0+.28,x1-.28
    for l,r in((a,kx-.52),(kx+.52,b)):   # camekanlar
        if r-l<.25: continue
        Y.kutu('boya',(l+r)/2,.22,-.12,r-l,.44,.14,c0,.01); Y.kutu('cam',(l+r)/2,(yk+.44)/2,-.12,r-l,yk-.44,.012); Y.kutu('metal',(l+r)/2,yk-.05,-.12,r-l,.1,.09,(.12,.12,.13)); n=max(1,round((r-l)/1.9)); [Y.kutu('metal',l+(r-l)*i/n,yk/2+.2,-.12,.06,yk-.44,.09,(.12,.12,.13)) for i in range(n+1)]
    if not acik: Y.kutu('metal',kx,yk-.35,-.2,1.0,.08,.08,(.12,.12,.13)); Y.kutu('cam',kx,1.2,-.24,.9,2.3,.012); [Y.kutu('metal',kx+s*.47,1.25,-.24,.07,2.5,.07,(.12,.12,.13)) for s in(-1,1)]; Y.kutu('metal',kx,.06,-.24,.9,.12,.06,(.12,.12,.13)); Y.boru('metal',[[kx+.34,.9,-.17],[kx+.34,1.35,-.17]],.018,6,(.7,.7,.7))
    # ic mekan
    Y.par='i'+on[1:]; g=-derin; dv=sec([(.85,.82,.75),(.72,.78,.76),(.8,.7,.58),(.62,.66,.7)]); Y.dort(sec(['karo','parke','mozaik_zemin']) if k!='elek' else 'karo',[x0+.1,.015,0],[x1-.1,.015,0],[x1-.1,.015,g],[x0+.1,.015,g]); Y.dort('siva2',[x0+.1,yk,g],[x1-.1,yk,g],[x1-.1,yk,0],[x0+.1,yk,0],renk=(.95,.95,.93))
    Y.dort('siva2',[x0+.1,0,g],[x1-.1,0,g],[x1-.1,yk,g],[x0+.1,yk,g],renk=dv); Y.dort('siva2',[x0+.1,0,0],[x0+.1,0,g],[x0+.1,yk,g],[x0+.1,yk,0],renk=dv); Y.dort('siva2',[x1-.1,0,g],[x1-.1,0,0],[x1-.1,yk,0],[x1-.1,yk,g],renk=dv)
    for i in range(2): Y.kutu('isik',m,yk-.05,g*(.3+.4*i),w*.6,.05,.14,(1,.93,.8))
    lamba(m,yk-.5,g*.45,'d')
    raf={'kitap':'raf_kitap','elek':'raf_elek','bez':'raf_bez','kahve':'raf_sise','manav':'raf_sise'}.get(k,'raf_kutu'); n=max(1,int((w-.6)/2.0)); rw=(w-.6)/n
    if k not in('berber','mobilya'): 
        for i in range(n): l=x0+.3+rw*i; Y.dort('tabela',[l,.15,g+.32],[l+rw,.15,g+.32],[l+rw,2.25,g+.32],[l,2.25,g+.32],uv=UV[raf]); 
        Y.kutu('ahsap_b',m,2.28,g+.17,w-.5,.05,.34); Y.dort('tabela',[x0+.42,.15,-.9],[x0+.42,.15,g+.4],[x0+.42,2.25,g+.4],[x0+.42,2.25,-.9],uv=UV[raf])
    tz=x1-1.5 if kx<m else x0+1.5; Y.kutu('ahsap_b',tz,.5,g*.62,1.7,1.0,.6,pah=.015); orn('yazarkasa',tz+.3,1.0,g*.62,0,.62)
    vx=[(l+r)/2 for l,r in((a,kx-.52),(kx+.52,b)) if r-l>.8]; vw=max([r-l for l,r in((a,kx-.52),(kx+.52,b))])
    for v in vx:
        Y.kutu('ahsap_b',v,.5,-.55,max(.8,vw-.5) if len(vx)==1 else 1.2,.06,.55,pah=.01)
        for i in range(max(2,int(vw/.8)) if len(vx)==1 else 2):
            q=v+(i-(max(2,int(vw/.8))-1)/2 if len(vx)==1 else i-.5)*.75; a_=r_(-.3,.3)
            if k=='manav': orn('kutu_p',q,.53,-.55,0,.9); [orn(sec(['elma','limon','nar','misket']),q+r_(-.16,.16),.72+r_(0,.06),-.55+r_(-.2,.2),r_(0,6),1.1) for _ in range(9)]
            elif k=='elek': orn(sec(['laptop','konsol','tv','teyp','kol','devre']),q,.53,-.55,a_,.9)
            elif k=='kahve': orn(sec(['cay','kruvasan','sarkit' if 0 else 'cay']),q,.53,-.55,a_,1)
            elif k=='cicek': orn(sec(['bitki1','bitki2','bitki4']),q,.53,-.55,a_,.8)
            elif k=='alet': orn(sec(['cantam','tornavida','merdiven' if 0 else 'cantam','lamba_m']),q,.53,-.55,a_,.8)
            elif k=='mobilya': orn(sec(['bavul','teyp','lamba_m','saat']),q,.53,-.55,a_,.9)
            elif k=='bez': orn('koli',q,.53,-.55,a_,.8,sec([(1,.6,.6),(.6,.8,1),(1,.9,.6)]))
            else: orn(sec(['koli','bitki4','cantam','bavul']),q,.53,-.55,a_,.7)
    if k in('berber','mobilya'): orn('koltuk',m,0,g+.9,0); orn('bitki1',x0+.7,0,g+.6,0,.9)
    Y.par=on
    if tente is not None: orn('tente5' if w>4.2 else 'tente3',m,yk+.02,.12,0,((w-.3)/(5 if w>4.2 else 3),1,1),tente)
TENTE=[(.55,.06,.04),(.05,.25,.14),(.06,.13,.3),(.6,.38,.06),(.35,.09,.16),(.5,.5,.46)]
KENT=[(.055,.06,.065),(.75,.73,.68),(.16,.09,.05),(.06,.13,.11),(.3,.32,.33)]
def cephe(L,y0,kat,stil,B,tip,zem,hz):   # yerel cerceve: x 0..L, y mutlak. B: bina bilgisi
    n=max(1,round(L/3)); w=L/n; sx=w/3; kh=3.1; du,dr=B['duvar'],B['renk']; al,ar=B['alt'],B['altr']; yT=y0+hz+kat*kh; Y0=Y.T[1]; gir=lambda p:PEN[p][3]
    if tip=='yok': return
    if tip=='sagir': Y.dort(du if kat else al,[0,B['ymin'],0],[L,B['ymin'],0],[L,yT,0],[0,yT,0],renk=tuple(v*.92 for v in dr)); return
    if B['ymin']<y0-.02: Y.dort('tas2',[0,B['ymin']-.3,0],[L,B['ymin']-.3,0],[L,y0,0],[0,y0,0])
    # zemin kat
    Y.T[1]=y0; pasaj=tip=='pasaj'
    if pasaj: zem=['z']*n
    if tip=='arka' or not zem: zem=['p']*n if tip!='arka' else [sec(['p','p','.']) for _ in range(n)]
    i=0; kalan=[]
    for z in zem:
        if i>=n: break
        t=z[0] if isinstance(z,tuple) else z; e=min({'d':2,'D':3}.get(t,1),n-i); a,b=i*w,(i+e)*w
        if t in 'dD': dukkan(a,b,hz,z[1] if isinstance(z,tuple) and z[1] is not None else yeni_tab(),derin=min(4.6,B['derin']-1),tente=sec(TENTE) if rn.random()<.55 else None,**(z[2] if isinstance(z,tuple) and len(z)>2 else {}))
        else:
            m=(a+b)/2; p={'k':B['kapi'],'g':'fgaraj' if w*e>2.9 else 'fkapi','p':B['pen0'],'s':'s','.':'.','z':'z'}[t]
            if p=='z': pass
            elif p=='.': sira(al,a,b,0,hz,[],ar)
            elif p=='s': sira(al,a,b,0,hz,[(m,2.12,0,2.36)],ar,.2); [orn(sec(['kepenk','kepenk','kepenk2']),m+s*.53,0,-.08) for s in(-1,1)]
            elif p in('fgaraj',): sira(al,a,b,0,hz,[(m,min(3.0,w-.3),0,2.6)],ar,.2); orn('fgaraj',m+3*min(1,(w-.1)/3.32),0,0,0,(min(1,(w-.1)/3.32),1,1))
            else: sira(al,a,b,0,hz,delik(p,m),ar,gir(p)); tak(p,m,0,B['pr']); 
            if t=='k':
                Y.kutu('tas3',m,.0,.32,1.9,.14,.64,pah=.01); lamba(m,2.95,.5,'k') if rn.random()<.35 else 0; orn('aplik',m+1.05,2.0,.03,0,.8)
                if stil in('apartman','modern'): Y.kutu('beton',m,2.98,.45,2.4,.12,.95,pah=.01)
        i+=e
    Y.T[1]=Y0
    # ust katlar
    for f in range(1 if pasaj else 0,kat):
        yb=y0+hz+f*kh; Y.T[1]=yb
        for j in range(n):
            a,b=j*w,(j+1)*w; m=(a+b)/2; kol=B['kol'][(j+B['kay'])%len(B['kol'])] if tip!='arka' else sec(['pvc','pvc','pvck','.']) if stil in('apartman','modern') else B['kol'][j%len(B['kol'])].split('+')[0]
            p,*ek=kol.split('+')
            if stil=='ofis':
                Y.dort('panel',[a,0,0],[b,0,0],[b,.75,0],[a,.75,0],renk=dr); Y.dort('cam_ofis',[a,.75,-.06],[b,.75,-.06],[b,kh,-.06],[a,kh,-.06]); Y.kutu('metal',a,kh/2,.06,.09,kh,.22,(.2,.21,.22)); Y.kutu('metal',m,.75,0,w,.06,.1,(.2,.21,.22)); continue
            if p=='.': sira(du,a,b,0,kh,[],dr); continue
            if p=='bkapi': 
                sira(du,a,b,0,kh,delik('bkapi',m-.35*(w>2.6))+([] if w<2.7 else delik('pvck',m+1.0) if 0 else []),dr,.15); tak('bkapi',m-.35*(w>2.6),0); orn(B['balkon'],m,0,0,0,(w/3*.98,1,1),B['br'])
                if rn.random()<.3: orn('camasir',m,2.35 if rn.random()<.5 else .98,1.05 if 0 else .75,0,(w/3*.9,1,1))
                if rn.random()<.4: orn(sec(['bitki1','bitki2','bitki4']),m+r_(-1,1),0,.8,r_(0,6),r_(.7,1))
                if rn.random()<.35: orn('sandalye_p',m+r_(-.9,.9),0,.55,r_(0,6),.95)
                if rn.random()<.25: orn('canak',m+1.2*w/3,.9,1.1,r_(-.6,.6),.8)
                if rn.random()<.18: orn('tente3',m,2.85,.02,0,(w/3*.95,1,.9),sec(TENTE))
                continue
            sira(du,a,b,0,kh,delik(p,m),dr,gir(p)); tak(p,m,0,B['pr'])
            if 'd' in ek: orn('demir',m,.02,0)
            if 'c' in ek and rn.random()<.5: orn('saksi1',m,.62,.2,0,(.9,.7,.7)); orn('cali',m,.8,.2,r_(0,6),(.75,.55,.45))
            if stil in('apartman',) and rn.random()<.2: orn('klima',m+(-.9 if w>2.9 else 0),.12 if w<=2.9 else .35,.42,0,.8)
        # kat silmeleri
        if stil=='klasik': [orn('kornis',(j+1)*w,-.1,.01,0,(sx,1,1.6),B['sil']) for j in range(n)]
        elif stil=='tugla': [orn('fkornis',(j+1)*w,-.06,0,0,(sx,1,1)) for j in range(n)] if f==0 else 0
        elif stil=='apartman': Y.kutu('beton',L/2,-.08,.03,L,.16,.08,(.95,.94,.9))
    Y.T[1]=yT
    if stil=='klasik': [orn('tac',(j+1)*w,-.35,0,0,(sx,1,1),B['sil']) for j in range(n)]
    elif stil=='tugla': [orn('ftac',(j+1)*w,-.02,0,0,(sx,1,1.2)) for j in range(n)]
    if stil=='klasik' and tip=='cadde':   # kose taslari
        Y.T[1]=0
        for k in range(int((yT-y0-hz)/.62)): e=.5 if k%2 else .32; [Y.kutu('tas1',x,y0+hz+.3+k*.62,.02,e,.54,.08,(.95,.92,.85),.02) for x in(e/2,L-e/2)]
    Y.T[1]=Y0
def stil_sec(stil):
    PAS=[(.93,.8,.58),(.9,.66,.5),(.72,.8,.7),(.68,.76,.86),(.9,.88,.82),(.86,.62,.58),(.95,.88,.68),(.78,.7,.62)]; d=dict(balkon='balkon',br=(1,1,1),pr=(1,1,1),kay=rn.randint(0,3),sil=(1,1,1))
    if stil=='klasik': d.update(duvar=sec(['siva1','siva2','siva2']),renk=sec(PAS),alt='tas1',altr=sec([(.95,.92,.88),(.8,.78,.76),(.9,.8,.68)]),kapi=sec(['kapi','kapi_b']),pen0=sec(['pen_b','pen_k']),pr=sec(KENT),kol=sec([['pen_b','pen_k+d'],['pen_c'],['pen_k+d','pen_b','pen_b'],['pen_c','pen_b+d'],['pen_k+d']]),sil=(.95,.88,.74))
    if stil=='apartman': d.update(duvar=sec(['siva2','siva1','mozaik','siva4','btb']),renk=sec([(.93,.9,.82),(.85,.74,.58),(.72,.76,.74),(.9,.8,.7),(.78,.68,.62),(.95,.93,.9)]),alt=sec(['tas3','granit','siva2']),altr=(.9,.88,.84),kapi='fkapi',pen0='pvc',kol=sec([['bkapi','pvc'],['pvc','bkapi','pvc3'],['bkapi','pvc','pvck'],['pvc3','bkapi'],['bkapi','bkapi','pvc']]),balkon=sec(['balkon','balkon','balkon_c']))
    if stil=='modern': d.update(duvar=sec(['panel','kaplama','beton','tas3']),renk=sec([(1.5,1.5,1.5),(1,1,1),(1.15,1.1,1.05),(.8,.8,.82)]),alt='granit',altr=(.6,.6,.62),kapi='fkapi',pen0='fransiz',kol=sec([['fransiz','bkapi'],['fransiz','fransiz','bkapi'],['fransiz+c'],['bkapi','fransiz','pvc3']]),balkon='balkon_c')
    if stil=='tugla': d.update(duvar=sec(['tugla1','tugla3','tugla2','tugla4']),renk=sec([(1,1,1),(1,.92,.86),(.95,.95,1)]),alt='beton',altr=(.9,.88,.85),kapi='fkapi',pen0='fpen_o',kol=sec([['fpen_b'],['fpen_c','fpen_b'],['fpen_o']]))
    if stil=='ahsap': d.update(duvar='ahsap_boya',renk=sec([(.95,.93,.86),(.75,.3,.22),(.9,.75,.45),(.5,.66,.62),(.62,.7,.8),(.86,.62,.55),(.6,.72,.5)]),alt='tas2',altr=(1,.97,.92),kapi='kapi',pen0='ahsp',pr=sec([(1,1,1),(.45,.62,.55),(.55,.35,.25),(.8,.9,.95)]),kol=['ahsp'])
    if stil=='ofis': d.update(duvar='panel',renk=(1.3,1.35,1.4),alt='granit',altr=(.7,.7,.72),kapi='fkapi',pen0='fransiz',kol=['.'])
    return d
def bina(x0,x1,z0,z1,kat,stil,yuz,zem={},hz=None,cati=None,y0=None,ayar={}):   # yuz: {'G':'cadde',...}; G guney K kuzey D dogu B bati
    B=stil_sec(stil); B.update(ayar); mx,mz=(x0+x1)/2,(z0+z1)/2; on=[z for k,z in(('G',z1),('K',z0)) if yuz.get(k)=='cadde']; ys=[H(z0),H(z1)]; yb=(H(on[0]) if on else max(ys))+KB if y0 is None else y0
    if len(on)==2: yb=max(ys)+KB
    B['ymin']=min(ys)+KB; hz=hz or (3.75 if any('d' in str(v).lower() for v in zem.values()) else 3.3); B['derin']=min(x1-x0,z1-z0); yT=yb+hz+kat*3.1
    if stil=='ahsap': return ahsap(x0,x1,z0,z1,kat,yuz,B,yb)
    for k,(a,b) in {'G':((x0,z1),(x1,z1)),'K':((x1,z0),(x0,z0)),'D':((x1,z1),(x1,z0)),'B':((x0,z0),(x0,z1))}.items(): parca(mx,mz); L=Y.cephe(a,b); cephe(L,yb,kat,stil,B,yuz.get(k,'sagir'),zem.get(k),hz)
    Y.yer(); parca(mx,mz); YUK.append((x0,x1,z0,z1,yT)); carp(x0,x1,B['ymin']-2,yT+3,z0,z1) if not ayar.get('oyuk') else None; KAP.append([x0,x1,B['ymin']-1,yT,z0,z1])
    c=cati or ('kirma' if stil=='klasik' and rn.random()<.55 else 'duz')
    if c=='kirma': kirma(x0-.35,x1+.35,z0-.35,z1+.35,yT+.35,min(x1-x0,z1-z0)*.27,'kiremit' if rn.random()<.8 else 'arduvaz'); return yT
    ph=.95; pr=B['renk']
    for a in((x0,x1,z1-.2,z1),(x0,x1,z0,z0+.2),(x0,x0+.2,z0,z1),(x1-.2,x1,z0,z1)): Y.kutu(B['duvar'],(a[0]+a[1])/2,yT+ph/2,(a[2]+a[3])/2,a[1]-a[0],ph,a[3]-a[2],pr); Y.kutu('beton',(a[0]+a[1])/2,yT+ph+.03,(a[2]+a[3])/2,a[1]-a[0]+.08,.07,a[3]-a[2]+.08,pah=.01)
    Y.dort('beton2',[x0,yT+.01,z1],[x1,yT+.01,z1],[x1,yT+.01,z0],[x0,yT+.01,z0],renk=(1.1,1.1,1.1)); w,d=x1-x0-2,z1-z0-2
    if w>3 and d>3:
        Y.kutu(B['duvar'],mx+r_(-.2,.2)*w,yT+1.3,mz,2.6,2.6,3.2,pr); Y.kutu('beton',mx,yT+2.65,mz,0.01,.01,.01)
        for ad,p,m in(('gunes',.75,3),('depo',.5,2),('canak',.9,4),('anten',.6,2),('havaland',.9 if stil in('modern','ofis') else .15,3),('baca_t',.35,1)):
            for _ in range(rn.randint(1,m)):
                if rn.random()<p: orn(ad,mx+r_(-.46,.46)*w,yT+.01,mz+r_(-.46,.46)*d,r_(-.3,.3) if ad!='canak' else r_(-1,.6),1,dunya=True)
    return yT
def kirma(x0,x1,z0,z1,y,h,mat='kiremit',sacak=True):
    w,d=x1-x0,z1-z0; k=min(w,d)/2; r0,r1=((x0+k,(z0+z1)/2),(x1-k,(z0+z1)/2)) if w>=d else (((x0+x1)/2,z0+k),((x0+x1)/2,z1-k)); s=math.hypot(k,h); Y.yer()
    P=lambda p,yy:[p[0],yy,p[1]]; a,b,c,e=(x0,z1),(x1,z1),(x1,z0),(x0,z0); ra,rb=P(r0,y+h),P(r1,y+h)
    def yuzey(p,q,u,v,ln,t0,t1): Y.dort(mat,P(p,y),P(q,y),u,v,uv=[[0,0],[ln,0],[t1,-s],[t0,-s]])
    if w>=d: yuzey(a,b,rb,ra,w,k,w-k); yuzey(c,e,ra,rb,w,k,w-k); yuzey(b,c,rb,rb,d,k,k); yuzey(e,a,ra,ra,d,k,k)
    else: yuzey(a,b,rb,rb,w,k,k); yuzey(c,e,ra,ra,w,k,k); yuzey(b,c,ra,rb,d,k,d-k); yuzey(e,a,rb,ra,d,k,d-k)
    if sacak: Y.kutu('ahsap_b',(x0+x1)/2,y-.05,(z0+z1)/2,w,.1,d,(.8,.75,.7)); Y.boru('kiremit',[ra,rb],.1,6,(.8,.8,.8)) if np.linalg.norm(A(ra)-A(rb))>.3 else 0; [Y.boru('kiremit',[P(p,y+.03),q],.09,6,(.8,.8,.8)) for p,q in((a,ra if w>=d else rb),(b,rb),(c,rb if w>=d else ra),(e,ra))]
    YUK.append((x0,x1,z0,z1,y+h*.5)); orn('baca_t',(x0+x1)/2+r_(-.2,.2)*w,y+h*.35,(z0+z1)/2+d*.12,0,1,dunya=True)
def ahsap(x0,x1,z0,z1,kat,yuz,B,yb):   # cumbali ahsap ev
    kat=min(kat,2); hz=2.9; kh=2.9; yT=yb+hz+kat*kh; mx,mz=(x0+x1)/2,(z0+z1)/2; bey=(.88,.86,.8)
    for k,(a,b) in {'G':((x0,z1),(x1,z1)),'K':((x1,z0),(x0,z0)),'D':((x1,z1),(x1,z0)),'B':((x0,z0),(x0,z1))}.items():
        parca(mx,mz); L=Y.cephe(a,b); tip=yuz.get(k,'sagir')
        if tip=='sagir': Y.dort('ahsap_boya',[0,B['ymin'],0],[L,B['ymin'],0],[L,yT,0],[0,yT,0],renk=B['renk']); continue
        if B['ymin']<yb: Y.dort('tas2',[0,B['ymin']-.3,0],[L,B['ymin']-.3,0],[L,yb,0],[0,yb,0])
        n=max(2,round(L/2.1)); w=L/n; Y.T[1]=yb; kp=rn.randrange(n) if tip=='cadde' else -1
        for j in range(n): m=(j+.5)*w; p='kapi' if j==kp else 'ahsp'; sira('tas2',j*w,(j+1)*w,0,hz,delik(p,m),B['altr'],.1); tak(p,m,0,B['pr'] if p=='ahsp' else sec([(.3,.12,.06),(.06,.15,.12)])); Y.kutu('tas3',m,.0,.3,1.6,.12,.6) if p=='kapi' else 0
        cum=tip=='cadde' and L>5; c0,c1=(L*.2,L*.8) if n!=3 else (w*.02,L-w*.02); cz=.95
        for f in range(kat):
            Y.T[1]=yb+hz+f*kh; Y.kutu('ahsap_b',L/2,0,.03,L,.16,.1,bey)
            if cum:   # cumba: cikma oda
                for l,r in((0,c0),(c1,L)): sira('ahsap_boya',l,r,0,kh,delik('ahsp',(l+r)/2) if r-l>1.7 else [],B['renk'],.1); tak('ahsp',(l+r)/2,0,B['pr']) if r-l>1.7 else 0
                T0=Y.T.copy(); Y.T=Y.dun([0,0,cz]); m2=max(2,round((c1-c0)/1.75)); ww=(c1-c0)/m2
                for j in range(m2): m=c0+(j+.5)*ww; sira('ahsap_boya',c0+j*ww,c0+(j+1)*ww,0,kh,delik('ahsp',m),B['renk'],.1); tak('ahsp',m,0,B['pr'],min(1,ww/1.95))
                Y.kutu('ahsap_b',(c0+c1)/2,0,.02,c1-c0+.12,.2,.12,bey); [Y.kutu('ahsap_b',x,kh/2,.01,.16,kh,.1,bey) for x in(c0+.06,c1-.06)]; Y.T=T0
                Y.dort('ahsap_boya',[c0,0,0],[c0,0,cz],[c0,kh,cz],[c0,kh,0],renk=B['renk']); Y.dort('ahsap_boya',[c1,0,cz],[c1,0,0],[c1,kh,0],[c1,kh,cz],renk=B['renk'])
                if f==0: Y.dort('ahsap_b',[c0,0,0],[c1,0,0],[c1,0,cz],[c0,0,cz],renk=bey); [Y.dort('ahsap_b',[x-.07,-.9,0],[x+.07,-.9,0],[x+.07,0,cz*.95],[x-.07,0,cz*.95],renk=bey) for x in np.linspace(c0+.3,c1-.3,3)]
            else:
                for j in range(n): m=(j+.5)*w; sira('ahsap_boya',j*w,(j+1)*w,0,kh,delik('ahsp',m),B['renk'],.1); tak('ahsp',m,0,B['pr'])
            [Y.kutu('ahsap_b',x,kh/2,.01,.16,kh,.08,bey) for x in(.07,L-.07)]
    Y.yer(); parca(mx,mz); e=1.15 if any(v=='cadde' for v in yuz.values()) else .5; f=lambda k:(1.35 if yuz.get(k)=='cadde' else .15); kirma(x0-f('B'),x1+f('D'),z0-f('K'),z1+f('G'),yT+.1,min(x1-x0,z1-z0)*.24); YUK.append((x0,x1,z0,z1,yT)); carp(x0,x1,B['ymin']-2,yT+3,z0,z1); KAP.append([x0,x1,B['ymin']-1,yT,z0,z1]); return yT
# ---------------------------------------------------------------- ada cevresini binayla doldur
def bol(a,b,en=(9,15)):
    L=b-a; o=[]; 
    while L>en[1]+en[0]*.8: w=3*rn.randint(int(en[0]/3),int(en[1]/3)); o.append(w); L-=w
    if L>en[1]*1.25: o+=[L/2,L/2]
    else: o.append(L)
    rn.shuffle(o); q=[a]; [q.append(q[-1]+w) for w in o]; q[-1]=b; return list(zip(q,q[1:]))
def zemin_kat(L,tur):
    n=max(1,round(L/3)); o=[]
    if tur=='dukkan':
        k=n; kapi=rn.random()<.75 and n%2==1 or n>4
        if kapi: o.append('k'); k-=1
        while k>=2: o.append(('d',None)); k-=2
        if k: o.append(sec(['s','p']))
        rn.shuffle(o)
    elif tur=='karma': o=['k']+[sec(['p','s',('d',None)]) for _ in range(n)]; rn.shuffle(o)
    elif tur=='sanayi': o=[sec(['g','g','k','p']) for _ in range(n)]
    else: o=['k']+['p']*(n-1); rn.shuffle(o)
    return o
def cevre(x0,x1,z0,z1,st,kat,G='dukkan',K='daire',D='daire',Bt='daire',dG=12,dK=10,dY=11,ozel=None,cati=None):   # st: {yuz: [stiller]}
    kt=lambda:rn.randint(*kat); s=lambda k:sec(st[k] if isinstance(st,dict) else st)
    if G:
        for i,(a,b) in enumerate(bol(x0,x1)):
            if ozel and ozel(a,b): continue
            y={'G':'cadde','K':'arka'}; z={'G':zemin_kat(b-a,G)}
            if a==x0 and Bt is not None: y['B']='cadde'; z['B']=zemin_kat(dG,'karma' if Bt=='dukkan' else 'daire')
            if b==x1 and D is not None: y['D']='cadde'; z['D']=zemin_kat(dG,'karma' if D=='dukkan' else 'daire')
            bina(a,b,z1-dG,z1,kt(),s('G'),y,z)
    if K:
        for a,b in bol(x0,x1):
            y={'K':'cadde','G':'arka'}; z={'K':zemin_kat(b-a,K)}
            if a==x0 and Bt is not None: y['B']='cadde'
            if b==x1 and D is not None: y['D']='cadde'
            bina(a,b,z0,z0+dK,kt(),s('K'),y,z)
    a,b=z0+(dK if K else 0),z1-(dG if G else 0)
    if x1-x0>dY*2+2:
        if D and b-a>7: [bina(x1-dY,x1,p,q,kt(),s('D'),{'D':'cadde','B':'arka'},{'D':zemin_kat(q-p,D)}) for p,q in bol(a,b,(8,13))]
        if Bt and b-a>7: [bina(x0,x0+dY,p,q,kt(),s('B'),{'B':'cadde','D':'arka'},{'B':zemin_kat(q-p,Bt)}) for p,q in bol(a,b,(8,13))]
    elif b-a>7: [bina(x0,x1,p,q,kt(),s('D'),{'B':'cadde' if Bt else 'sagir','D':'cadde' if D else 'sagir'},{'B':zemin_kat(q-p,Bt or 'daire'),'D':zemin_kat(q-p,D or 'daire')}) for p,q in bol(a,b,(9,14))]
# ================================================================ YERLESIM
# --- yollar
for (z,h,k) in zip(ZS,ZY,KZ):
    if z==28: zemin('asfalt',-150,150,z-h-k,24.75); zemin('set',-150,150,24.75,31.25,.004); zemin('asfalt',-150,150,31.25,z+h+k)
    else: zemin('asfalt',-150,150,z-h-k,z+h+(k if z!=92 else 0))
for x in XS:
    for a,b in((39.5,85.2),(-31.5,16.5),(-90.2,-44.5)): zemin('asfalt',x-6.6,x+6.6,a,b)
for tz in(26.4,29.6):   # tramvay raylari
    for s in(-.72,.72):
        for i in range(6): Y.yer(); parca(-125+i*50,28); Y.kutu('metal',-125+i*50,.012,tz+s,50,.02,.07,(.5,.49,.47),yuz='ust on arka'); Y.kutu('boya',-125+i*50,.006,tz+s+.06,50,.012,.05,(.02,.02,.02),yuz='ust')
KAV=[(x,z) for x in XS for z in ZS]
def uzak_kavsak(v,L,m): return all(abs(v-q)>m for q in L)
for zi,z in enumerate(ZS):   # serit cizgileri (dogu-bati)
    x=-148
    while x<146:
        if uzak_kavsak(x+1.5,XS,10): cizgi(x,x+3,z+1.1-.06 if z!=28 else 20.75,z+1.1+.06 if z!=28 else 20.87) if z!=28 else None
        x+=7
    if z==28: [cizgi(a,b,q-.06,q+.06) for q in(24.6,31.4) for a,b in((-150,-114),(-96,-44),(-26,26),(44,96),(114,150))]
    else:
        for a,b in((-150,-114),(-96,-44),(-26,26),(44,96),(114,150)): cizgi(a,b,z-2.15,z-2.05); [cizgi(q,q+.1,z-4.2,z-2.1) for q in np.arange(a+1,b-1,5.6)]
for x in XS:
    for (a,b) in((39.5,85.2),(-31.5,16.5),(-90.2,-44.5)):
        z=a+3
        while z<b-4: cizgi(x-1.16,x-1.04,z,z+2.6); z+=6.5
        cizgi(x+2.05,x+2.15,a+4,b-4); [cizgi(x+2.1,x+4.2,q,q+.1) for q in np.arange(a+4,b-3.9,5.6)]
YAYA=[]
for i,x in enumerate(XS):   # yaya gecitleri
    for j,z in enumerate(ZS):
        h=ZY[j]; k=KZ[j]
        for s in(-1,1):   # yolun iki yakasini baglayan (z yonunde yuruyen) gecitler: dogu-bati yolunda
            cx=x+s*(6.6+1.6); [cizgi(cx-1.4,cx+1.4,z-h+.3+q*.95,z-h+.8+q*.95) for q in range(int(2*h/.95))]; YAYA.append((cx,z,'z',h))
            if (j==0 and s==1) or (j==3 and s==-1): continue
            cz=z+s*(h+k+1.6); [cizgi(x-YAR+.3+q*.95,x-YAR+.8+q*.95,cz-1.4,cz+1.4) for q in range(9)]; YAYA.append((x,cz,'x',YAR))
# --- kaldirim adalari
IC={(1,0):'arnavut',(2,1):'meydan',(3,0):'cim',(2,2):'arnavut',(3,2):'santiye'}
for i,(a,b) in enumerate(BX):
    for j,(c,d) in enumerate(BZ):
        s0,s1=[(4.3,2.5),(2.2,4.3),(2.5,2.2)][j]; ada(a,b,c,d,(0 if i==0 else KX,0 if i==4 else KX),s0,s1,ic=IC.get((i,j),'beton2'),kal='kaldirim' if j else 'parke_tas' if i!=2 else 'kaldirim',ic_ciz=(i,j) not in((2,0),(2,2),(2,1)))
ada(-150,150,-118,-103.8,(0,0),0,2.5,ic='beton2'); 
ada(-150,150,98.8,110,(0,0),2.5,0,ic='levha_tas',kal='parke_tas')
APA=['apartman','apartman','klasik']; KLA=['klasik','klasik','tugla']; KAR=['apartman','klasik','modern','apartman']
# A1: otopark ve oto tamirciler
cevre(-150,-111.6,39.5,53,['tugla','apartman'],(2,3),G=None,K='karma',Bt=None,D='karma',dK=13.5)
cevre(-150,-137,53,85.2,['tugla'],(1,1),G='sanayi',K=None,D='sanayi',Bt=None,dG=11)
zemin('asfalt',-136.5,-112.2,54,84.6,KB+.012,yuru=False); [cizgi(-136,-130.6,q,q+.1,dy=KB+.024) for q in np.arange(56,83,2.7)]; [cizgi(-118.2,-112.8,q,q+.1,dy=KB+.024) for q in np.arange(56,83,2.7)]
# A2: carsi sokagi
cevre(-98.4,-73.6,39.5,85.2,['klasik','klasik','apartman','tugla'],(2,3),G='dukkan',K='dukkan',D='dukkan',Bt='karma'); cevre(-66.4,-41.6,39.5,85.2,['klasik','klasik','tugla','apartman'],(2,3),G='dukkan',K='dukkan',Bt='dukkan',D='karma')
for i in range(6):
    z=44+i*7.2
    for s in(-1,1):
        if rn.random()<.62:
            x=-70+s*2.3; Y.yer(x,KB,z+r_(-.6,.6),s*-pi/2+r_(-.05,.05)); orn('tezgah',0,0,0,0,1,sec(TENTE)); carp(x-.6,x+.6,0,2,z-1.2,z+1.2); mey=rn.sample(['elma','limon','nar','misket'],4)
            for q in range(4): [orn(mey[q],-.84+q*.56+r_(-.2,.2),1.0+r_(0,.07),.1+r_(-.3,.3),r_(0,6),1.25) for _ in range(16)]
for i in range(8):   # sokak ustu isik dizileri
    z=42.5+i*5.8; Y.yer(-73.4,0,z,0); n=7
    for q in range(n): t=q/n; h0=4.5-math.sin(t*pi)*.7; h1=4.5-math.sin((q+1)/n*pi)*.7; orn('ampul',q*.97,h0,0,0,(.97,1,1)) if 0 else ORN.setdefault(('ampul',-2,int(z//50)),[]).append([round(v,3) for v in(-73.4+q*.971,(h0+h1)/2,z,0,.97,1,1,1,1,1)])
    lamba(-70,3.7,z,'a',True) if i%2 else None
# A3: Bilgisayarcilar Pasaji
PT=[1,28,30,31,32,22,33]; PT2=[27,29,33,23,22,28,31]
for sx,tabs in((1,PT),(-1,PT2)):
    for (c,d),yuzk in(((39.5,62.35),'K'),((62.35,85.2),'G')):
        x0,x1=(4,28.4) if sx>0 else (-28.4,-4); dis='D' if sx>0 else 'B'; ic='B' if sx>0 else 'D'; st=stil_sec('klasik'); st.update(duvar='siva2',renk=(.93,.84,.66),alt='tas1',altr=(.98,.93,.84),kol=['pen_c','pen_b'],oyuk=1); rn2=rn.getstate()
        bina(x0,x1,c,d,3,'klasik',{yuzk:'cadde',dis:'cadde',ic:'pasaj',('G' if yuzk=='K' else 'K'):'yok'},{yuzk:zemin_kat(24.4,'dukkan'),dis:zemin_kat(22.85,'karma')},hz=3.75,cati='duz',ayar=st)
def pasaj_yan(sx,tabs):
    parca(sx*20,62); p0,p1=((4,39.5),(4,85.2)) if sx>0 else ((-4,85.2),(-4,39.5)); L=Y.cephe(p0,p1,KB); n=7; w=L/n
    for i in range(n):
        k=i if sx>0 else n-1-i; nuri=sx>0 and k==3; dukkan(i*w,(i+1)*w,3.75,tabs[k],derin=4.6,acik=nuri,kapi=i*w+w/2 if nuri else None,ic='elek'); m=(i+.5)*w
        sira('siva2',i*w,(i+1)*w,3.75,6.85,[(m-1.5,.92,4.2,2.2),(m+1.5,.92,4.2,2.2)] if 0 else [],(.93,.84,.66)); [orn('pen_k',m+q+1.5,4.1,.16,0,1,(.3,.16,.08)) for q in(-1.5,1.5)]; Y.kutu('tas1',i*w,3.75,.06,.5,7.4,.22,(.95,.9,.8),.02); [orn('kornis',i*w+(q+1)*w/3,3.7,.04,0,(w/9,1,2),(.95,.88,.74)) for q in range(3)]
        orn('aplik',i*w+.0,2.6,.19,0,1); lamba(i*w,2.6,.6,'k') if i%2 else None
    Y.kutu('tas1',L/2,7.25,.05,L,.3,.4,(.95,.9,.8),.02); Y.yer()
pasaj_yan(1,PT); pasaj_yan(-1,PT2)
zemin('mozaik_zemin',-3.2,3.2,39.5,85.2,KB,renk=(1.15,1.1,1.0)); [zemin('tas3',a,b,39.5,85.2,KB) for a,b in((-4,-3.2),(3.2,4))]; 
for a,b in((4,28.4),(-28.4,-4)): zemin('beton2',a,b,39.5,85.2,KB-.02)
Y.yer(); parca(0,62)
for i in range(21):   # cam tonoz
    z=39.7+i*2.265; pts=[[math.cos(pi*q/12)*4.05,7.4+math.sin(pi*q/12)*2.5,z] for q in range(13)]; Y.boru('metal',pts,.06,6,(.06,.1,.09)); 
    if i<20: [Y.dort('cam',pts[q+1],pts[q],[pts[q][0],pts[q][1],z+2.265],[pts[q+1][0],pts[q+1][1],z+2.265]) for q in range(12)]
[Y.boru('metal',[[math.cos(pi*q/6)*4.05,7.4+math.sin(pi*q/6)*2.5,39.7],[math.cos(pi*q/6)*4.05,7.4+math.sin(pi*q/6)*2.5,85]],.035,5,(.06,.1,.09)) for q in range(1,6)]
for i in range(7): orn('sarkit',0,6.0,43+i*6.4,0,2.2,dunya=True); Y.boru('metal',[[0,8,43+i*6.4],[0,9.8,43+i*6.4]],.012,4,(.05,.05,.05)); lamba(0,5.6,43+i*6.4,'p',True)
for sg,z in((-1,39.5),(1,85.2)):   # kapi kemerleri
    p0,p1=((-4,z),(4,z)) if sg>0 else ((4,z),(-4,z)); parca(0,z); Y.cephe(p0,p1,KB); Y.kutu('tas1',.35,2.6,.15,.7,5.2,.5,(.95,.9,.8),.03); Y.kutu('tas1',7.65,2.6,.15,.7,5.2,.5,(.95,.9,.8),.03); m=16
    for q in range(m): a0,a1=pi*q/m,pi*(q+1)/m; P=lambda a,r:[4-math.cos(a)*r,4.2+math.sin(a)*r*.75,.3]; Y.dort('tas1',P(a0,3.3),P(a1,3.3),[4-math.cos(a1)*4,9.6 if 1 else 0,.3],[4-math.cos(a0)*4,9.6,.3],renk=(.95,.9,.8)); Y.dort('tas1',P(a1,3.3),P(a0,3.3),[*P(a0,3.3)[:2],-.3],[*P(a1,3.3)[:2],-.3],renk=(.9,.85,.75))
    Y.kutu('metal',4,7.7,.42,7.4,1.0,.16,(.06,.08,.1),.02); u=UV['tab2']; Y.dort('tabela_i',[.45,7.27,.51],[7.55,7.27,.51],[7.55,8.13,.51],[.45,8.13,.51],uv=u); Y.kutu('tas1',4,9.75,.1,8.6,.4,.8,(.95,.9,.8),.04); orn('saat',4,8.55,.33,0,3.2); lamba(4,6.6,2,'k')
Y.yer()
# A4: park
def park(x0,x1,z0,z1):
    cx,cz=70,61; g=.0; [zemin('parke_tas',*q,KB+.02) for q in((68.6,71.4,z0,52),(68.6,71.4,71,z1),(x0,59,60,62.6),(82,x1,60,62.6))]; Y.yer(); parca(cx,cz); n=48; f=lambda a,r:[cx+math.cos(a)*r*1.25,0,cz+math.sin(a)*r*.95]
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n; P=lambda r,y:[A(f(a,r))+[0,y,0],A(f(b,r))+[0,y,0]]; p,q=P(10.4,KB+.02),P(8.0,KB+.02); Y.dort('parke_tas',q[0],q[1],p[1],p[0]) if 0 else Y.dort('parke_tas',p[1],p[0],q[0],q[1]); t,u=P(8.0,.5),P(7.5,.5); Y.dort('tas2',*[P(8.0,KB)[k] for k in(1,0)],t[0],t[1]); Y.dort('tas3',t[1],t[0],u[0],u[1]); Y.dort('tas2',P(7.5,-.4)[0],P(7.5,-.4)[1],u[1],u[0]); a2=(a+b)/2; m=f(a2,7.8); CARP.append([round(v,3) for v in(m[0],.2,m[2],1.3,1.4,.6,-(a2+pi/2))])
        Y.ham('havuz',[[cx,.3,cz],A(f(b,7.52))+[0,.3,0],A(f(a,7.52))+[0,.3,0]],[[0,1,0]]*3,[[0,0]]*3,[0,1,2])
    zemin('santiye',cx-9.6,cx+9.6,cz-7.3,cz+7.3,-.42,renk=(.4,.45,.35),yuru=False); Y.yer(); parca(cx,cz); Y.torna('tas3',[(1.1,-.4),(.9,.35),(1.2,.45),(1.25,.6),(.3,.62),(.22,1.5),(.65,1.62),(.68,1.72),(.15,1.75),(.1,2.3),(0,2.35)],20,cx,0,cz); NOK['fiskiye']=[cx,2.35,cz]
    orn('kamelya',88,KB,50,.3,1,dunya=True); [carp(88+math.sin(a)*2.3-.12,88+math.sin(a)*2.3+.12,0,2.6,50+math.cos(a)*2.3-.12,50+math.cos(a)*2.3+.12) for a in[pi/6+i*pi/3 for i in range(6)]]
    orn('piknik',51,KB,50,.4,1,dunya=True); carp(49.8,52.2,0,.9,48.8,51.2); orn('piknik',89,KB,76,1.2,1,dunya=True); carp(87.8,90.2,0,.9,74.8,77.2)
    for _ in range(44):
        for _ in range(30):
            x,z=r_(x0+1.5,x1-1.5),r_(z0+1.5,z1-1.5)
            if abs(x-cx)<2.6 or abs(z-61.3)<2.6 or ((x-cx)/1.25)**2+((z-cz)/.95)**2<126 or math.hypot(x-88,z-50)<4.5 or math.hypot(x-51,z-50)<3 or math.hypot(x-89,z-76)<3: continue
            if all(math.hypot(x-a,z-b)>3.6 for a,b in AG): AG.append((x,z)); agac_koy(x,z,KB,sec(['cinar1','cinar2','cinar3','erguvan1','erguvan2']),r_(.85,1.25)); break
    for _ in range(70): x,z=r_(x0+.6,x1-.6),r_(z0+.6,z1-.6); (orn('cali',x,KB-.05,z,r_(0,6),r_(.7,1.3),dunya=True) if ((x-cx)/1.25)**2+((z-cz)/.95)**2>121 and abs(x-cx)>1.8 and abs(z-61.3)>1.8 else 0)
    for a in(.5,1.2,2.0,2.7,3.7,4.4,5.2,5.9): p=f(a,9.4); orn('oturak',p[0],KB+.02,p[2],pi/2-a+pi,1,dunya=True); carp(p[0]-.7,p[0]+.7,0,.7,p[2]-.3,p[2]+.3)
    for a in(0.1,1.6,3.2,4.75): p=f(a,10.3); lamba_dik(p[0],p[2],KB,0,'lamba_c')
AG=[]
def agac_koy(x,z,y,ad,s): orn(ad,x,y,z,r_(0,6),s,(r_(.88,1.08),)*2+(r_(.85,1.05),),dunya=True); carp(x-.16*s,x+.16*s,y-1,y+3,z-.16*s,z+.16*s)
def lamba_dik(x,z,y,a=0,ad='lamba_c'):
    orn(ad,x,y,z,a,1,dunya=True); carp(x-.14,x+.14,y-1,y+5,z-.14,z+.14)
    for s in((-1,1) if ad=='lamba_c' else (1,)): lamba(x+s*.95*math.cos(a),y+4.8,z-s*.95*math.sin(a),'s',True)
park(*BX[3],*BZ[0])
# A5, B1, B5, C5 mahalleleri
cevre(*BX[4],*BZ[0],KAR,(3,5),G='karma',K='dukkan',D=None,Bt='karma'); cevre(*BX[0],*BZ[1],KAR,(3,5),G='dukkan',K='karma',D='karma',Bt=None); cevre(*BX[4],*BZ[1],KLA+APA,(3,5),G='dukkan',K='karma',D=None,Bt='karma'); cevre(*BX[4],*BZ[2],APA+['ahsap'],(2,4),G='karma',K='daire',D=None)
# B2: oyuncunun dukkani bu adada
DX=(-59,-50); DZ=16.5
def ozel(a,b): return False
cevre(-98.4,DX[0],-31.5,16.5,['klasik','klasik','apartman','tugla'],(3,4),G='dukkan',K='karma',Bt='karma',D=None)
cevre(DX[1],-41.6,4.5,16.5,['klasik'],(3,3),G='dukkan',K=None,D='daire',Bt=None,dG=12)
cevre(-59,-41.6,-31.5,4.5,['apartman','klasik'],(3,4),G=None,K='karma',D='karma',Bt=None)
def oyuncu_dukkani():
    st=stil_sec('klasik'); st.update(duvar='tugla1',renk=(1,.95,.9),alt='granit',altr=(.5,.5,.5),kol=['pen_b'],pr=(.05,.07,.06),oyuk=1); x0,x1=DX; d=11.6; bina(x0,x1,DZ-12,DZ,2,'klasik',{'G':'yok','K':'arka'},{},hz=4.0,cati='duz',ayar=st); y=KB
    parca(x0+4,DZ-2); L=Y.cephe((x0,DZ),(x1,DZ),y); w=x1-x0
    # ust katlar
    for f in range(2):
        Y.T[1]=y+4.0+f*3.1
        for j in range(3): m=(j+.5)*3; sira('tugla1',j*3,j*3+3,0,3.1,delik('pen_b',m),(1,.95,.9)); tak('pen_b',m,0,(.05,.07,.06)); orn('demir',m,.02,0); orn('kornis',(j+1)*3,-.1,.01,0,(1,1,1.6),(.95,.88,.74))
    Y.T[1]=y+4.0+6.2; [orn('tac',(j+1)*3,-.35,0,0,1,(.95,.88,.74)) for j in range(3)]; Y.T[1]=y
    c0=(.03,.045,.042); yk=3.2; [Y.kutu('boya',s,yk/2,.02,.36,yk,.2,c0,.02) for s in(.18,w-.18)]; Y.kutu('boya',w/2,3.6,.05,w,.8,.24,c0,.02); Y.kutu('metal',w/2,3.62,.26,7.2,.94,.16,(.07,.1,.09),.03); Y.dort('tabela_i',[.95,3.19,.345],[w-.95,3.19,.345],[w-.95,4.05,.345],[.95,4.05,.345],uv=UV['tab0'])
    kx=4.5; 
    for l,r in((.36,kx-.85),(kx+.85,w-.36)): Y.kutu('boya',(l+r)/2,.2,-.1,r-l,.4,.16,c0,.01); Y.kutu('cam',(l+r)/2,(yk+.4)/2,-.1,r-l,yk-.4,.012); [Y.kutu('metal',l+(r-l)*i/2,yk/2+.2,-.1,.06,yk-.4,.1,(.1,.11,.11)) for i in range(3)]; Y.kutu('metal',(l+r)/2,yk-.05,-.1,r-l,.1,.1,(.1,.11,.11)); carp(x0+l,x0+r,0,3,DZ-.2,DZ)
    [Y.kutu('metal',kx+s*.88,yk/2,-.1,.08,yk,.12,(.1,.11,.11)) for s in(-1,1)]; Y.kutu('metal',kx,2.75,-.1,1.7,.08,.12,(.1,.11,.11)); Y.kutu('cam',kx,3.0,-.1,1.7,.42,.012); [Y.kutu('cam',kx+s*1.22,1.35,.02,.8,2.6,.012) for s in()]
    Y.par='i'+Y.par[1:]; g=-d; T=3.45; dv=(.86,.88,.85); Y.dort('parke',[.1,.012,0],[w-.1,.012,0],[w-.1,.012,g],[.1,.012,g]); Y.dort('siva2',[.1,T,g],[w-.1,T,g],[w-.1,T,0],[.1,T,0],renk=(.95,.95,.93)); Y.dort('tugla4',[.1,0,g],[w-.1,0,g],[w-.1,T,g],[.1,T,g]); Y.dort('siva2',[.1,0,0],[.1,0,g],[.1,T,g],[.1,T,0],renk=(.36,.52,.5)); Y.dort('siva2',[w-.1,0,g],[w-.1,0,0],[w-.1,T,0],[w-.1,T,g],renk=dv)
    for z in(-1.6,-5,-8.6): 
        for x in(2.4,6.6): orn('florasan',x,T-.05,z,0,(1.5,1,1.5)); Y.kutu('isik',x,T-.07,z,1.4,.02,.5,(1,.96,.88)); 
        lamba(4.5,T-.7,z,'i')
    # vitrin masalari, tezgah, atolye
    for k,(l,r) in enumerate(((.5,3.5),(5.5,8.5))):
        Y.kutu('ahsap_b',(l+r)/2,.62,-.75,r-l,.06,.75,pah=.012); [Y.kutu('metal',x,.31,-.75,.05,.6,.6,(.05,.05,.05)) for x in(l+.1,(l+r)/2,r-.1)]; [NOK['vitrin'].append([round(float(v),3) for v in(*Y.dun([l+.5+i*1.0,.65,-.75]),0)]) for i in range(3)]
    carp(x0+.4,x0+3.6,0,1,DZ-1.15,DZ-.3); carp(x0+5.4,x0+8.6,0,1,DZ-1.15,DZ-.3)
    orn('masa',2.6,0,g+1.0,0,1.15); orn('lamba_m',1.5,.86,g+.9,.6,.8); orn('tornavida',2.2,.86,g+1.3,.4,1); orn('laptop',3.6,.86,g+.9,-.3,1); orn('cantam',4.9,0,g+.55,.2,1); orn('dolap',6.1,0,g+.6,0,1); orn('tabure',2.7,0,g+2.0,0,1); carp(x0+1.5,x0+3.8,0,1,DZ+g+.5,DZ+g+1.5); carp(x0+5.4,x0+6.9,0,1.2,DZ+g+.2,DZ+g+1.0)
    for i in range(3): orn('raf2',w-.55,0,-3.2-i*2.45,-pi/2,(1,1,.9)); 
    carp(x1-1.0,x1,0,2.4,DZ-9.6,DZ-1.9)
    for i in range(3):
        for q in range(2): NOK['stok'].append([round(float(v),3) for v in(*Y.dun([w-.6,[.46,1.19][q] if 1 else 0,-2.7-i*2.45]),-pi/2)])
    for _ in range(7): orn(sec(['koli','kutu_p','teyp','koli','bavul']),w-.55+r_(-.05,.05),1.93,-2.3-r_(0,6.9),-pi/2+r_(-.2,.2),.62)
    Y.kutu('ahsap_b',2.4,.52,-4.4,2.6,1.04,.7,pah=.02); Y.kutu('tas3',2.4,1.06,-4.4,2.75,.05,.82,(.5,.5,.5),.01); orn('yazarkasa',1.5,1.08,-4.4,0,.6); orn('kol',2.6,1.09,-4.35,.4,.8); orn('kasa2',3.3,1.08,-4.4,.2,.6); carp(x0+1.0,x0+3.8,0,1.1,DZ-4.8,DZ-4.0)
    orn('koltuk',.62,0,-6.9,pi/2,1.1); carp(x0+.1,x0+1.1,0,.8,DZ-7.8,DZ-6.0); orn('bitki1',.6,0,-2.2,0,1); orn('bitki2',.6,0,-8.5,0,1); orn('tv',7.4,.0,g+.5,0,1); 
    for i,q in enumerate((0,2,1)): u=UV[f'afis{q}']; l=[1.2,3.1,6.6][i]; Y.dort('tabela',[l,1.5,g+.012],[l+.9,1.5,g+.012],[l+.9,2.85,g+.012],[l,2.85,g+.012],uv=u)
    Y.kutu('isik',4.5,3.1,g+.03,3.4,.03,.03,(.1,.9,.75)); Y.kutu('isik',.13,2.7,-5.4,.03,.03,9,(1,.55,.15)); Y.yer()
    carp(x0,x0+.12,-1,14,DZ-12,DZ); carp(x1-.12,x1,-1,14,DZ-12,DZ); carp(x0,x1,-1,14,DZ-12.3,DZ+g+.02); carp(x0,x1,3.4,14,DZ-12,DZ); NOK.update(dukkan=[(x0+x1)/2,KB,DZ+1.6],atolye=[x0+2.7,KB,DZ+g+2.1],tezgah=[x0+2.4,KB,DZ-3.6],kasa=[x0+2.4,KB,DZ-5.4],icerde=[x0,x1,DZ-12,DZ],musteri=[x0+3.2,KB,DZ-3.1]); ORT.append((x0,x1,DZ-12,DZ,.42))
oyuncu_dukkani()
# B3: meydan
def meydan():
    x0,x1=BX[2]; z0,z1=-12,16.5; zemin('meydan',x0,x1,z0,z1,KB); 
    for a in((x0+2,x1-2,z1-2.2,z1-1.5),(x0+2,x1-2,z0+3,z0+3.7),(x0+2,x0+2.7,z0+3.7,z1-2.2),(x1-2.7,x1-2,z0+3.7,z1-2.2)): zemin('set',*a,KB+.008,yuru=False)
    Y.yer(); parca(0,2); [Y.kutu('tas3',0,KB+.12+i*.22,2,5-i*1.1,.24,5-i*1.1,pah=.03) for i in range(3)]; Y.kutu('tas1',0,1.9,2,1.9,2.4,2.4,pah=.05); Y.kutu('tas3',0,3.2,2,2.3,.25,2.8,pah=.05); Y.dort('tabela',[-.6,1.5,3.21],[.6,1.5,3.21],[.6,1.8,3.21],[-.6,1.8,3.21],uv=UV['sokak0']); carp(-2.5,2.5,-1,6,-.5,4.5)
    orn('heykel',0,3.32,2,0,9.5,(.32,.24,.14),dunya=True)
    # saat kulesi
    parca(-18,-2); Y.yer(-18,KB,-2); Y.kutu('tas2',0,.5,0,4.2,1,4.2,pah=.05); Y.kutu('tas1',0,5.5,0,3.0,9.2,3.0,pah=.06); [Y.kutu('tas3',0,y,0,3.4,.3,3.4,pah=.05) for y in(1.1,6.2,10.1,13.4)]; Y.kutu('tas1',0,11.75,0,2.8,3.1,2.8,(1,.95,.88),.05)
    for a in range(4): Y.yer(-18,KB,-2,a*pi/2); Y.dort('tabela_i',[-1.15,10.6,1.43],[1.15,10.6,1.43],[1.15,12.9,1.43],[-1.15,12.9,1.43],uv=UV['saat']); Y.kutu('boya',.0,12.0,1.45,.09,.6,.03,(.05,.04,.03)); Y.kutu('boya',.28,11.75,1.45,.62,.07,.03,(.05,.04,.03)); Y.kutu('boya',0,3.2,1.5,.9,2.6,.06,(.04,.05,.05)); [Y.kutu('tas3',s*.62,3.2,1.5,.2,2.9,.14,pah=.02) for s in(-1,1)]; [Y.kutu('tas3',s*1.05,14.5,1.05,.35,2.0,.35,pah=.03) for s in(1,)]
    Y.yer(-18,KB,-2); Y.kutu('tas3',0,15.6,0,2.9,.25,2.9,pah=.05); Y.torna('kursun',[(1.5,15.7),(1.25,16.6),(.5,17.3),(.18,17.9),(.1,18.9),(0,19.6)],24); Y.torna('metal',[(0,13.6),(.5,13.6),(.42,14.0),(.25,14.5),(0,14.6)],16,renk=(.6,.42,.12)); carp(-20.1,-15.9,-1,15,-4.1,.1); YUK.append((-19.5,-16.5,-3.5,-.5,16))
    # havuz
    Y.yer(16,KB,2); parca(16,2); Y.torna('tas3',[(4.2,0),(4.2,.2),(3.9,.22),(3.9,.55),(4.0,.62),(3.5,.62),(3.45,.05)],40); Y.torna('mozaik',[(3.5,.05),(0,.05)],32); Y.torna('havuz',[(3.5,.42),(0,.42)],32); Y.torna('tas3',[(.7,0),(.5,.5),(.3,.7),(.28,1.3),(1.2,1.55),(1.25,1.68),(.25,1.6),(.2,2.2),(.6,2.35),(.62,2.45),(.1,2.45),(.08,2.8),(0,2.85)],24); carp(12.6,19.4,-1,.7,-1.4,5.4); carp(15.2,16.8,-1,3,1.2,2.8); NOK['fiskiye2']=[16,KB+2.85,2]; Y.yer()
    for x,z in((-24,12),(-12,12.5),(10,13),(24,12.5),(-25,2),(25,-4),(25,5),(-8,-7),(8,-7)): parca(x,z); Y.yer(x,KB,z); Y.torna('tas3',[(1.15,0),(1.15,.42),(.95,.46),(.9,.3)],20); Y.torna('toprak',[(.95,.32),(0,.36)],16); agac_koy(x,z,KB+.3,sec(['cinar1','cinar3','erguvan2','erguvan1']),r_(1,1.2)); carp(x-1,x+1,0,.6,z-1,z+1)
    Y.yer()
    for x,z,a in((-5,9,0),(5,9,0),(-6,-3,.8),(7,-3,-.8),(-22,8,1.57),(22,9,-1.57)): orn('oturak',x,KB,z,a,1,dunya=True); carp(x-.9,x+.9,0,.8,z-.5,z+.5)
    for x,z in((-10,6),(10,7.5),(-10,-9),(20,-9),(-27,-9),(27,15)): lamba_dik(x,z,KB)
    for i in range(6): x,z=-6+i*2.7-8,-9.3+(i%2)*2.2; orn('semsiye',x,KB,z,r_(0,1),1,sec([(.6,.12,.08),(.1,.3,.2),(.75,.65,.45)]),dunya=True) if i%2==0 else 0; orn('cafemasa',x+.2,KB,z+.2,r_(0,6),1,dunya=True); [orn('cafesandalye',x+.2+math.sin(a)*.75,KB,z+.2+math.cos(a)*.75,a+pi+r_(-.3,.3),1,dunya=True) for a in(0.3,2.3,4.4)]; carp(x-.3,x+.7,0,.8,z-.3,z+.7)
    orn('bufe1',22.5,KB,-8.2,-.5,1,dunya=True); carp(21,24,0,3,-9.6,-6.9); lamba(22,2.3,-7,'k',True); orn('silindir',-3.5,KB,14,.4,1,dunya=True); carp(-4.2,-2.8,0,3,13.3,14.7); orn('bayrak',5.5,KB,-1,0,1,dunya=True); orn('kahve',-13.5,KB,3.5,.6,1,dunya=True); carp(-14.6,-12.4,0,1.5,2.7,4.3)
    for i,(a,b) in enumerate(bol(x0,x1,(12,15))):
        k=rn.randint(3,4); y={'G':'cadde','K':'arka'}; 
        for q,e in(('B',a==x0),('D',b==x1)): 
            if e: y[q]='cadde'
        bina(a,b,-22,-12,k,sec(['klasik','klasik','modern']),y,{'G':zemin_kat(b-a,'dukkan')}); y={'K':'cadde','G':'arka'}
        for q,e in(('B',a==x0),('D',b==x1)): 
            if e: y[q]='cadde'
        bina(a,b,-31.5,-22,k-1,sec(['klasik','apartman']),y,{'K':zemin_kat(b-a,'karma')})
meydan()
# B4: modern bolge
bina(41.6,56.6,2.5,16.5,8,'ofis',{'G':'cadde','B':'cadde','D':'cadde','K':'cadde'},{'G':[('d',21),'k',('d',19)],'B':[('d',20),'p',('d',22)]},cati='duz'); cevre(56.6,98.4,-31.5,16.5,['modern','modern','apartman'],(4,6),G='dukkan',K='karma',Bt=None); cevre(41.6,56.6,-31.5,2.5,['modern','apartman'],(3,5),G=None,K='karma',D=None,Bt='karma')
# C1: sanayi
for a,b in((-150,-134),(-134,-122),(-122,-111.6)): bina(a,b,-57,-44.5,rn.randint(1,2),'tugla',{'G':'cadde','K':'arka',**({'D':'cadde'} if b==-111.6 else {})},{'G':zemin_kat(b-a,'sanayi')},hz=4.2,cati='duz')
bina(-128,-111.6,-90.2,-76,2,'tugla',{'K':'cadde','D':'cadde','G':'arka','B':'arka'},{'K':zemin_kat(16,'sanayi'),'D':zemin_kat(14,'sanayi')},hz=4.2); bina(-150,-137,-90.2,-62,1,'tugla',{'D':'cadde','K':'cadde'},{'D':zemin_kat(28,'sanayi')},hz=4.4); Y.yer()
for i in range(16):
    x,z=r_(-133,-114),r_(-73,-60); ad=sec(['sandik','kasa3','fici','lastik','tup','cimento','elarabasi','kutu_p']); orn(ad,x,H(z)+KB,z,r_(0,6),1,dunya=True); carp(x-.4,x+.4,H(z)-1,H(z)+1,z-.4,z+.4)
orn('baca',-131,H(-70),-70,0,2,dunya=True) if 0 else None
# C2: merdivenli sokak, ahsap evler
AHS=['ahsap','ahsap','ahsap','klasik']; cevre(-98.4,-72.6,-90.2,-44.5,AHS,(2,3),G='karma',K='daire',D='daire',Bt='daire',dG=10,dK=9,dY=9); cevre(-67.4,-41.6,-90.2,-44.5,AHS,(2,3),G='karma',K='daire',Bt='daire',D='daire',dG=10,dK=9,dY=9)
def merdiven():
    z=-44.5; y=H(z)+KB; hed=H(-90.2)+KB; n=5; kol=(hed-y)/n; bas=8; r=kol/bas; dz=.34; sah=(45.7-n*bas*dz)/n; YS=[]
    for f in range(n):
        q=sah*(.5 if f==0 else 1); parca(-70,z-q/2); Y.yer(); P=[[-72.6,y,z],[-67.4,y,z],[-67.4,y,z-q],[-72.6,y,z-q]]; Y.dort('arnavut',*P); YURU.dort('y',*P); z-=q; z0=z
        for i in range(bas): Y.kutu('granit',-70,y+r/2-.2,z-dz/2,5.2,r+.4,dz+.03,(.95,.93,.9),.012,yuz='on ust'); y+=r; z-=dz
        YURU.dort('y',[-72.6,y-kol,z0+.12],[-67.4,y-kol,z0+.12],[-67.4,y,z],[-72.6,y,z]); Y.boru('metal',[[-70,y-kol+.9,z0+.2],[-70,y+.9,z-.2]],.03,8,(.06,.06,.06)); [Y.boru('metal',[[-70,y-kol+kol*t,z0-t*(z0-z)],[-70,y-kol+kol*t+.95,z0-t*(z0-z)]],.022,6,(.06,.06,.06)) for t in(.0,.5,1)]
        for s in(-1,1): orn('saksi3',-70+s*2.1,y,z-.9,pi/2,(.8,1,.8),dunya=True); orn('cali',-70+s*2.1,y+.75,z-.9,r_(0,6),.9,dunya=True); carp(-70+s*2.1-.35,-70+s*2.1+.35,y-1,y+1.2,z-1.4,z-.4)
        lamba_dik(-72.2 if f%2 else -67.8,z-.25,y,0 if f%2 else pi,'lamba_t')
    P=[[-72.6,y,z],[-67.4,y,z],[-67.4,y,-90.2],[-72.6,y,-90.2]]; Y.yer(); Y.dort('arnavut',*P); YURU.dort('y',*P)
merdiven()
# C3: cami
def cami():
    yC=H(-64)+KB; x0,x1=BX[2]; z0,z1=-84.5,-51; zemin('tas3',x0+.6,x1-.6,z0,z1,0,yf=lambda z:yC,renk=(.95,.93,.9)); 
    # istinat duvarlari ve merdiven
    for x in(x0+.3,x1-.3):
        for a,b in zip(*(lambda L:(L,L[1:]))(dilim(z0,z1,4))): Y.yer(); m=(a+b)/2; parca(x,m); lo,hi=min(H(a),H(b),yC)-.4,max(H(a)+KB,H(b)+KB,yC)+.95; Y.kutu('tas2',x,(lo+hi)/2,m,.6,hi-lo,b-a); Y.kutu('tas3',x,hi+.05,m,.75,.12,b-a+.02,pah=.02); carp(x-.3,x+.3,lo,hi+1,a,b)
    for a,b in((x0,-4),(4,x1)): Y.yer(); parca((a+b)/2,z1); lo,hi=H(z1)-.4,yC+.95; Y.kutu('tas2',(a+b)/2,(lo+hi)/2,z1,b-a,hi-lo,.6); Y.kutu('tas3',(a+b)/2,hi+.05,z1,b-a,.12,.75,pah=.02); carp(a,b,lo,hi+1,z1-.3,z1+.3)
    Y.yer(); parca(0,z0); lo,hi=yC-.4,H(z0)+KB+.95; Y.kutu('tas2',0,(lo+hi)/2,z0,x1-x0,hi-lo,.6); Y.kutu('tas3',0,hi+.05,z0,x1-x0,.12,.75,pah=.02); carp(x0,x1,lo,hi+1,z0-.3,z0+.3); zemin('arnavut',x0,x1,-90.2,z0,KB); [zemin('arnavut',a,b,z1,-44.5,KB) for a,b in((x0,-4),(4,x1))]
    n=16; yb=H(-44.5)+KB; r=(yC-yb)/n; dz=(z1-.3+44.5)/-n; parca(0,-47); [Y.kutu('tas3',0,yb+r*i+r/2-.2,-44.5-dz*(i+.5),8,r+.4,dz+.03,pah=.012,yuz='on ust') for i in range(n)]; YURU.dort('y',[-4,yb,-44.4],[4,yb,-44.4],[4,yC,z1-.3],[-4,yC,z1-.3]); [Y.boru('metal',[[s*3.8,yb+.95,-44.7],[s*3.8,yC+.95,z1]],.035,8,(.06,.06,.06)) for s in(-1,1)]
    # govde
    cz=-72; Y.yer(0,yC,cz); parca(0,cz); W=9; T='tas1'; c=(1,.97,.92); [Y.kutu(T,0,3.7,0,2*W,7.4,2*W,c,.08)]; Y.kutu('tas3',0,.3,0,2*W+.5,.6,2*W+.5,pah=.05); [Y.kutu('tas3',0,y,0,2*W+.5,.3,2*W+.5,pah=.06) for y in(3.9,7.5)]
    for sx in(-1,1):
        for sz in(-1,1): Y.torna(T,[(2.3,7.6),(2.3,8.6),(2.45,8.65),(2.45,8.85)],8,sx*6.4,0,sz*6.4,c,pi/8,pi/8+2*pi); Y.torna('kursun',[(2.35*math.cos(t),8.85+1.9*math.sin(t)) for t in np.linspace(0,pi/2,9)],20,sx*6.4,0,sz*6.4); Y.torna('metal',[(0,10.7),(.1,10.8),(.03,11),(.07,11.1),(0,11.6)],8,sx*6.4,0,sz*6.4,(.85,.62,.15))
    for a in range(4): Y.yer(0,yC,cz,a*pi/2); Y.torna('kursun',[(4.6*math.cos(t),7.65+3.3*math.sin(t)) for t in np.linspace(0,pi/2,9)],24,0,0,4.6)
    Y.yer(0,yC,cz); R=6.4; Y.torna(T,[(R+.3,7.6),(R+.3,9.4),(R,9.5),(R,12.2),(R+.35,12.3),(R+.35,12.6)],32,renk=c); Y.torna('kursun',[((R+.2)*math.cos(t),12.6+5.0*math.sin(t)) for t in np.linspace(0,pi/2,17)],48); Y.torna('metal',[(.05,17.5),(.32,17.8),(.08,18.2),(.24,18.5),(.05,18.8),(.14,19),(0,20.2)],12,renk=(.85,.62,.15))
    for i in range(20): a=2*pi*i/20; Y.yer(0,yC,cz,a); Y.dort('cam_ev',[-.42,9.9,R+.03],[.42,9.9,R+.03],[.42,11.7,R+.03],[-.42,11.7,R+.03],uv=(0,0,1,1)); Y.kutu(T,1.0,11,R+.05,.3,2.9,.4,c,.03)
    for a in range(4):
        Y.yer(0,yC,cz,a*pi/2)
        for x in(-6.3,-2.1,2.1,6.3):
            for y0,h in((1.2,1.9),(4.6,1.8)):
                if a==0 and y0<2: continue
                Y.kutu('tas3',x,y0+h/2,W+.04,1.5,h+.5,.16,pah=.03); Y.dort('cam_ev',[x-.5,y0,W+.13],[x+.5,y0,W+.13],[x+.5,y0+h,W+.13],[x-.5,y0+h,W+.13],uv=(0,0,1,1))
    # son cemaat yeri: revak
    Y.yer(0,yC,cz+W); 
    for i in range(6): Y.torna('tas3',[(.36,0),(.36,.25),(.24,.35),(.22,3.0),(.38,3.3),(.38,3.45)],14,-8.5+i*3.4,0,3.4); carp(-8.5+i*3.4-.3,-8.5+i*3.4+.3,yC-1,yC+3,cz+W+3.1,cz+W+3.7)
    for i in range(5):
        x=-6.8+i*3.4; m=12
        for q in range(m): a0,a1=pi*q/m,pi*(q+1)/m; P=lambda a,z:[x-math.cos(a)*1.45,3.45+math.sin(a)*1.25,z]; Y.dort('tas3' if q%2 else 'tugla1',P(a0,3.62),P(a1,3.62),[x-math.cos(a1)*1.7,5.1,3.62],[x-math.cos(a0)*1.7,5.1,3.62],renk=(.95,.92,.88)); Y.dort(T,P(a1,3.62),P(a0,3.62),P(a0,3.15),P(a1,3.15),renk=c)
        Y.torna('kursun',[(1.65*math.cos(t),5.2+1.25*math.sin(t)) for t in np.linspace(0,pi/2,7)],18,x,0,1.75)
    Y.kutu(T,0,5.12,1.8,17.8,.2,3.9,c,.03); Y.kutu('ahsap_b',0,1.7,.06,2.2,3.4,.12,(.5,.3,.18),.03); Y.kutu('tas3',0,1.9,.03,3.0,4.0,.1,pah=.03); Y.kutu('tas3',0,.08,2,18.4,.16,4.2,pah=.03)
    # minare
    mx=11; Y.yer(mx,yC,cz+7); parca(mx,cz+7); Y.kutu(T,0,2.6,0,2.6,5.2,2.6,c,.06); Y.torna(T,[(1.45,5.2),(.95,7),(.95,19.4),(1.1,19.7),(1.35,20.0),(1.6,20.4),(1.6,21.4),(1.52,21.4),(1.52,20.5),(.82,20.5),(.8,26),(.95,26.2),(.95,26.4)],16,renk=c); Y.torna('kursun',[(.98,26.4),(.5,29),(0,31.6)],16); Y.torna('metal',[(.03,31.4),(.16,31.7),(.05,32),(0,33.2)],10,renk=(.85,.62,.15)); lamba(0,22,0,'m')
    carp(-9.2,9.2,yC-2,yC+9,cz-9.2,cz+9.2); carp(mx-1.3,mx+1.3,yC-2,yC+9,cz+5.7,cz+8.3); YUK.append((-9,9,cz-9,cz+9,yC+9)); YUK.append((-6,6,cz-6,cz+6,yC+15)); KAP.append([-9,9,yC-1,yC+7.5,cz-9,cz+9]); Y.yer()
    orn('sadirvan',-15.5,yC,-60,0,1,dunya=True); carp(-17.9,-13.1,yC-1,yC+3,-62.4,-57.6)
    for x,z in((-24,-55),(-26,-66),(-25,-77),(25,-55),(26,-70),(24,-80),(-20,-81),(17,-82)): agac_koy(x,z,yC,'servi' if rn.random()<.7 else 'cinar3',r_(1,1.35)); parca(x,z); Y.yer(x,yC,z); Y.torna('tas3',[(.8,0),(.8,.2),(.65,.22)],14); Y.torna('toprak',[(.7,.16),(0,.18)],10)
    Y.yer(); [(orn('oturak',x,yC,z,a,1,dunya=True),carp(x-.9,x+.9,yC-1,yC+.8,z-.5,z+.5)) for x,z,a in((-9,-54,0),(18,-58,-1.2),(-21,-70,1.57))]; [lamba_dik(x,z,yC) for x,z in((-6,-53),(6,-53),(-20,-64),(20,-64),(15,-78))]
cami()
# C4: santiye + apartmanlar
cevre(74,98.4,-90.2,-44.5,APA+['modern'],(3,4),G='karma',K='karma',D='karma',Bt=None)
def santiye():
    x0,x1,z0,z1=41.6,74,-90.2,-44.5; Y.yer(); bx0,bx1,bz0,bz1=52,68,-80,-60; y=H(-62)+KB+.4
    for f in range(5):
        parca(60,-70); Y.kutu('beton',60,y+f*3.2,-70,bx1-bx0,.28,bz1-bz0,(.9,.9,.9)); 
        if f<4: [Y.kutu('beton',x,y+f*3.2+1.6,z,.45,3,.45,(.85,.85,.85)) for x in(52.5,57.5,62.5,67.5) for z in(-79.5,-73,-66.5,-60.5)]
        else: [Y.boru('pasli',[[x+a*.12,y+f*3.2,z+b*.12],[x+a*.12,y+f*3.2+1.1,z+b*.12]],.012,3) for x in(52.5,57.5,62.5,67.5) for z in(-79.5,-73,-66.5,-60.5) for a in(-1,1) for b in(-1,1)]
        if f<2: Y.kutu('tugla1',60,y+f*3.2+1.5,-79.6,15,2.8,.2); Y.kutu('tugla1',67.8,y+f*3.2+.9,-70,.2,1.6,18)
    [Y.boru('metal',[[x,H(z)-.2,-58.8],[x,y+13,-58.8]],.03,5,(.6,.55,.3)) for x in np.arange(52,68.1,2) for z in(-58.8,)]; [Y.boru('metal',[[52,y+q*2-1,-58.8],[68,y+q*2-1,-58.8]],.025,5,(.6,.55,.3)) for q in range(7)]; [Y.kutu('ahsap_b',60,y+q*3.2+.2,-59.2,16,.05,.8) for q in range(4)]
    carp(bx0,bx1,-1,y+16,bz0,bz1); YUK.append((bx0,bx1,bz0,bz1,y+12)); KAP.append([53,67,y-1,y+12.6,-79.4,-79.2])
    orn('vinc',47,H(-74),-74,-.6,1,dunya=True); carp(45,49,-1,30,-76,-72)
    def cit(p,q,n):
        L=math.dist(p,q); m=round(L/3); 
        for i in range(m): t=(i+.5)/m; x,z=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t; a=math.atan2(-(q[1]-p[1]),q[0]-p[0]); orn('cit',x,min(H(z),H(z))+KB-.05,z,a,(L/m/3,1,1),dunya=True); carp(x-1.5 if abs(q[0]-p[0])>1 else x-.1,x+1.5 if abs(q[0]-p[0])>1 else x+.1,H(z)-1,H(z)+3,z-.1 if abs(q[0]-p[0])>1 else z-1.5,z+.1 if abs(q[0]-p[0])>1 else z+1.5)
    cit((x0+.3,z1-.3),(x1,z1-.3),0); cit((x0+.3,z0+.3),(x0+.3,z1-.3),0); cit((x1,z0+.3),(x0+.3,z0+.3),0)
    for ad,x,z,a in(('cimento',55,-52,.2),('cimento',55.6,-52.2,.5),('cimento',55.3,-51.6,1),('sandik',62,-50,.3),('elarabasi',58,-49,1),('merdiven',64,-55,0),('konteyner',68,-49,.1),('bariyer',50,-49,.2),('fici',48,-55,0)): orn(ad,x,H(z)+KB,z,a,1,dunya=True)
    parca(60,-52); Y.yer(); [Y.boru('pasli',[[57+i*.09,H(-55)+.25+(i%3)*.05,-56.5],[57+i*.09,H(-52)+.25+(i%3)*.05,-51]],.02,4) for i in range(16)]
santiye()
# D sirasi ve kapanis binalari
for a,b in bol(-150,150,(12,18)): bina(a,b,-116,-103.8,rn.randint(3,5),sec(KAR+['klasik']),{'G':'cadde'},{'G':zemin_kat(b-a,'karma')})
for s in(-1,1):
    x0,x1=(-162,-150) if s<0 else (150,162); k='D' if s<0 else 'B'
    for a,b in bol(-116,99,(11,16)):
        yol=any(a<z<b or abs((a+b)/2-z)<9 for z in ZS); bina(x0,x1,a,b,rn.randint(3,5),sec(['apartman','klasik','modern','tugla']),{k:'cadde' if yol else 'arka','G':'arka' if b>95 else 'sagir'},{k:zemin_kat(b-a,'karma')} if yol else {})
    for z,h in zip(ZS,ZY): Y.yer(); [orn('bariyer',s*147.6,0,z+q,pi/2,1.15,dunya=True) for q in np.arange(-h+1,h,1.9)]; carp(*sorted((s*147,s*148)),0,4,z-h-4,z+h+4); [orn('koni',s*145.8,0,z+q,0,1,dunya=True) for q in(-2.5,0,2.5)]
# --- sahil
Y.yer(); [(parca(x,110),Y.kutu('tas2',x,-1.1,110.3,50,2.2,.6),Y.kutu('tas3',x,KB-.02,110.25,50,.3,.9,pah=.03)) for x in range(-125,150,50)]
for x in np.arange(-147,148,4.2):
    if abs(x)>4.6: orn('babatas',x,KB,109.7,0,.85,dunya=True)
for i,x in enumerate(np.arange(-142,143,9.5)):
    if abs(x)<8: continue
    agac_koy(x,100.6,KB,sec(['cinar1','cinar2','erguvan1']),r_(.95,1.15)); parca(x,100); Y.yer(x,KB,100.6); Y.kutu('granit',0,.05,0,1.8,.12,1.8,pah=.02); Y.torna('toprak',[(.75,.12),(0,.125)],12); Y.yer()
    if i%2==0: lamba_dik(x+4.7,106.6,KB)
    else: orn('oturak',x+4.7,KB,107.2,0,1,dunya=True); carp(x+3.8,x+5.6,0,.8,106.8,107.6)
    if i%5==2: orn('cop',x+2.4,KB,106,.2,.8,dunya=True); orn('simit',x+4.7,KB+.4,109.35,0,.9,dunya=True)
for x,ad,a in((-60,'bufe2',pi),(44,'bufe3',pi),(-118,'bufe1',pi)): orn(ad,x,KB,102.6,a,1,dunya=True); carp(x-1.5,x+1.5,0,3,101.4,103.8); lamba(x,2.4,101.6,'k',True); [(orn('semsiye',x+3+q*2.6,KB,103.4,0,1,sec([(.6,.12,.08),(.1,.3,.2),(.75,.65,.45)]),dunya=True),orn('cafemasa',x+3+q*2.6,KB,103.9,0,1,dunya=True),orn('cafesandalye',x+3+q*2.6,KB,104.7,pi,1,dunya=True),orn('cafesandalye',x+3.8+q*2.6,KB,103.8,-pi/2,1,dunya=True),carp(x+2.6+q*2.6,x+3.4+q*2.6,0,.8,103.4,104.3)) for q in range(2)]
# iskele
zemin('deste',-4,4,110,138,KB+.02); Y.yer(); [parca(0,z) or Y.boru('ahsap_b',[[s*3.8,-3,z],[s*3.8,1.0,z]],.16,10,(.6,.55,.5)) for z in np.arange(111,138.1,4.4) for s in(-1,1)]; [parca(0,z) or Y.kutu('ahsap_b',s*3.8,.98,z+2.2,.1,.1,4.4) for z in np.arange(111,136,4.4) for s in(-1,1) if not(s>0 and 119<z<131)]; Y.kutu('ahsap_b',0,-.15,124,8.2,.22,28,(.7,.65,.6)); 
[carp(s*3.9-.1,s*3.9+.1,-1,2,110,138) for s in(-1,1)]; carp(-4,4,-1,2,137.8,138); [lamba_dik(s*3.3,z,KB,0 if s<0 else pi,'lamba_t') for s,z in((-1,116),(1,126),(-1,135))]; orn('iskbaba',2.9,KB,120,0,.9,dunya=True); orn('iskbaba',2.9,KB,132,0,.9,dunya=True); orn('vapur',9.2,-.75,127,pi,1,dunya=True)
for x,z,a,ad in((-9,113,.1,'tekne'),(-14,112.6,.05,'kayik'),(-17,112.8,-.1,'kayik'),(-24,114,0,'tekne'),(30,112.6,1.6,'kayik'),(44,113.5,.1,'tekne'),(70,112.7,.0,'kayik'),(73,112.7,.1,'kayik'),(-70,113.6,.1,'tekne'),(-95,112.6,.2,'kayik')): orn(ad,x,-1.25 if ad=='kayik' else -1.45,z,a,1,sec([(1,1,1),(.7,.85,1),(1,.8,.7)]),dunya=True)
carp(-150,-4,-1,3,109.9,110.3); carp(4,150,-1,3,109.9,110.3)
# dalgakiran ve fener
parca(140,150)
for i in range(120): t=rn.random(); x,z=95+t*48+r_(-3,3),150+math.sin(t*2)*9+r_(-3,3); s=r_(1.2,3); Y.kutu('tas2',x,-1.2+r_(-.4,.9),z,s,s*.8,s*.9,(.62,.6,.56),.25,a=r_(0,3))
Y.yer(142,.6,158); Y.torna('tas2',[(3,-2),(3,.8),(0,.8)],16); Y.torna('boya',[(1.6,.8),(1.05,8.2)],24,renk=(.9,.9,.87)); Y.torna('boya',[(1.42,3),(1.24,5.4)],24,renk=(.65,.05,.04)); Y.torna('boya',[(1.5,8.2),(1.5,8.4),(.9,8.4)],24,renk=(.9,.9,.87)); Y.torna('isik_l',[(.55,8.4),(.6,9.5),(.0,9.5)],16,renk=(1,.8,.4)); Y.torna('boya',[(.95,9.5),(.5,10.2),(0,10.6)],20,renk=(.65,.05,.04)); Y.yer()
# --- ust gecit (cadde uzerinde, x=70)
def ustgecit(x):
    yk=6.9; Y.yer(); parca(x,28); m='metal'; c=(.12,.2,.22); Y.kutu('beton',x,yk-.12,28,2.6,.24,21.4,(.9,.9,.9)); P=[[x-1.3,yk,38.7],[x+1.3,yk,38.7],[x+1.3,yk,17.3],[x-1.3,yk,17.3]]; YURU.dort('y',*P); [Y.kutu(m,x+s*1.3,yk-.3,28,.14,.6,21.4,c) for s in(-1,1)]
    for s in(-1,1):
        Y.boru(m,[[x+s*1.25,yk+1.05,17.3],[x+s*1.25,yk+1.05,38.7]],.035,6,c); [Y.boru(m,[[x+s*1.25,yk,z],[x+s*1.25,yk+1.05,z]],.02,5,c,False) for z in np.arange(17.4,38.8,.45)]; carp(x+s*1.3-.05,x+s*1.3+.05,yk,yk+2,17.3 if s>0 else 19.4 if 1 else 0,38.7 if s>0 else 36.6)
    Y.kutu(m,x,yk+2.95,28,3.2,.08,21.8,c); [Y.boru(m,[[x+s*1.25,yk+1,z],[x+s*1.25,yk+2.95,z]],.03,5,c) for s in(-1,1) for z in np.arange(17.4,38.8,5.3)]; [Y.kutu(m,x,(yk-.6)/2,z,.5,yk-.6,.5,c) for z in(18.4,37.6)]; [carp(x-.3,x+.3,-1,6,z-.3,z+.3) for z in(18.4,37.6)]
    Y.dort('tabela_i',[x-1.36,yk-.5,24],[x-1.36,yk-.5,32],[x-1.36,yk+.9 if 0 else yk+.35,32],[x-1.36,yk+.35,24],uv=UV['hat0']) if 0 else None
    for z in(18.3,37.7):   # merdivenler batiya iner
        n=38; r=(yk-KB)/n; L=n*.3; [Y.kutu('beton',x-1.3-L*(1-(i+.5)/n),KB+r*(i+1)-.06,z,.34,.12,1.8,(.88,.88,.86),.01) for i in range(n)]; YURU.dort('y',[x-1.3-L-.15,KB,z+.95],[x-1.3,yk,z+.95],[x-1.3,yk,z-.95],[x-1.3-L-.15,KB,z-.95])
        for s in(-1,1): Y.dort('2metal',[x-1.3-L,KB-.1,z+s*.95],[x-1.3,yk-.35,z+s*.95],[x-1.3,yk+.05,z+s*.95],[x-1.3-L,KB+.3,z+s*.95],renk=c); Y.boru(m,[[x-1.3-L,KB+1.05,z+s*.95],[x-1.3,yk+1.05,z+s*.95]],.035,6,c); [Y.boru(m,[[x-1.3-L*(1-i/20),KB+(yk-KB)*i/20,z+s*.95],[x-1.3-L*(1-i/20),KB+(yk-KB)*i/20+1.05,z+s*.95]],.018,4,c,False) for i in range(21)]
        for i in range(8):   # korkuluk carpismasi basamakli
            a=x-1.3-L*(1-i/8); y0=KB+(yk-KB)*i/8; [carp(a,a+L/8,y0-.6 if i else 0,y0+1.7,z+s*1.0-.05,z+s*1.0+.05) for s in(-1,1)]
        carp(x-1.3,x+1.3,yk,yk+2,z+(1.1 if z>28 else -1.1)-.05,z+(1.1 if z>28 else -1.1)+.05)
ustgecit(70)
# --- sokak esyalari
YASAK=[(56,73,15,41),(-60,-49,14,22)]
bos=lambda x,z:not any(a<x<b and c<z<d for a,b,c,d in YASAK)
for i,(a,b) in enumerate(BX):
    for j,(c,d) in enumerate(BZ):
        s0,s1=[(4.3,2.5),(2.2,4.3),(2.5,2.2)][j]; sb,sd=(0 if i==0 else KX),(0 if i==4 else KX)
        for z,gen,yon in((c-s0+.75,s0,0),(d+s1-.75,s1,pi)):
            x=a+3; q=0
            while x<b-2:
                y=H(z)+KB
                if bos(x,z):
                    if gen>4:   # cadde: agac, lamba, bank, cicek
                        if q%3==0: lamba_dik(x,z,y)
                        elif q%3==1: Y.yer(x,y,z); parca(x,z); Y.kutu('granit',0,.01,0,1.5,.06,1.5,pah=.015); Y.torna('toprak',[(.6,.045),(0,.05)],10); agac_koy(x,z,y,sec(['cinar1','cinar2','cinar1','erguvan2']),r_(.95,1.15)); Y.yer()
                        else: 
                            t=sec(['oturak','cicek','cop','cicek','silindir' if rn.random()<.3 else 'oturak']); orn(t,x,y,z+(.1 if t=='oturak' else 0),yon+(pi if t=='oturak' else 0),.85 if t=='cop' else 1,dunya=True); carp(x-.7,x+.7,y-1,y+.8 if t!='silindir' else y+3,z-.4,z+.4)
                            if t=='cicek': [orn('cali',x+r_(-.2,.2),y+.4,z+r_(-.2,.2),r_(0,6),.75,dunya=True) for _ in range(2)]
                    else:
                        if q%4==0: lamba_dik(x,z,y,pi/2 if yon==0 else -pi/2,'lamba_t')
                        elif rn.random()<.55: t=sec(['baba','baba','dolap1','dolap2','cop','konteyner','poset','musluk','sayac','ankesor']); (orn(t,x,y+(1.0 if t=='ankesor' else 0),z,yon+r_(-.1,.1),.8 if t=='cop' else .7 if t=='musluk' else 1,dunya=True),carp(x-.35,x+.35,y-1,y+1.2,z-.3,z+.3)) if t!='ankesor' else 0
                x+=5.2; q+=1
        for x,var in((a-sb+.6,sb),(b+sd-.6,sd)):
            if not var: continue
            z=c+4; q=0
            while z<d-3:
                y=H(z)+KB
                if q%4==1: lamba_dik(x,z,y,0 if x<a else pi,'lamba_t')
                elif rn.random()<.5: t=sec(['baba','baba','baba','dolap1','cop','poset','kasa1','saksi2']); orn(t,x,y,z,pi/2+r_(-.1,.1),.8 if t=='cop' else 1,dunya=True); carp(x-.3,x+.3,y-1,y+1.1,z-.35,z+.35); orn('cali',x,y+.35,z,0,.8,dunya=True) if t=='saksi2' else 0
                z+=5.4; q+=1
        # yapi dibi esyalari ve tabelalar
        for x,z,a_ in((a-.0,d+.05,0),(b,c-.05,pi)):
            pass
for i,x in enumerate(XS):   # kose: sokak adi, trafik isigi, dur levhasi
    for j,z in enumerate(ZS):
        y=H(z)+KB; h=ZY[j]; k=KZ[j]
        for sx,sz in((-1,-1),(1,1),(1,-1),(-1,1)):
            if (j==0 and sz==1 and False) or (j==3 and sz==-1 and False): continue
            px,pz=x+sx*(YAR+.65),z+sz*(h+.65 if j!=0 or sz<0 else h+.65)
            if j==1:
                if (sx,sz) in((-1,1),(1,-1)): orn('trafik_b',px,y,pz,0 if sx>0 else pi,1,dunya=True); ISIK.append([px-3.4*(1 if sx>0 else -1),y+4.45,pz,0 if sx>0 else pi,'x' if 0 else 'z',.0]); ISIK.append([px,y+2.45,pz,0 if sx>0 else pi,'z',0])
                else: orn('trafik',px,y,pz,-pi/2 if sx<0 else pi/2,1,dunya=True); ISIK.append([px,y+2.45,pz,-pi/2 if sx<0 else pi/2,'x',0])
                carp(px-.12,px+.12,y-1,y+4,pz-.12,pz+.12)
            elif (sx,sz) in((-1,1),(1,-1)): orn('lv_dur' if (sx+sz+i)%2==0 else sec(['lv_hiz','lv_yaya','lv_park']),px,y,pz,0 if sz>0 else pi,1,dunya=True)
            if (sx,sz)==(1,-1): orn('sokaklev',px+.5,y,pz-.1,0,1,dunya=True); orn('sokak%d'%[1,0,2,6][j],px+.5,y+2.8,pz-.1,0,1,dunya=True); orn('sokak%d'%[3,4,5,7][i],px+.5,y+2.52,pz-.1,pi/2,1,dunya=True)
        if j in(1,2): [orn('rogar',x+r_(-2,2),H(z)-.05,z+r_(-3,3)*(1 if j!=1 else 0)+(8 if j==1 else 0),r_(0,6),1,dunya=True) for _ in range(1)]
# tramvay: direkler, tel, duraklar
for x in np.arange(-140,141,20):
    if min(abs(x-q) for q in XS)<8: continue
    for s in(1,-1): z=28+s*7.75; orn('tramdirek',x,KB,z,pi if s>0 else 0,1,dunya=True); carp(x-.12,x+.12,0,5,z-.12,z+.12)
Y.yer(); [(parca(-125+i*50,28),[Y.boru('metal',[[-150+i*50,6.0,z],[-100+i*50,6.0,z]],.012,3,(.03,.03,.03),False) for z in(26.4,29.6)]) for i in range(6)]
[(parca(x,28),Y.boru('metal',[[x,6.25,20.4],[x,6.05,28],[x,6.25,35.6]],.008,3,(.03,.03,.03),False)) for x in np.arange(-140,141,20)]
for x,s in((-17,1),(17,-1),(-80,1),(-66,-1),(118,1),(124,-1)):
    z=28+s*8.3; orn('durak',x,KB,z+s*.1,pi if s>0 else 0,1,dunya=True); carp(x-2.6,x+2.6,0,3,z+s*.7-.1,z+s*.7+.1); lamba(x,2.6,z,'k',True); orn('lv_durak',x-3.4*s,KB,z-.4*s,pi if s>0 else 0,1,dunya=True); YASAK.append((x-3,x+3,z-1,z+1))
# elektrik direkleri ve kablolar: yokus mahallesi
for x in(-111.2+4.4,-41.2-.2+0,28.8+.1):
    x=x; pr=None
    for z in np.arange(-86,-46,13): 
        orn('direk_e',x if x>-100 else -99.2,H(z)+KB,z,0,1,dunya=True); q=[x if x>-100 else -99.2,H(z)+5.4,z]
        if pr: parca(x,z); Y.yer(); [Y.boru('metal',[[pr[0]+o,pr[1]-(1-(2*t-1)**2)*.5+(q[1]-pr[1])*t,pr[2]+(q[2]-pr[2])*t] for t in np.linspace(0,1,7)],.012,3,(.02,.02,.02),False) for o in(-.5,0,.5)]
        pr=q
# bilbordlar
for i,(x,y,z,a) in enumerate(((-130,3.4,55.2,0),(108.2+4,14,-20,-pi/2),(-10,0,0,0))): 
    if i==0: orn('bilbord0',x,y+1,z-1.2,0,.9,dunya=True)
for i,(x0,x1,z0,z1,yT) in enumerate([y for y in YUK if y[4]>13 and y[2]>-32 and y[3]<17.1 and y[3]>16]):
    if i%3==0: orn(f'bilbord{i//3%4}',(x0+x1)/2,yT+3.2,z1-1.2,0,.9,dunya=True)
# park etmis arabalar
RENK=[(.7,.71,.72),(.03,.035,.04),(.5,.03,.03),(.04,.1,.24),(.75,.74,.7),(.18,.2,.22),(.05,.16,.12),(.62,.45,.12),(.35,.36,.38),(.8,.8,.8)]; TK=json.load(open(V+'/araba.json'))['teker']; PARK=[]
def araba(x,z,a,ad=None,egim=0):
    ad=ad or sec(['sedan','sedan','hatch','hatch','suv','kamyonet']); y=H(z)+(KB+.012 if x<-111 and z>50 and z<86 else 0); PARK.append([round(float(v),3) for v in(x,y,z,a)]+[ad,sec(RENK)]); L=1.05; carp(x-(.95 if abs(math.sin(a))<.5 else 2.2),x+(.95 if abs(math.sin(a))<.5 else 2.2),y-1,y+1.5,z-(2.2 if abs(math.sin(a))<.5 else .95),z+(2.2 if abs(math.sin(a))<.5 else .95))
for x in XS:
    for a,b in((39.5,85.2),(-31.5,16.5),(-90.2,-44.5)):
        for q in np.arange(a+6.9,b-6,5.6):
            if rn.random()<.66: araba(x+3.2+r_(-.08,.08),q,sec([0,pi]) if rn.random()<.3 else pi)
for z in(92,-38,-97):
    for a,b in((-140,-114),(-96,-44),(-26,26),(44,96),(114,140)):
        for q in np.arange(a+3.9,b-3,5.6):
            if rn.random()<.6: araba(q,z-3.2+r_(-.06,.06),-pi/2 if rn.random()<.85 else pi/2)
for q in np.arange(57.4,82,2.7):
    if rn.random()<.7: araba(-133.2,q,pi/2)
    if rn.random()<.7: araba(-115.4,q,-pi/2)
for x,z,a in((-126,69,.1),): orn('ortulu',x,KB,z+8,a,1,dunya=True)
for x,z,a in((-61.5,18.2,.4),(-7,18,.2),(-94,-33,1.4),(33.5-6.2,-48,.1),(-74.6,86.2,1.2),(101-1.6,18,-.4)): PARK.append([x,H(z)+KB,z,a,'motor',sec(RENK)])
# --- uzak manzara: karsi kiyi, kopru, arka siluet
Y.par='uzak'; Y.yer()
def tepe(x,z): return max(0,(math.sin(x*.0051+1)*.5+math.sin(x*.0123+2.2)*.28+.62)*62*min(1,max(0,(z-640)/240))-1)
for i in range(60):
    for j in range(7):
        x0,x1=-900+i*30,-870+i*30; z0,z1=630+j*55,685+j*55; f=lambda x,z:[x,tepe(x,z)-1.5,z]; Y.dort('uzak_y',f(x0,z1),f(x1,z1),f(x1,z0),f(x0,z0),renk=(.16,.2,.12))
for _ in range(950): x,z=r_(-880,880),640+abs(rn.gauss(0,95)); y=tepe(x,z); h=r_(7,20)*(2.2 if rn.random()<.05 else 1); w,d=r_(9,20),r_(9,16); c=sec([(.72,.68,.6),(.65,.55,.45),(.6,.62,.62),(.78,.74,.68),(.55,.45,.4)]); Y.kutu('uzak',x,y+h/2-3,z,w,h,d,c,yuz='arka sag sol'); Y.kutu('uzak_y',x,y+h-2.6,z,w+.8,1,d+.8,sec([(.42,.17,.09),(.38,.16,.1),(.4,.4,.4)]),yuz='arka sag sol ust')
for _ in range(420): x,z=r_(-300,300),r_(-420,-135); y=H(z); h=r_(9,17)*(2.6 if rn.random()<.09 and z<-190 else 1); c=sec([(.72,.68,.6),(.65,.55,.45),(.6,.62,.62),(.78,.74,.68)]); w,d=r_(10,20),r_(10,16); Y.kutu('uzak',x,y+h/2-2,z,w,h,d,c,yuz='on sag sol'); Y.kutu('uzak_y',x,y+h-1.8,z,w+.8,.8,d+.8,sec([(.42,.17,.09),(.38,.16,.1),(.4,.4,.4)]),yuz='on sag sol ust')
for s in(-1,1): [Y.kutu('uzak',s*r_(172,330),r_(5,11),r_(-130,105),r_(12,22),r_(18,30),r_(12,18),sec([(.72,.68,.6),(.65,.55,.45),(.6,.62,.62)]),yuz='on sag sol arka') for _ in range(110)]
zemin('beton2',-420,-162,-420,108,-.5,yuru=False); zemin('beton2',162,420,-420,108,-.5,yuru=False); zemin('beton2',-162,162,-420,-116,-.5,yuru=False); Y.par='uzak'; Y.yer(); [Y.kutu('tas2',s*290,-1,108.5,257,2.4,1,(.8,.8,.8)) for s in(-1,1)]
def kopru(x,z0,z1):
    c=(.42,.43,.44); Y.kutu('uzak_y',x,34,(z0+z1)/2,16,2.2,z1-z0,c); t0,t1=z0+110,z1-110
    for z in(t0,t1):
        for s in(-1,1): Y.kutu('uzak_y',x+s*8,55,z,3.4,114,4,c); 
        [Y.kutu('uzak_y',x,y,z,16,3.5,2.6,c) for y in(62,84,108)]
    for s in(-1,1):
        P=[[x+s*8,34+76*((2*(z-t0)/(t1-t0)-1)**2),z] for z in np.linspace(t0,t1,30)]; Y.boru('uzak_y',[[x+s*8,34,z0]]+P+[[x+s*8,34,z1]],.55,4,c,False); [Y.boru('uzak_y',[p,[p[0],34,p[2]]],.14,3,c,False) for p in P[1:-1]]
kopru(355,60,760)
[carp(s*150-.2,s*150+.2,0,4,95,110.3) for s in(-1,1)]
# --- satici noktalari
for ad,x,z,a in(('Saat kulesi',-14.2,.6,.6),('Vapur iskelesi',-2.4,117,.3),('Park, havuz başı',70,74,pi),('Cami avlusu',-6.5,-55.5,.4),('Merdivenli sokak',-71.6,-69.3 if 0 else -45.6,.2),('Sanayi',-113.4+2.6,-60,pi/2),('Çarşı içi',-71.9,63,pi/2),('Üst Yol durağı',12,-92 if 0 else -92.2,0 if 0 else pi),('Otopark',-124,58,0),('Şantiye önü',57,-43.4,pi/2),('Tramvay durağı',121,38.4,pi),('Sahil büfesi',47.5,105.6,.2),('Üst geçit altı',76,38,pi),('Çınar Sokak köşesi',-29.4 if 0 else -27.4,-32.6,pi)):
    NOK['satici'].append([ad,round(x,2),0,round(z,2),round(a,2)])
NOK.update(usta=[7.6,KB,64.1],usta_on=[5.3,KB,63.9],dogus=[-54.5,KB,20.5,pi],tramvay=[26.4,29.6])
# usta dukkani acik: ici gezilebilir -> pasaj carpismalari
w=45.7/7; zc=39.5+w*3.5; ur=39.5+w*3; us=39.5+w*4
carp(4.0,28.4,-1,14,39.5,ur); carp(4.0,28.4,-1,14,us,85.2); carp(4+4.3,28.4,-1,14,ur,us); carp(4,28.4,2.95,14,ur,us); carp(4,4.25,-1,3,ur,zc-.52); carp(4,4.25,-1,3,zc+.52,us); carp(-28.4,-4,-1,14,39.5,85.2)
carp(4.0+4.6*.62-.35,4.0+4.6*.62+.35,0,1.05,zc+w/2-2.35,zc+w/2-.6) 
ORT+=[(-4,4,39.5,85.2,.5),(4,8.7,39.5,85.2,.34),(-8.7,-4,39.5,85.2,.34)]
# ================================================================ CIKTI
W=512; hm=np.full((W,W),-9.0,np.float32); ex=-170; en=340.0; xs=ex+(np.arange(W)+.5)*en/W
zz=np.array([H(v) for v in xs],np.float32); hm[:]=zz[:,None]
for x0,x1,z0,z1,h in YUK: a,b,c,d=[int(round((v-ex)/en*W)) for v in(x0,x1,z0,z1)]; hm[max(0,c):d,max(0,a):b]=np.maximum(hm[max(0,c):d,max(0,a):b],h)
M=256; K=12; out=np.zeros((K,M,M),np.uint8); ix=np.arange(M)*2; GX,GZ=np.meshgrid(ix,ix); px=en/W
for k in range(K):
    y=((k+.0)/(K-1))**2*40-2 if k else -2; y=max(y,-1.5); yy=np.maximum(y,zz[GZ]+.05); top=np.zeros((M,M),np.float32); N=20
    for i in range(N):
        a=2*pi*(i+.5)/N; c,s=math.cos(a),math.sin(a); mx=np.zeros((M,M),np.float32)
        for d in(1.4,2.4,3.6,5,7,9.5,12.5,16,21,28,38,52,72): X=np.clip((GX+c*d/px).astype(int),0,W-1); Z=np.clip((GZ+s*d/px).astype(int),0,W-1); mx=np.maximum(mx,(hm[Z,X]-yy)/d)
        top+=1/(1+mx*mx)
    g=top/N; ic=hm[GZ,GX]>yy+.6; g=np.where(ic,np.maximum(g*.4,.12),g); out[k]=np.clip(g*255,0,255)
    if y<9: 
        for x0,x1,z0,z1,v in ORT: a,b,c,d=[int(round((q-ex)/en*M)) for q in(x0,x1,z0,z1)]; out[k,c:d,a:b]=int(v*255)
out.tofile(V+'/gorus.bin')
g=Glb(); tri=0
for ad in Y.parcalar(): t=Y.topla(ad); g.dugum(ad,t); tri+=sum(len(d['i']) for _,d in t)
GOL={'cam','cizgi','tabela','tabela_i','cam_ev','cam_ofis','asfalt','set','kaldirim','arnavut','meydan','parke_tas','levha_tas','cim','toprak','havuz','isik','isik_l','mozaik_zemin'}
for ad in Y.parcalar():   # golge kalibi: parca basina tek yuzey, yalnizca golge gecisinde cizilir
    if ad[0]!='c': continue
    L=[q for m,q in Y.topla(ad) if m not in GOL]
    if not L: continue
    k=np.cumsum([0]+[len(q['p']) for q in L]); P=np.vstack([q['p'] for q in L]); I=np.vstack([q['i']+k[i] for i,q in enumerate(L)]); R,ters=np.unique(np.round(P,3),axis=0,return_inverse=True); I=ters.reshape(-1)[I]; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; g.dugum('g'+ad[1:],[('golge',dict(p=R,n=np.tile([0,1,0],(len(R),1)),i=I))])
t=YURU.topla('0'); g.dugum('yuru',t); g.yaz(V+'/sehir.glb')
halka=[[round(v,2) for v in(a-(KX/2 if i else -1.2),b+(KX/2 if i<4 else -1.2),c-s0/2-(.35 if s0>4 else .1),d+s1/2+(.35 if s1>4 else .1))] for i,(a,b) in enumerate(BX) for j,(c,d) in enumerate(BZ) for s0,s1 in[[(4.3,2.5),(2.2,4.3),(2.5,2.2)][j]]]
json.dump({'orn':[[k[0],v] for k,v in ORN.items()],'carp':CARP,'lamba':LAMBA,'kap':[[round(float(q),2) for q in k] for k in KAP],'nokta':NOK,'isik':ISIK,'park':PARK,'halka':halka,'xs':XS,'zs':ZS,'zy':ZY,'kot':KN[::-1],'yaya':YAYA},open(V+'/sehir.json','w'),default=lambda o:o.item() if hasattr(o,'item') else o,separators=(',',':'))
print('ucgen',tri,'parca',len(Y.parcalar()),'ornek',sum(len(v) for v in ORN.values()),'grup',len(ORN),'carp',len(CARP),'lamba',len(LAMBA),'park',len(PARK),'bina',len(KAP)); print(sorted({k[1] for k in Y.v}))

# kus bakisi harita (4 piksel = 1 metre, x -170..170, z -150..190)
from PIL import Image,ImageDraw
U=8; hr=Image.new('RGB',(340*U,340*U),(92,98,96)); dr=ImageDraw.Draw(hr); X=lambda x:(x+170)*U; Zz=lambda z:(z+150)*U
def dk(x0,x1,z0,z1,c,r=0): dr.rounded_rectangle([X(x0),Zz(z0),X(x1),Zz(z1)],r*U,fill=c)
dk(-170,170,110,190,(58,110,128)); dk(-150,150,-101.3,99,(64,69,70))
for i,(a,b) in enumerate(BX):
    for j,(c,d) in enumerate(BZ):
        s0,s1=[(4.3,2.5),(2.2,4.3),(2.5,2.2)][j]; dk(a-(KX if i else 0),b+(KX if i<4 else 0),c-s0,d+s1,(196,187,168),2.5)
dk(-150,150,98.8,110,(206,198,180)); dk(-150,150,-118,-101.3,(196,187,168)); dk(-4,4,110,138,(170,130,92)); dk(*BX[3],*BZ[0],(126,158,98),1); dk(59,81,52.5,69.5,(92,150,165),8); dk(-136.5,-112,54,85,(86,92,92)); dk(*BX[2],-12,16.5,(222,212,190)); dk(41.6,74,-90.2,-44.5,(178,150,112)); dk(-28.4,28.4,-84.5,-51,(214,208,190)); dk(-72.6,-67.4,-90.2,-44.5,(214,196,160)); dk(-73.5,-66.5,39.5,85.2,(214,196,160)); dk(-4,4,39.5,85.2,(228,206,150))
[dk(-150,150,z-.25,z+.25,(120,124,124)) for z in(26.4,29.6)]
for x0,x1,z0,z1,h in YUK:
    k=min(1,h/40); dk(x0+.6,x1+.6,z0+.6,z1+.6,(70,68,64)); dk(x0,x1,z0,z1,tuple(int(q*(1-.35*k)) for q in(158,140,124)))
dk(-59,-50,4.5,16.5,(255,200,40)); dk(68.4,71.6,17,39,(90,140,150)); hr.resize((1360,1360),Image.LANCZOS).save(V+'/harita.png')
