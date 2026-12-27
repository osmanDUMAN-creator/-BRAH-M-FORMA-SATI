# Sehre ozel ayri parcalar (ornekleme ile cogaltilir) ve agaclar -> parca.glb. kullanim: parca.py <oyun/varlik>
import sys,os,math,random,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from yapi import Yapi,A; from glb import Glb
H=sys.argv[-1]; UV=json.load(open(H+'/tabela.json')); Y=Yapi(); rn=random.Random(3); pi=math.pi
KOYU=(.045,.05,.055); GRI=(.5,.52,.54); BEYAZ=(.86,.86,.84); DEMIR=(.09,.1,.1)
def p(ad): Y.par=ad; Y.yer(); return Y
# malzemeler: boya (vertex rengi, yari mat), metal, cam_ev (ev cami), cam (saydam), isik (kendi isigi), tabela (atlas), ahsap_b
def pencere(ad,w,h,kan,c='boya',renk=BEYAZ,k=.055,ust=0):
    p(ad); d=.07; Y.kutu(c,0,k/2,0,w,k,d,renk,.008); Y.kutu(c,0,h-k/2,0,w,k,d,renk,.008); Y.kutu(c,-w/2+k/2,h/2,0,k,h-2*k,d,renk,.008); Y.kutu(c,w/2-k/2,h/2,0,k,h-2*k,d,renk,.008); ic=w-2*k
    for i in range(1,kan): Y.kutu(c,-w/2+k+ic*i/kan,h/2,0,k*1.3,h-2*k,d*1.05,renk,.008)
    if ust: Y.kutu(c,0,h-ust,0,ic,k*.9,d,renk,.008)
    for i in range(kan): x=-w/2+k+ic*i/kan; Y.dort('cam_ev',[x,k,.0],[x+ic/kan,k,.0],[x+ic/kan,h-k,.0],[x,h-k,.0],uv=(i/kan,0,(i+1)/kan,1))
pencere('pvc',1.6,1.5,2); pencere('pvc3',2.2,1.5,3); pencere('pvck',.7,.7,1); pencere('fransiz',1.7,2.35,2,renk=(.1,.105,.11),k=.05); pencere('ahsp',.95,1.75,1,renk=(.8,.78,.72),k=.08,ust=.55); pencere('bkapi',1.7,2.2,2)
p('pvc'); 
for ad,w in(('pvc',1.6),('pvc3',2.2)): p(ad); Y.kutu('beton',0,-.03,.06,w+.16,.05,.24,(.9,.9,.88),.008)
p('ahsp'); Y.kutu('boya',0,-.04,.05,1.15,.07,.16,(.75,.73,.66),.01); Y.kutu('boya',0,1.83,.05,1.2,.12,.15,(.75,.73,.66),.015)
for s in(-1,1):   # panjur
    Y.kutu('boya',s*.74,.875,.05,.46,1.75,.035,(1,1,1),.006); [Y.kutu('boya',s*.74,.12+i*.115,.075,.38,.05,.02,(.8,.8,.8)) for i in range(14)]
# balkon: 3 m modul, demir parmaklik / cam parmaklik
p('balkon'); Y.kutu('beton',0,-.08,.6,3,.16,1.2,(.92,.91,.88),.012); [Y.kutu('metal',0,y,1.14,2.96,.04,.04,DEMIR) for y in(.12,1.0)]; [Y.kutu('metal',s*1.46,y,.58,.04,.04,1.12,DEMIR) for y in(.12,1.0) for s in(-1,1)]
for i in range(23): Y.boru('metal',[[-1.43+i*.13,.12,1.14],[-1.43+i*.13,1,1.14]],.009,4,DEMIR,False)
for s in(-1,1): [Y.boru('metal',[[s*1.46,.12,.1+i*.13],[s*1.46,1,.1+i*.13]],.009,4,DEMIR,False) for i in range(8)]
p('balkon_c'); Y.kutu('beton',0,-.08,.6,3,.16,1.2,(.92,.91,.88),.012); Y.kutu('cam',0,.55,1.14,2.9,.9,.014); [Y.kutu('cam',s*1.45,.55,.57,.014,.9,1.1) for s in(-1,1)]; Y.kutu('metal',0,1.03,1.14,2.98,.045,.05,GRI,.008); [Y.kutu('metal',s*1.46,1.03,.57,.05,.045,1.14,GRI,.008) for s in(-1,1)]; [Y.kutu('metal',x,.5,1.14,.04,1.0,.04,GRI) for x in(-1.46,-.5,.5,1.46)]
# kucuk fransiz balkon demiri
p('demir'); [Y.kutu('metal',0,y,.12,1.8,.035,.035,DEMIR) for y in(.1,.95)]; [Y.boru('metal',[[-.85+i*.121,.1,.12],[-.85+i*.121,.95,.12]],.008,4,DEMIR,False) for i in range(15)]; [Y.kutu('metal',s*.88,.52,.06,.03,.9,.14,DEMIR) for s in(-1,1)]
# camasir ipi
p('camasir'); [Y.boru('metal',[[-1.4,0,z],[-.7,-.05,z],[0,-.07,z],[.7,-.05,z],[1.4,0,z]],.004,3,GRI,False) for z in(0,.22)]; [Y.kutu('metal',s*1.42,0,.05,.03,.03,.5,DEMIR) for s in(-1,1)]
for z in(0,.22):
    x=-1.3
    while x<1.05: w=rn.uniform(.25,.55); h=rn.uniform(.35,.8); c=rn.choice([(.85,.85,.82),(.6,.15,.12),(.15,.25,.45),(.85,.7,.3),(.35,.5,.4),(.8,.5,.55)]); P=[[x,-.05,z],[x+w,-.05,z]]; Y.dort('2kumas',[x,-.05-h,z+.03],[x+w,-.05-h,z+.02],[x+w,-.05,z],[x,-.05,z],renk=c); x+=w+rn.uniform(.05,.2)
