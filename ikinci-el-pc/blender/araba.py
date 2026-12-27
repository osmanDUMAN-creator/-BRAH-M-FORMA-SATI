# Araclar: kesit egrilerinden orulmus govdeler -> araba.glb. On taraf +z. kullanim: araba.py <oyun/varlik>
import sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from yapi import Yapi,A; from glb import Glb
H=sys.argv[-1]; UV=json.load(open(H+'/tabela.json')); Y=Yapi(); pi=math.pi
SIYAH=(.018,.019,.02); KROM=(.75,.76,.78); lerp=lambda a,b,t:a+(b-a)*t
def ara(T,x):   # yumusak (catmull) ara deger
    T=A(T,float); z=T[:,0]; i=int(np.clip(np.searchsorted(z,x)-1,0,len(z)-2)); h=z[i+1]-z[i]; t=np.clip((x-z[i])/h,0,1)
    def m(k): 
        if k==0 or k==len(z)-1: return np.zeros(T.shape[1]-1)
        a=(T[k,1:]-T[k-1,1:])/(z[k]-z[k-1]); b=(T[k+1,1:]-T[k,1:])/(z[k+1]-z[k]); return np.where(a*b>0,2*a*b/(a+b+1e-12),0)
    a,b,c,d=T[i,1:],T[i+1,1:],m(i)*h,m(i+1)*h; return a*(2*t**3-3*t*t+1)+c*(t**3-2*t*t+t)+b*(3*t*t-2*t**3)+d*(t**3-t*t)
def izgara(n,m,f,sinif,delik=None,ters=False):   # f(s,t)->nokta; sinif(s,t,p)->(malzeme,renk)|None
    P=A([[f(i/n,j/m) for j in range(m+1)] for i in range(n+1)]); a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1]; q=np.cross(c-a,d-b); N=np.zeros_like(P)
    for x,y in((0,0),(0,1),(1,1),(1,0)): N[x:x+n,y:y+m]+=q
    N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; top={}
    if ters: N=-N
    for i in range(n):
        for j in range(m):
            o=(a[i,j]+c[i,j])/2
            if delik and delik(o): continue
            k=sinif((i+.5)/n,(j+.5)/m,o)
            if k: top.setdefault(k,[]).append((i,j))
    for (mt,ck),L in top.items():
        idx={}; p=[];nn=[];u=[];I=[]
        for i,j in L:
            r=[]
            for x,y in((i,j),(i,j+1),(i+1,j+1),(i+1,j)):
                if (x,y) not in idx: idx[x,y]=len(p); p.append(P[x,y]); nn.append(N[x,y]); u.append([P[x,y][2]+P[x,y][0]*.3,-P[x,y][1]])
                r.append(idx[x,y])
            I+=[r[0],r[2],r[1],r[0],r[3],r[2]] if ters else [r[0],r[1],r[2],r[0],r[2],r[3]]
        Y.ham(mt,p,nn,u,I,ck)
B1=(1,1,1)
def camurluk(tek,R,G,en):
    for z in tek:
        for s in(-1,1):
            w=ara(G,z)[0]; n=26; a0,a1=-.2,pi+.2; pr=[(R-.045,w-.33),(R-.045,w+.004),(R-.03,w+.012),(R+.035,w-.002)]; p=[];nn=[];I=[]; k=len(pr)
            for i in range(n+1):
                a=a0+(a1-a0)*i/n
                for r,x in pr: p.append([s*x,en+math.sin(a)*r,z+math.cos(a)*r]); nn.append([s*.8,math.sin(a)*(-.6),math.cos(a)*(-.6)])
            for i in range(n):
                for j in range(k-1): q=i*k+j; f=[q,q+1,q+k,q+1,q+k+1,q+k]; I+=f if s>0 else f[::-1]
            Y.ham('2boya',p,nn,[[0,0]]*len(p),I,SIYAH)
            Y.ham('2boya',[[s*(w-.33),en,z]]+[[s*(w-.33),en+math.sin(i*2*pi/20)*R,z+math.cos(i*2*pi/20)*R] for i in range(21)],[[s,0,0]]*22,[[0,0]]*22,[x for i in range(1,21) for x in(0,i,i+1)],(.006,.006,.006))