# cati
p('gunes'); [Y.boru('metal',[[s*.85,0,-.9],[s*.85,1.35,-.9]],.025,5,GRI) for s in(-1,1)]; [Y.boru('metal',[[s*.85,.12,.75],[s*.85,1.2,-.85]],.025,5,GRI) for s in(-1,1)]; R=.3
Y.dort('boya',[-.95,.18,.72],[.95,.18,.72],[.95,1.2,-.72],[-.95,1.2,-.72],renk=(.012,.018,.035)); Y.dort('boya',[.95,.16,.72],[-.95,.16,.72],[-.95,1.18,-.72],[.95,1.18,-.72],renk=(.3,.3,.3)); [Y.boru('metal',a,.02,4,GRI) for a in([[-.95,.18,.72],[.95,.18,.72]],[[-.95,1.2,-.72],[.95,1.2,-.72]],[[-.95,.18,.72],[-.95,1.2,-.72]],[[.95,.18,.72],[.95,1.2,-.72]],[[0,.18,.72],[0,1.2,-.72]])]
Y.boru('boya',[[-.92,1.55,-.95],[-.88,1.55,-.95],[.88,1.55,-.95],[.92,1.55,-.95]],[.2,R,R,.2],16,(.82,.83,.84))
p('depo'); Y.torna('boya',[(.0,.25),(.55,.25),(.58,.3),(.58,1.3),(.52,1.42),(.2,1.5),(.2,1.56),(0,1.56)],20,renk=(.85,.86,.86)); [Y.boru('metal',[[a*.4,0,b*.4],[a*.4,.26,b*.4]],.03,4,GRI) for a in(-1,1) for b in(-1,1)]
p('canak'); Y.boru('metal',[[0,0,0],[0,.55,0],[0,.6,.12]],.02,6,GRI); Y.yer(0,.65,.15,0,np.array([[1,0,0],[0,math.cos(1.05),-math.sin(1.05)],[0,math.sin(1.05),math.cos(1.05)]])); Y.torna('2boya',[(0,0),(.15,.012),(.3,.05),(.42,.105)],20,renk=(.8,.8,.78)); Y.boru('metal',[[0,.02,.36],[0,.42,.02]],.008,4,GRI); Y.kutu('boya',0,.43,0,.06,.09,.06,(.7,.7,.7)); Y.yer()
p('anten'); Y.boru('metal',[[0,0,0],[0,2.4,0]],.018,5,GRI); Y.boru('metal',[[0,2.3,-.6],[0,2.3,.6]],.01,4,GRI); [Y.boru('metal',[[-.4+abs(i)*.03,2.3,i*.15],[.4-abs(i)*.03,2.3,i*.15]],.006,3,GRI,False) for i in range(-4,5)]
p('baca_t'); Y.kutu('tugla1',0,.7,0,.6,1.4,.6); Y.kutu('beton',0,1.44,0,.74,.1,.74,pah=.015); [Y.torna('kiremit_d',[(.09,1.48),(.09,1.75),(.11,1.78)],10,x,0,0) for x in(-.16,.16)]
p('havaland'); Y.kutu('metal',0,.55,0,1.6,1,1.1,(.62,.64,.65),.02); Y.kutu('metal',0,.55,.56,1.3,.75,.02,(.12,.12,.13)); [Y.kutu('metal',0,.25+i*.1,.575,1.3,.03,.02,(.5,.5,.5)) for i in range(8)]; Y.torna('metal',[(.38,1.05),(.38,1.13),(.33,1.13)],20,renk=(.3,.3,.3))
# sokak: dubalar, direkler, isiklar
p('baba'); Y.torna('metal',[(.075,0),(.075,.06),(.055,.08),(.05,.6),(.07,.63),(.07,.67),(.055,.7),(.062,.76),(.04,.83),(0,.85)],14,renk=DEMIR)
p('iskbaba'); Y.torna('metal',[(.24,0),(.24,.05),(.14,.1),(.13,.32),(.25,.42),(.25,.5),(.18,.58),(0,.6)],18,renk=(.05,.05,.05))
def isikli(ad,b):   # trafik isigi
    p(ad); Y.boru('metal',[[0,0,0],[0,.9,0]],.09,10,DEMIR); Y.boru('metal',[[0,.9,0],[0,3.4+b,0]],.055,10,DEMIR)
    if b: Y.boru('metal',[[0,4.7,0],[-1.2,5.1,0],[-3.6,5.2,0]],[.055,.045,.04],8,DEMIR)
    for x,y in([(0,2.45)] if not b else [(0,2.45),(-3.4,4.45)]): Y.kutu('boya',x,y+.45,.12,.3,.95,.2,(.03,.03,.03),.03); [Y.boru('boya',[[x,y+.15+i*.3,.2],[x,y+.15+i*.3,.36]],.13,12,(.03,.03,.03),False) for i in range(3)]
isikli('trafik',0); isikli('trafik_b',1.6)
for i,(ad,c) in enumerate((('isk_k',(1,.05,.03)),('isk_s',(1,.55,.04)),('isk_y',(.05,1,.35)))): p(ad); Y.boru('isik',[[0,0,.2],[0,0,.225]],.115,14,c)
p('tramdirek'); Y.boru('metal',[[0,0,0],[0,.35,0]],.16,12,DEMIR); Y.boru('metal',[[0,.35,0],[0,7,0]],[.1,.07],12,DEMIR); Y.torna('metal',[(.1,7),(.12,7.05),(.06,7.2),(0,7.35)],10,renk=DEMIR); [Y.boru('metal',[[0,6.2,0],[0,6.3,s*3.2]],.03,6,DEMIR) for s in(1,)]; Y.boru('metal',[[0,7,0],[0,6.35,2.6]],.012,4,DEMIR,False)
def lamba(ad,kol):
    p(ad); Y.torna('metal',[(.2,0),(.2,.12),(.13,.2),(.12,.75),(.15,.8),(.08,.9),(.065,3),(.055,5.2),(.075,5.25),(.05,5.35)],14,renk=DEMIR)
    for s in kol: Y.boru('metal',[[0,5.1,0],[s*.35,5.45,0],[s*.8,5.5,0],[s*.95,5.35,0]],[.035,.032,.03,.028],8,DEMIR); Y.torna('metal',[(.24,4.98),(.2,5.15),(.09,5.26),(.05,5.36),(0,5.38)],16,s*.95,0,0,DEMIR); Y.torna('isik_l',[(0,4.86),(.1,4.88),(.17,4.94),(.2,5.0)],14,s*.95,0,0,(1,.72,.4))
lamba('lamba_c',(-1,1)); lamba('lamba_t',(1,))
p('sokaklev'); Y.boru('metal',[[0,0,0],[0,2.9,0]],.035,8,GRI)
for i in range(8): p(f'sokak{i}'); Y.kutu('metal',0,0,0,.94,.24,.02,GRI); Y.dort('tabela',[-.46,-.115,.012],[.46,-.115,.012],[.46,.115,.012],[-.46,.115,.012],uv=UV[f'sokak{i}']); Y.dort('tabela',[.46,-.115,-.012],[-.46,-.115,-.012],[-.46,.115,-.012],[.46,.115,-.012],uv=UV[f'sokak{i}'])
for k in('dur','park','yaya','hiz','durak'):
    p('lv_'+k); Y.boru('metal',[[0,0,0],[0,2.75,0]],.03,8,GRI); n=8 if k=='dur' else 24 if k=='hiz' else 4; r=.36; a0=pi/8 if n==8 else 0 if n==24 else pi/4; q=[[math.sin(a0+2*pi*i/n)*r,2.45+math.cos(a0+2*pi*i/n)*r] for i in range(n)]; u=UV['lv_'+k]; cv=lambda x,y:[u[0]+(x/(r*(2 if n!=4 else 1.4142))+.5)*(u[2]-u[0]),u[1]+(.5-(y-2.45)/(r*(2 if n!=4 else 1.4142)))*(u[3]-u[1])]
    q=q[::-1]; Y.ham('tabela',[[x,y,.045] for x,y in q],[[0,0,1]]*n,[cv(x,y) for x,y in q],[x for j in range(1,n-1) for x in(0,j,j+1)]); Y.ham('metal',[[x,y,.035] for x,y in q[::-1]],[[0,0,-1]]*n,q,[x for j in range(1,n-1) for x in(0,j,j+1)],GRI)