def govde(ad,G,C,L0,L1,tek,en=.32,R=.375,tav=.9,direk=(),arka_cam=True,yan=(-9,9),kasa=None,cz=None,bol=84,taksi=False,camb=.46,plaka=1):
    Y.par=ad; Y.yer()
    def f(s,t):
        z=lerp(L0,L1,s); w,a,b,o=ara(G,z); k=t*2-1; q=abs(k); g=math.copysign(1,k)
        if q>.74: e=(1-q)/.26; x=lerp(.78,1,min(1,e*1.8)**.6)*w; y=lerp(a,.52,e)
        elif q>.5: e=(.74-q)/.24; x=w*(1+.012*math.sin(e*pi)-.05*e**2.4); y=lerp(.52,b-.02,e)
        else: e=q/.5; x=w*.95*e; y=lerp(o,b,e**3.4)
        return [g*x,y,z]
    def snf(s,t,p):
        q=abs(t*2-1); return ('boya',SIYAH) if q>.86 else ('arac',B1)
    izgara(bol,48,f,snf,lambda o:abs(o[0])>.45 and any(math.hypot(o[1]-en,o[2]-z)<R for z in tek),ters=True)
    # uc kapaklari
    for z,sg in((L0,-1),(L1,1)): pts=[f(0 if sg<0 else 1,j/24) for j in range(25)]; c=np.mean(pts,0); Y.ham('arac',[c]+pts,[[0,0,sg]]*26,[[0,0]]*26,[x for i in range(1,25) for x in((0,i,i+1) if sg<0 else (0,i+1,i))],B1)
    camurluk(tek,R+.03,G,en)
    z0,z1=C[0][0],C[-1][0]
    def g2(s,t):
        z=lerp(z0,z1,s); h=ara(C,z)[0]; w,_,b,o=ara(G,z); k=t*2-1; q=abs(k); g=math.copysign(1,k); bel=lerp(o,b,.55)-.03; ic=lerp(.92,tav*.82,min(1,h/camb)); H_=max(h,0)
        if q>.5: e=(1-q)/.5; x=lerp(w*.935,w*ic,e**1.15); y=bel+H_*.94*math.sin(e*1.42)/math.sin(1.42)
        else: x=w*ic*(q/.5); y=bel+H_*lerp(1.02,.94,(q/.5)**2.6)
        return [g*x,y,z]
    zc=[C[i][0] for i in range(len(C))]; on0=cz or (zc[-2]-.02); ar=zc[2] if arka_cam else -99
    def s2(s,t,p):
        q=abs(t*2-1); z=p[2]
        if .535<q<.955 and yan[0]<z<yan[1]:
            for d in direk:
                if abs(z-d)<.045: return ('boya',SIYAH)
            return ('arac_cam',B1)
        if q<.47 and (z>on0 or z<ar): return ('arac_cam',B1)
        if q>=.955: return ('boya',SIYAH)
        return ('arac',B1)
    izgara(60,44,g2,s2,ters=True)
    # kapi cizgileri: govde yuzeyine yapisik ince serit
    def yz(z,y,ds=.0025):
        w,a,b,o=ara(G,z); e=(y-.52)/(b-.54); e=min(max(e,0),1); return w*(1+.012*math.sin(e*pi)-.05*e**2.4)+ds
    for zk in direk+((direk[-1]+1.02,) if len(direk)>1 else ()):
        for s in(-1,1):
            ys=np.linspace(.4,ara(G,zk)[2]-.04,8); P=[]; 
            for y in ys: P+=[[s*yz(zk-.006,max(y,.52)),y,zk-.006],[s*yz(zk+.006,max(y,.52)),y,zk+.006]]
            Y.ham('2boya',P,[[s,0,0]]*len(P),[[0,0]]*len(P),[x for i in range(7) for x in(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2)],SIYAH); 
    for zk in direk[:2]:
        for s in(-1,1): y=ara(G,zk)[2]-.16; Y.kutu('metal',s*(yz(zk,y)+.012),y,zk+.16,.02,.026,.17,KROM,.008)
    return f