# durak, reklam panosu, bilbord, afis silindiri, bufe
p('durak'); [Y.boru('metal',[[x,0,z],[x,2.5,z]],.04,8,DEMIR) for x in(-2.4,0,2.4) for z in(-.6,)]; Y.kutu('metal',0,2.55,-.05,5.2,.1,1.6,(.12,.13,.14),.02); [Y.kutu('cam',x,1.3,-.6,2.3,2,.012) for x in(-1.2,1.2)]; Y.kutu('cam',-2.45,1.3,0,.012,2,1.1); Y.kutu('ahsap_b',-.4,.45,-.3,3,.05,.4,(1,1,1),.01); [Y.kutu('metal',x,.22,-.3,.06,.44,.34,DEMIR) for x in(-1.6,.8)]; Y.kutu('metal',2.45,1.25,0,.14,2.1,1.15,(.1,.1,.11),.02)
for s in(1,-1): Y.dort('tabela_i',[2.45+s*.075,.3,s*.5],[2.45+s*.075,.3,-s*.5],[2.45+s*.075,2.2,-s*.5],[2.45+s*.075,2.2,s*.5],uv=UV['afis2' if s>0 else 'afis3'])
Y.kutu('isik',0,2.48,0,4.6,.03,.08,(1,.95,.85))
for i in range(4): p(f'bilbord{i}'); Y.kutu('metal',0,2,0,8.4,4.3,.25,(.12,.125,.13),.03); Y.dort('tabela_i',[-4.05,0,.14],[4.05,0,.14],[4.05,4,.14],[-4.05,4,.14],uv=UV[f'pano{i}']); [Y.kutu('metal',x,-1,-.2,.18,2.4,.18,(.12,.125,.13)) for x in(-3,0,3)]
p('silindir'); Y.torna('boya',[(.72,0),(.72,.3),(.62,.36),(.62,2.5),(.75,2.56),(.75,2.75),(.5,3.0),(.2,3.35),(.06,3.45),(0,3.7)],28,renk=(.03,.09,.07))
for i in range(6):
    a=i*pi/3; Y.yer(math.sin(a)*.0,0,0,a); m=6; u=UV[f'afis{[0,3,4,2,7,1][i]}']
    for j in range(m): b0,b1=(-.5+j/m)*.98*pi/3,(-.5+(j+1)/m)*.98*pi/3; q=.635; Y.dort('tabela',[math.sin(b0)*q,.5,math.cos(b0)*q],[math.sin(b1)*q,.5,math.cos(b1)*q],[math.sin(b1)*q,2.38,math.cos(b1)*q],[math.sin(b0)*q,2.38,math.cos(b0)*q],uv=(u[0]+(u[2]-u[0])*j/m,u[1],u[0]+(u[2]-u[0])*(j+1)/m,u[3]))
def bufe(ad,t,c):
    p(ad); Y.kutu('boya',0,.55,0,2.8,1.1,2.2,c,.02); Y.kutu('boya',0,2.62,0,3.1,.45,2.5,c,.03); [Y.kutu('boya',a*1.35,1.75,b*1.05,.1,1.3,.1,c) for a in(-1,1) for b in(-1,1)]; Y.kutu('boya',0,1.75,-1.06,2.7,1.3,.04,(.5,.48,.45)); Y.dort('tabela',[1.3,1.12,-1.03+.0],[-1.3,1.12,-1.03],[-1.3,2.38,-1.03],[1.3,2.38,-1.03],uv=UV['raf_kutu']); Y.dort('tabela',[-1.3,1.12,-1.02],[1.3,1.12,-1.02],[1.3,2.38,-1.02],[-1.3,2.38,-1.02],uv=UV['raf_sise'])
    Y.kutu('ahsap_b',0,1.13,.95,2.9,.06,.7,(1,1,1),.01); Y.kutu('isik',0,2.38,0,1.6,.03,.12,(1,.9,.7)); u=UV[f'tab{t}']; Y.dort('tabela_i',[-1.5,2.44,1.262],[1.5,2.44,1.262],[1.5,2.8,1.262],[-1.5,2.8,1.262],uv=u); Y.dort('2tente',[-1.5,2.2,2.2],[1.5,2.2,2.2],[1.5,2.42,1.25],[-1.5,2.42,1.25],uv=[[0,2],[3,2],[3,0],[0,0]],renk=c)
bufe('bufe1',38,(.55,.09,.05)); bufe('bufe2',12,(.62,.38,.14)); bufe('bufe3',3,(.1,.25,.2))
p('semsiye'); Y.boru('metal',[[0,0,0],[0,2.55,0]],.025,8,(.6,.6,.58)); Y.torna('beton',[(.28,0),(.28,.07),(.05,.1)],14); n=8
for i in range(n): a,b=2*pi*i/n,2*pi*(i+1)/n; P0,P1=[math.sin(a)*1.45,2.12,math.cos(a)*1.45],[math.sin(b)*1.45,2.12,math.cos(b)*1.45]; Y.ham('2kumas',[P0,P1,[0,2.6,0]],[[math.sin((a+b)/2)*.35,.93,math.cos((a+b)/2)*.35]]*3,[[0,1],[1,1],[.5,0]],[0,1,2]); Y.dort('2kumas',[P0[0],1.95,P0[2]],[P1[0],1.95,P1[2]],P1,P0)
def tente(ad,w):
    p(ad); Y.dort('2tente',[-w/2,-.55,1.35],[w/2,-.55,1.35],[w/2,0,0],[-w/2,0,0],uv=[[0,1.4],[w,1.4],[w,0],[0,0]]); Y.dort('2tente',[-w/2,-.8,1.36],[w/2,-.8,1.36],[w/2,-.55,1.35],[-w/2,-.55,1.35],uv=[[0,1.7],[w,1.7],[w,1.4],[0,1.4]]); [Y.boru('metal',[[s*w/2*.97,-.75,.03],[s*w/2*.97,-.56,1.33]],.015,5,GRI) for s in(-1,1)]
tente('tente3',3); tente('tente5',5)
p('tezgah'); Y.kutu('ahsap_b',0,.75,0,2.3,.05,1.1,(1,1,1),.01); Y.kutu('2kumas',0,.45,.56,2.3,.6,.01,(.2,.4,.25)); [Y.kutu('ahsap_b',a*1.08,1.15,b*.5,.06,2.3,.06,(.8,.8,.8)) for a in(-1,1) for b in(-1,1)]; Y.dort('2tente',[-1.35,2.05,.95],[1.35,2.05,.95],[1.35,2.45,-.75],[-1.35,2.45,-.75],uv=[[0,1.8],[2.7,1.8],[2.7,0],[0,0]])
for i in range(4): Y.kutu('ahsap_b',-.84+i*.56,.87,.1,.52,.2,.75,(.75,.7,.6),.006); 
p('ampul'); [Y.boru('metal',[[i*1.0,-.12*0,0],[i+1,0,0]],.006,3,(.05,.05,.05),False) for i in range(1)]; [Y.torna('isik_l',[(0,-.2),(.035,-.17),(.04,-.13),(.02,-.07)],8,x,0,0,(1,.7,.35)) for x in(.25,.75)]
p('bayrak'); Y.boru('metal',[[0,0,0],[0,9,0]],[.07,.045],10,(.75,.75,.75)); Y.torna('metal',[(0,9),(.09,9.06),(0,9.16)],10,renk=(.8,.65,.2))
p('cicek'); Y.torna('beton',[(.42,0),(.5,.1),(.55,.45),(.62,.5),(.62,.56),(.5,.55),(.45,.48),(0,.48)],18,renk=(.8,.78,.72))
p('konteyner'); Y.kutu('metal',0,.75,0,1.9,1.1,1.05,(.13,.22,.17),.03); Y.kutu('boya',0,1.36,0,1.96,.12,1.12,(.05,.06,.06),.03); [Y.boru('boya',[[a*.7,.1,b*.4-.04],[a*.7,.1,b*.4+.04]],.1,10,(.03,.03,.03)) for a in(-1,1) for b in(-1,1)]
p('koni'); Y.torna('boya',[(.17,.03),(.12,.22)],14,renk=(1,.25,.05)); Y.torna('boya',[(.12,.22),(.09,.34)],14,renk=(.95,.95,.95)); Y.torna('boya',[(.09,.34),(.035,.6),(0,.6)],14,renk=(1,.25,.05)); Y.kutu('boya',0,.015,0,.4,.03,.4,(.9,.2,.04))
p('cit'); Y.kutu('oluklu',0,1.1,0,3,2.2,.05,(.55,.72,.8)); [Y.kutu('metal',x,1.15,-.05,.06,2.3,.06,GRI) for x in(-1.5,)]
p('sadirvan'); Y.torna('tas3',[(2.4,0),(2.4,.15),(2.1,.15),(2.1,.3),(1.5,.3),(1.5,1.1),(1.55,1.15),(1.35,1.15),(1.35,.95),(0,.95)],16); [Y.boru('tas3',[[math.sin(a)*2.2,.15,math.cos(a)*2.2],[math.sin(a)*2.2,2.7,math.cos(a)*2.2]],.09,10) for a in[i*pi/4 for i in range(8)]]; Y.torna('ahsap_b',[(2.7,2.68),(2.75,2.85),(2.4,2.9)],16); Y.torna('kursun',[(2.85,2.85),(2.4,3.3),(1.6,3.75),(.8,4.0),(0,4.1)],32); Y.torna('metal',[(.05,4.08),(.12,4.25),(.03,4.4),(.07,4.5),(0,4.8)],10,renk=(.8,.6,.15))
p('kamelya'); [Y.boru('ahsap_b',[[math.sin(a)*2.3,0,math.cos(a)*2.3],[math.sin(a)*2.3,2.5,math.cos(a)*2.3]],.08,8) for a in[pi/6+i*pi/3 for i in range(6)]]; Y.torna('ahsap_b',[(2.6,0),(2.6,.14),(0,.14)],6,a0=pi/6,a1=pi/6+2*pi); Y.torna('kiremit',[(3.1,2.45),(0,4.0)],6,a0=pi/6,a1=pi/6+2*pi); Y.torna('ahsap_b',[(3.0,2.45),(0,2.5)][::-1],6,a0=pi/6,a1=pi/6+2*pi)
[Y.kutu('ahsap_b',math.sin(a)*2.0,.9,math.cos(a)*2.0,1.9,.07,.07,a=a) for a in[i*pi/3 for i in range(1,6)]]
# tekne ve iskele isleri
def govde(L,W,hz,c,n=18,mat='boya',alt=(.35,.06,.05)):
    pr=[]; k=9
    for i in range(n+1):
        s=i/n; z=(s-.5)*L; w=W/2*min(1,(math.sin(min(1,(1-s)*2.1)*pi/2))**.75)*(.86+.14*min(1,s*4)); sh=hz*(1+.35*max(0,(s-.55)/.45)**2)
        pr.append([[math.copysign(abs(math.cos(t))**.55,math.cos(t))*w*1.0,sh-(math.sin(t)**.8)*sh*1.0*(1 if s<.93 else .9),z] for t in[pi*j/(k-1) for j in range(k)]])
    P=A(pr); 
    for i in range(n):
        for j in range(k-1): Y.dort(mat,P[i][j],P[i][j+1],P[i+1][j+1],P[i+1][j],renk=c if min(P[i][j][1],P[i][j+1][1])>hz*.22 else alt)
        Y.dort('ahsap_b',P[i][k-1]*[1,.9,1],P[i][0]*[1,.9,1],P[i+1][0]*[1,.9,1],P[i+1][k-1]*[1,.9,1])
        for j,sg in((0,1),(k-1,-1)): Y.boru('ahsap_b',[P[i][j],P[i+1][j]],.035,5,kapak=False)
    for j in range(k-1): Y.dort(mat,P[0][j+1],P[0][j],A([0,hz*.6,-L/2]),A([0,hz*.6,-L/2]),renk=c)