def yuzler(L0,L1,G,ay,far=(.56,.36,.13),stop=(.6,.3,.14),yf=.66,ys=.8,izg=(.9,.13,.5),plk=0):
    zf=L1-.12
    for s in(-1,1):
        w,h=far[1],far[2]; x=s*far[0]
        Y.kutu('boya',x,yf,zf,w,h,.2,(.02,.02,.022),.035,a=s*.32); Y.kutu('isik_far',x+s*.0,yf,zf+.07,w*.8,h*.62,.1,(1,.96,.88),.02,a=s*.32)
        Y.kutu('isik_stop',s*stop[0],ys,L0+.1,stop[1],stop[2],.18,(.75,.03,.02),.03,a=-s*.3)
        z=G[len(G)//2+1][0]; Y.kutu('arac',s*(ara(G,ay)[0]+.09),ara(G,ay)[2]+.07,ay,.13,.12,.09,B1,.035); Y.kutu('arac_cam',s*(ara(G,ay)[0]+.09),ara(G,ay)[2]+.07,ay-.047,.1,.09,.01)
    Y.kutu('boya',0,izg[2],L1-.02,izg[0],izg[1],.1,(.012,.012,.014),.02); [Y.kutu('metal',0,izg[2]-izg[1]/2+.02+i*.03,L1+.035,izg[0]*.94,.008,.01,KROM) for i in range(int(izg[1]/.03))]
    Y.kutu('boya',0,.34,L1-.1,1.4,.1,.16,(.02,.02,.022),.03); Y.kutu('boya',0,.36,L0+.08,1.35,.12,.16,(.02,.02,.022),.03); [Y.boru('metal',[[s*.45,.3,L0+.1],[s*.45,.3,L0-.03]],.03,8,KROM) for s in(-1,)]
    u=UV[f'plaka{plk}']; z=L1+.05; Y.dort('tabela',[-.25,.37,z],[.25,.37,z],[.25,.48,z],[-.25,.48,z],uv=u); z=L0-.035; Y.kutu('boya',0,.585,z+.02,.54,.14,.03,SIYAH); Y.dort('tabela',[.25,.53,z],[-.25,.53,z],[-.25,.64,z],[.25,.64,z],uv=u)
# sedan
G=[[-2.18,.66,.4,.74,.76],[-2.12,.78,.32,.88,.92],[-1.85,.855,.27,.965,1.01],[-1.2,.892,.23,.985,1.02],[0,.9,.22,.955,.99],[.9,.893,.22,.915,.985],[1.5,.87,.24,.83,.925],[1.95,.8,.29,.72,.8],[2.14,.68,.38,.62,.67],[2.2,.58,.42,.56,.6]]
CS=[[-1.72,0],[-1.28,.33],[-.95,.425],[-.3,.47],[.25,.45],[.52,.39],[1.18,0]]
for ad,pk in(('sedan',0),('taksi',2)):
    govde(ad,G,CS,-2.18,2.2,(1.3,-1.34),direk=(-.92,-.05),cz=.47,yan=(-1.45,.95)); yuzler(-2.18,2.2,G,.78,plk=pk)
    if ad=='taksi': Y.kutu('boya',0,1.5,-.15,.46,.05,.2,SIYAH); Y.kutu('isik_l',0,1.585,-.15,.42,.13,.15,(1,.85,.5),.02); [Y.dort('tabela_i',*P,uv=UV['taksi']) for P in(([-.2,1.53,-.074],[.2,1.53,-.074],[.2,1.64,-.074],[-.2,1.64,-.074]),([.2,1.53,-.226],[-.2,1.53,-.226],[-.2,1.64,-.226],[.2,1.64,-.226]))]
# hatchback
G=[[-1.85,.7,.4,.8,.84],[-1.8,.8,.32,.93,.98],[-1.5,.86,.26,1.0,1.04],[-.7,.885,.23,.995,1.02],[.3,.89,.22,.965,1.0],[1.0,.88,.23,.92,1.0],[1.5,.85,.25,.84,.93],[1.8,.78,.3,.74,.81],[1.95,.66,.38,.63,.68],[2.0,.56,.42,.57,.61]]
govde('hatch',G,[[-1.8,0],[-1.62,.3],[-1.42,.42],[-.6,.5],[.1,.49],[.45,.42],[1.18,0]],-1.85,2.0,(1.2,-1.2),direk=(-.78,.1),cz=.4,yan=(-1.4,.98)); yuzler(-1.85,2.0,G,.8,ys=.98,stop=(.68,.16,.3),plk=3)
# suv
G=[[-2.1,.74,.48,.92,.96],[-2.05,.84,.4,1.06,1.1],[-1.7,.91,.33,1.12,1.15],[-.6,.93,.3,1.11,1.14],[.4,.93,.3,1.08,1.13],[1.0,.925,.3,1.05,1.12],[1.6,.9,.32,.98,1.06],[2.0,.84,.38,.88,.95],[2.15,.74,.46,.76,.82],[2.2,.64,.5,.7,.74]]
govde('suv',G,[[-2.0,0],[-1.86,.34],[-1.65,.47],[-.6,.54],[.15,.52],[.5,.45],[1.12,0]],-2.1,2.2,(1.36,-1.34),en=.37,R=.43,direk=(-.95,.0),cz=.45,yan=(-1.6,.95)); yuzler(-2.1,2.2,G,.78,yf=.82,ys=1.0,izg=(1.0,.2,.68),stop=(.72,.18,.3),plk=1)
[Y.boru('metal',[[s*.62,1.67,-1.4],[s*.64,1.72,-1.2],[s*.64,1.72,-.1],[s*.62,1.66,.15]],.018,6,KROM) for s in(-1,1)]
# kamyonet (panelvan) ve dolmus
G=[[-2.5,.84,.42,1.0,1.02],[-2.46,.9,.36,1.12,1.14],[-1.5,.95,.32,1.14,1.16],[.6,.95,.3,1.13,1.16],[1.3,.94,.3,1.08,1.18],[1.9,.9,.33,.98,1.08],[2.25,.82,.4,.82,.9],[2.4,.68,.46,.7,.76]]
CV=[[-2.46,0],[-2.44,.75],[-2.36,.98],[-1.5,1.03],[.6,1.03],[.95,.95],[1.85,0]]
govde('kamyonet',G,CV,-2.5,2.4,(1.62,-1.5),en=.34,R=.4,tav=1.12,direk=(.55,),cz=.98,yan=(.45,1.5),arka_cam=False,camb=1.0); yuzler(-2.5,2.4,G,1.3,yf=.86,ys=1.35,izg=(1.0,.2,.66),stop=(.84,.12,.36),plk=4)
govde('dolmus',G,CV,-2.5,2.4,(1.62,-1.5),en=.34,R=.4,tav=1.12,direk=(-1.55,-.55,.5),cz=.98,yan=(-2.3,1.5),camb=1.0); yuzler(-2.5,2.4,G,1.3,yf=.86,ys=1.35,izg=(1.0,.2,.66),stop=(.84,.12,.36),plk=5); Y.dort('tabela_i',[-.5,1.95,1.22],[.5,1.95,1.22],[.5,2.09,1.1],[-.5,2.09,1.1],uv=UV['hat3'])
# otobus ve tramvay: yuvarlatilmis kutu kesit
def uzun(ad,L,W,h,alt,c0,c1,hat,tek,serit,on_egik=.12,bol=60,uc=1):
    Y.par=ad; Y.yer()
    def f(s,t):
        z=lerp(-L/2,L/2,s); a=t*2*pi; k=min(1,(1-abs(2*s-1))*L/2/.55); r=1-(1-k)**2.6; w=W/2*lerp(.8,1,r); hh=h; x=math.copysign(abs(math.sin(a))**.24,math.sin(a))*w; y=(math.copysign(abs(math.cos(a))**.24,-math.cos(a))+1)/2*(hh-alt)+alt
        if uc and abs(z)>L/2-1.2: z-=math.copysign(max(0,(y-1.1)/h)*(abs(z)-(L/2-1.2))*on_egik*3,z)
        return [x,y,z]
    def sn(s,t,p):
        y=p[1]; u=abs(p[2])>L/2-.32
        if u and 1.0<y<h-.55: return ('arac_cam',B1)
        if not u and 1.25<y<h-.5 and abs(p[0])>W/2*.9: return ('boya',(.02,.022,.025)) if abs((p[2]/1.5)%1-.5)>.455 else ('arac_cam',B1)
        if y<alt+.18: return ('boya',(.03,.03,.033))
        return ('boya',c1) if serit[0]<y<serit[1] else ('boya',c0)
    izgara(bol*3,72,f,sn)
    for sg in(-1,1): z=sg*L/2; pts=[f(0 if sg<0 else 1,j/36) for j in range(37)]; c=np.mean(pts,0); [Y.dort('arac_cam' if 1.0<(pts[i][1]+pts[i+1][1])/2<h-.55 else 'boya',*( [c,pts[i],pts[i+1],pts[i+1]] if sg<0 else [c,pts[i+1],pts[i],pts[i]]),renk=c0) for i in range(36)]
    for z in tek:
        for s in(-1,1): Y.boru('boya',[[s*(W/2-.3),.48,z],[s*(W/2+.004),.48,z]],.56,24,(.012,.012,.013))
    for sg in(-1,1):
        z=sg*(L/2-.02); [Y.kutu('isik_far' if sg>0 else 'isik_stop',s*W*.36,.78,z,.26,.16,.1,(1,.95,.85) if sg>0 else (.8,.03,.02),.03) for s in(-1,1)]; u=UV[hat]; zz=sg*(L/2+.035); q=[[-.75*sg,h-.5,zz-sg*.13],[.75*sg,h-.5,zz-sg*.13],[.75*sg,h-.28,zz-sg*.2],[-.75*sg,h-.28,zz-sg*.2]]; Y.dort('tabela_i',*q,uv=u)
uzun('otobus',11.6,2.5,3.05,.32,(.82,.82,.8),(.62,.06,.05),'hat1',(3.6,-3.2),(.55,1.05)); Y.kutu('boya',0,3.1,-2,1.8,.22,2.6,(.75,.75,.74),.06)
for s in(-1,1): Y.kutu('boya',s*1.42,2.2,5.55,.12,.42,.16,SIYAH,.03); Y.boru('metal',[[s*1.2,2.75,5.5],[s*1.42,2.6,5.6],[s*1.42,2.3,5.55]],.02,5,SIYAH)
uzun('tramvay',13.5,2.45,3.25,.28,(.66,.07,.05),(.86,.8,.66),'hat0',(),(1.02,1.24),bol=66)
Y.kutu('boya',0,3.36,0,1.7,.25,9,(.3,.3,.31),.06); [Y.kutu('boya',0,.36,z,1.7,.4,2.2,(.02,.02,.02),.03) for z in(-4,4)]; [Y.boru('metal',[[s*.35,.32,z],[s*.75,.32,z]],.3,18,(.3,.3,.3)) for z in(-4.6,-3.4,3.4,4.6) for s in(-1,1)]
[Y.boru('metal',P,.022,5,(.1,.1,.1)) for P in([[-.5,3.5,-.6],[-.4,4.3,.6],[-.6,5.35,-.3]],[[.5,3.5,-.6],[.4,4.3,.6],[.6,5.35,-.3]],[[-.9,5.38,-.3],[.9,5.38,-.3]])]
# motosiklet (kurye)
Y.par='motor'; Y.yer(); K=(1,1,1)
for z in(-.62,.66): Y.boru('boya',[[-.05,.29,z],[.05,.29,z]],.29,22,(.02,.02,.02)); Y.boru('metal',[[-.055,.29,z],[.055,.29,z]],.18,16,(.4,.41,.42))
Y.kutu('arac',0,.62,-.42,.3,.26,.72,K,.07); Y.kutu('boya',0,.8,-.32,.28,.09,.74,SIYAH,.04); Y.kutu('arac',0,.42,.1,.34,.08,.5,K,.03); Y.kutu('arac',0,.72,.5,.38,.62,.12,K,.05); Y.kutu('arac',0,.5,.7,.17,.1,.5,K,.04); [Y.boru('metal',[[s*.08,.3,.67],[s*.07,.95,.5]],.02,6,KROM) for s in(-1,1)]; Y.boru('metal',[[-.34,1.08,.4],[-.1,1.02,.48],[.1,1.02,.48],[.34,1.08,.4]],.018,6,SIYAH); Y.kutu('isik_far',0,.92,.585,.16,.12,.05,(1,.95,.85),.03); Y.kutu('isik_stop',0,.66,-.8,.16,.07,.05,(.8,.03,.02),.02); Y.kutu('arac',0,1.08,-.66,.46,.44,.42,(1,1,1),.04)
[Y.boru('metal',[[s*.25,1.05,.44],[s*.34,1.3,.42]],.008,4,SIYAH) for s in(-1,1)]; [Y.torna('boya',[(0,0),(.055,.01),(.055,.02)],10,s*.34,1.3,.42,SIYAH) for s in(-1,1)]; Y.boru('metal',[[.14,.3,-.2],[.15,.33,-.8]],[.03,.045],8,(.3,.3,.3))
# tekerlek: sagda duran (dis yuz +x)
Y.par='tekerlek'; Y.yer(); R=.325; pr=[(.2,-.1),(.3,-.105),(R,-.075),(R,.075),(.3,.105),(.215,.1)]
Y.R=A([[0,1,0],[-1,0,0],[0,0,1]],float); Y.torna('lastik',pr,32,renk=(.022,.022,.023)); Y.torna('jant',[(.205,.1),(.215,.098),(.2,.075),(.19,.03),(.19,-.09)],28,renk=(.62,.63,.65)); Y.torna('jant',[(.0,.075),(.04,.075),(.055,.062)][::-1],16,renk=(.55,.56,.58)); Y.torna('boya',[(.19,.0),(.0,.0)],24,renk=(.02,.02,.02)); Y.torna('metal',[(.14,.012),(.03,.012)],20,renk=(.35,.34,.33)); Y.yer()
for i in range(5):
    a=i*2*pi/5
    for d in(-.13,.13): c0,c1=a+d*1.3,a+d*.75; q=[[.062,math.cos(a+d*.5)*.04,math.sin(a+d*.5)*.04],[.07,math.cos(c1)*.12,math.sin(c1)*.12],[.088,math.cos(c0)*.2,math.sin(c0)*.2]]; Y.boru('jant',q,[.017,.014,.018],6,(.62,.63,.65),False)
g=Glb(); boy={}
for ad in Y.parcalar(): t=Y.topla(ad); g.dugum(ad,t); P=np.vstack([d['p'] for _,d in t]); boy[ad]=[round(float(x),2) for x in P.max(0)-P.min(0)]; print(ad,boy[ad],sum(len(d['i']) for _,d in t))
g.yaz(H+'/araba.glb'); json.dump({'boy':boy,'teker':{'sedan':[1.3,-1.34,.32,.79],'taksi':[1.3,-1.34,.32,.79],'hatch':[1.2,-1.2,.32,.78],'suv':[1.36,-1.34,.37,.82],'kamyonet':[1.62,-1.5,.34,.84],'dolmus':[1.62,-1.5,.34,.84],'otobus':[3.6,-3.2,.48,1.13]}},open(H+'/araba.json','w'))