def ters():   # govde yuzleri disa baksin
    pass
p('kayik'); govde(4.6,1.7,.75,(.75,.74,.7)); [Y.kutu('ahsap_b',0,.5,z,1.35,.05,.28) for z in(-1.2,0,1.0)]; Y.kutu('boya',0,.7,-2.42,.3,.5,.25,(.05,.05,.06),.03)
p('tekne'); govde(9,3,1.35,(.12,.3,.42)); Y.kutu('boya',0,2.1,-.8,1.9,1.7,2.4,(.86,.85,.8),.05); Y.kutu('boya',0,3.0,-.8,2.2,.1,2.8,(.12,.3,.42),.03); [Y.dort('cam_ev',*q,uv=(0,0,1,1)) for q in(([-.8,2.05,.42],[.8,2.05,.42],[.8,2.75,.42],[-.8,2.75,.42]),([.96,2.05,.2],[.96,2.05,-1.7],[.96,2.75,-1.7],[.96,2.75,.2]),([-.96,2.05,-1.7],[-.96,2.05,.2],[-.96,2.75,.2],[-.96,2.75,-1.7]))]; Y.boru('ahsap_b',[[0,3,-1],[0,6,-1.1]],.05,6); [Y.boru('metal',[[0,5.8,-1.1],[0,1.7,z]],.008,3,DEMIR,False) for z in(4.2,-4.3)]
p('vapur'); L=34; govde(L,8,2.6,(.05,.06,.07),24); Y.kutu('boya',0,2.75,-1,7.6,.35,29,(.86,.85,.8),.05); Y.kutu('boya',0,4.1,-1.5,6.6,2.5,24,(.88,.87,.82),.05); Y.kutu('ahsap_b',0,5.42,-1.5,7.8,.14,28,pah=.02); Y.kutu('boya',0,6.6,-1.5,5.6,2.3,18,(.88,.87,.82),.05); Y.kutu('boya',0,7.85,-1.5,7,.16,22,(.86,.85,.8),.03); Y.kutu('boya',0,8.9,6,4.4,2,3.2,(.88,.87,.82),.05); Y.kutu('boya',0,9.98,6,5,.14,4,(.86,.85,.8),.03)
for s in(-1,1):
    [Y.dort('cam_ev',[s*3.32,3.5,-1.5+s*(k+.85)],[s*3.32,3.5,-1.5+s*(k-.85)],[s*3.32,4.9,-1.5+s*(k-.85)],[s*3.32,4.9,-1.5+s*(k+.85)],uv=(0,0,1,1)) for k in range(-10,11,2)]; [Y.dort('cam_ev',[s*2.82,6.1,-1.5+s*(k+.8)],[s*2.82,6.1,-1.5+s*(k-.8)],[s*2.82,7.3,-1.5+s*(k-.8)],[s*2.82,7.3,-1.5+s*(k+.8)],uv=(0,0,1,1)) for k in range(-8,9,2)]
    for y,x,z0,z1 in((5.5,3.85,-15.4,12.4),(2.95,3.75,-15,13)): Y.boru('boya',[[s*x,y+1,z0],[s*x,y+1,z1]],.035,5,BEYAZ); Y.boru('boya',[[s*x,y+.5,z0],[s*x,y+.5,z1]],.02,4,BEYAZ); [Y.boru('boya',[[s*x,y,z0+(z1-z0)*i/18],[s*x,y+1,z0+(z1-z0)*i/18]],.025,4,BEYAZ,False) for i in range(19)]
[Y.dort('cam_ev',[x-.7,8.7,7.62],[x+.7,8.7,7.62],[x+.7,9.6,7.62],[x-.7,9.6,7.62],uv=(0,0,1,1)) for x in(-1.45,0,1.45)]; Y.torna('boya',[(1.05,7.9),(1.0,10.6)],20,0,0,-3,(.75,.55,.12)); Y.torna('boya',[(1.0,10.6),(.98,11.6),(.8,11.6),(0,11.3)],20,0,0,-3,(.04,.04,.045)); [Y.boru('boya',[[0,7.9,z],[0,14,z-.3]],.06,6,BEYAZ) for z in(9,-10)]
p('samandr'); Y.torna('boya',[(0,-.2),(.32,-.1),(.4,.15),(.32,.4),(0,.5)],14,renk=(.85,.2,.05))
p('babatas'); Y.kutu('tas3',0,.35,0,.4,.7,.4,pah=.03); Y.torna('tas3',[(.2,.7),(.23,.8),(.12,.95),(0,.98)],12)
# marti
p('marti'); Y.boru('boya',[[0,0,-.22],[0,.01,-.1],[0,.015,.05],[0,.02,.17],[0,.02,.24]],[.01,.06,.075,.045,.01],8,(.9,.9,.9))
for s in(1,-1): Y.dort('2boya',[0,.03,.1],[0,.03,-.07],[s*.32,.12,-.06],[s*.32,.12,.08],renk=(.82,.84,.86)); Y.dort('2boya',[s*.32,.12,.08],[s*.32,.12,-.06],[s*.72,.06,-.16],[s*.72,.06,-.12],renk=(.35,.36,.38))
# kule vinc
p('vinc')
def kafes(a,b,w,k):
    a,b=A(a,float),A(b,float); L=np.linalg.norm(b-a); n=int(L/k); d=(b-a)/L; e=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); e/=np.linalg.norm(e); f=np.cross(d,e); q=[(e+f)*w/2,(e-f)*w/2,(-e-f)*w/2,(f-e)*w/2]
    for c in q: Y.boru('metal',[a+c,b+c],w*.055,4,(.85,.55,.05),False)
    for i in range(n):
        for j in range(4): u,v=a+d*L*i/n,a+d*L*(i+1)/n; Y.boru('metal',[u+q[j],v+q[(j+1)%4]],w*.028,3,(.85,.55,.05),False)
kafes([0,0,0],[0,34,0],1.5,1.5); kafes([0,34.6,-9],[0,34.6,28],1.1,1.4); kafes([0,34,0],[0,39,0],1,1.2); Y.kutu('metal',1.2,33.4,.8,1.3,1.8,1.6,(.8,.8,.78),.04); Y.kutu('beton',0,33.7,-8,1.6,1.8,2); [Y.boru('metal',[[0,39,0],[0,35.1,z]],.03,4,DEMIR,False) for z in(-8.5,14,25)]; Y.boru('metal',[[0,34,18],[0,21,18]],.02,4,DEMIR,False); Y.kutu('metal',0,20.8,18,.3,.4,.3,(.8,.5,.05)); Y.kutu('beton',0,.3,0,4,.6,4)
# --- agaclar
def dal(p0,yon,L,r,der,uc,mat='kabuk',egil=.0,n=4):
    P=[A(p0,float)]; d=A(yon,float); d/=np.linalg.norm(d); R=[r]
    for i in range(n): d=d+A([rn.uniform(-.16,.16),rn.uniform(-.05,.14)+egil,rn.uniform(-.16,.16)]); d/=np.linalg.norm(d); P.append(P[-1]+d*L/n); R.append(r*(1-.55*(i+1)/n))
    Y.boru(mat,P,R,max(4,int(5+r*30)) if der<3 else 4,kapak=False)
    if der>=2: uc.append((P[-1],d)); uc.append((P[-2],d))
    if der>=3 or r<.016: return
    k=rn.randint(3,4) if der else 8
    for j in range(k):
        t=(rn.uniform(.5,1) if der else .52+.48*(1-j/k)) if j else 1; q=P[0]+(P[-1]-P[0])*0; x=t*n; i=min(n-1,int(x)); q=P[i]+(P[i+1]-P[i])*(x-i); a=2*pi*(j/k)+rn.uniform(-.4,.4); y=A([math.cos(a),rn.uniform(.1,.9) if der==0 else rn.uniform(-.05,.7),math.sin(a)]); dal(q,d*.45+y,L*rn.uniform(.62,.82),R[i]*.62,der+1,uc,mat,egil,3)
def yapraklar(uc,s,adet,m,mat,yay=.35,koyu=.5):
    pts=A([u[0] for u in uc]); mrk=pts.mean(0); ry=np.linalg.norm(pts-mrk,axis=1).max()
    for q,d in uc:
        for _ in range(adet):
            o=A([rn.gauss(0,yay),rn.gauss(0,yay*.8),rn.gauss(0,yay)]); c=q+o; dis=(c-mrk)/ry; b=s*rn.uniform(.75,1.25); n=dis+A([rn.uniform(-.7,.7),rn.uniform(-.1,.9),rn.uniform(-.7,.7)]); n/=np.linalg.norm(n); e=np.cross(n,[rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-1,1)]); e/=np.linalg.norm(e); f=np.cross(n,e); w=min(1.1,koyu+.6*min(1,np.linalg.norm(dis))*(.6+.4*max(-.5,min(1,dis[1]+.4)))); N=[]
            P=[c-e*b/2-f*b/2,c+e*b/2-f*b/2,c+e*b/2+f*b/2,c-e*b/2+f*b/2]
            for z in P: k=(z-mrk)/ry; k=k/ (np.linalg.norm(k)+1e-6)*.8+A([0,.35,0]); N.append(k/np.linalg.norm(k))
            Y.ham(mat,P,N,[[0,1],[1,1],[1,0],[0,0]],[0,1,2,0,2,3],[w*rn.uniform(.9,1.08),w,w*rn.uniform(.85,1.05)])
def agac(ad,h,r,s,adet,mat,egil=0,yay=.35):
    p(ad); uc=[]; dal([0,-.1,0],[rn.uniform(-.06,.06),1,rn.uniform(-.06,.06)],h,r,0,uc,egil=egil); yapraklar(uc,s,adet,1,mat,yay); print(ad,len(uc),sum(len(q[4]) for (a,_),l in Y.v.items() if a==ad for q in l))
agac('cinar1',3.5,.21,.95,3,'2yaprak',yay=.45); agac('cinar2',3.1,.18,.9,3,'2yaprak',.04,.45); agac('cinar3',4.6,.3,1.2,3,'2yaprak',yay=.55); agac('erguvan1',2.3,.13,.66,3,'2cicek',.02,.36); agac('erguvan2',2.6,.14,.7,3,'2cicek',.03,.36)
p('servi'); Y.boru('kabuk',[[0,-.1,0],[0,2,0],[0,8,0]],[.17,.13,.03],8)
for i in range(230): t=rn.random()**.8; y=.7+t*8.3; rr=(.95*(1-t)**.7+.08)*min(1,(y-.3)/1.2); a=rn.uniform(0,2*pi); q=A([math.cos(a)*rr*.75,y,math.sin(a)*rr*.75]); n=A([math.cos(a),.35,math.sin(a)]); n/=np.linalg.norm(n); e=np.cross([0,1,0],n); e/=np.linalg.norm(e); f=np.cross(n,e)*1.35; b=.72; w=rn.uniform(.32,.55); Y.ham('2yaprak',[q-e*b/2-f*b/2,q+e*b/2-f*b/2,q+e*b/2+f*b/2,q-e*b/2+f*b/2],[n]*4,[[0,1],[1,1],[1,0],[0,0]],[0,1,2,0,2,3],[w*.75,w,w*.85])
p('cali'); 
for i in range(38): a=rn.uniform(0,2*pi); t=rn.uniform(.1,1); q=A([math.cos(a)*.42*t,.3+.4*rn.random()*(1.2-t),math.sin(a)*.42*t]); n=q-A([0,.1,0]); n/=np.linalg.norm(n); e=np.cross(n,[rn.uniform(-1,1),1,rn.uniform(-1,1)]); e/=np.linalg.norm(e); f=np.cross(n,e); b=.55; w=rn.uniform(.55,1); Y.ham('2yaprak',[q-e*b/2-f*b/2,q+e*b/2-f*b/2,q+e*b/2+f*b/2,q-e*b/2+f*b/2],[n]*4,[[0,1],[1,1],[1,0],[0,0]],[0,1,2,0,2,3],[w,w,w])
g=Glb(); boy={}
for ad in Y.parcalar(): t=Y.topla(ad); g.dugum(ad,t); P=np.vstack([d['p'] for _,d in t]); boy[ad]=[round(float(x),2) for x in P.max(0)-P.min(0)]
g.yaz(H+'/parca.glb'); json.dump(boy,open(H+'/parca.json','w')); print(len(boy),'parca',os.path.getsize(H+'/parca.glb')//1024,'KB',[m['name'] for m in g.mat])
