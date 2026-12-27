# Pisirilen ve taranmis dokulari oyunun kullandigi kucuk dosyalara cevirir. kullanim: paket.py <polyhaven klasoru> <hedef>
import sys,json,struct,base64
import numpy as np
from PIL import Image,ImageFilter
P,H=sys.argv[1:3]
def ac(f,b,m='RGB'):
    x=Image.open(f)
    if x.mode.startswith('I'): x=Image.fromarray((np.asarray(x).astype(np.float32)/257).clip(0,255).astype(np.uint8))
    return np.asarray(x.convert(m).resize((b,b) if isinstance(b,int) else b,Image.LANCZOS)).astype(np.float32)/255
def yaz(a,ad,q):
    Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/{ad}.avif',quality=q,subsampling='4:4:4',speed=6)
def nr(n,r): return np.dstack([n[...,0],n[...,1],r])
def esitle(h): lo,hi=np.percentile(h,[1,99]); return ((h-lo)/(hi-lo)).clip(0,1)
def doku(k,ad,b,q=52,qn=50,yuk=False):
    import glob; f=lambda t:glob.glob(f'{P}/t/{k}_{t}.*')[0]
    arm=ac(f('arm'),b); yaz(ac(f('diff'),b)*(.45+.55*arm[...,:1]),ad+'_r',q); yaz(nr(ac(f('nor'),b),arm[...,1]),ad+'_n',qn)
    if yuk: yaz(esitle(ac(f('disp'),b//2,'L')),ad+'_h',60)
for k,a in (('forrest_ground_01','y_cim'),('forest_ground_04','y_orman'),('coast_sand_01','y_kum'),('rocky_trail','y_yol'),('mossy_rock','y_kaya')): doku(k,a,1024,yuk=True)
for k,a in (('pine_bark','camkabuk'),('bark_brown_02','kabuk'),('palm_tree_bark','palmkabuk'),('painted_plaster_wall','siva'),('rock_wall_08','duvar'),('rough_linen','kumas'),('brown_leather','deri')): doku(k,a,512)
for a in('kaya1','kaya2','kaya3','kutuk','fener'):
    b=Image.open(f'out/{a}_NORMAL.png').size[0]; f=lambda t,m='RGB':ac(f'out/{a}_{t}.png',b,m)
    yaz(f('DIFFUSE')*(.35+.65*f('AO','L')[...,None]),a+'_r',58); yaz(nr(f('NORMAL'),f('ROUGHNESS','L')),a+'_n',55)
    d=open(f'out/{a}.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); bn=d[28+n:]; pr=j['meshes'][0]['primitives'][0]; T={5123:np.uint16,5125:np.uint32,5126:np.float32}; S={'SCALAR':1,'VEC2':2,'VEC3':3}
    def ak(i): c=j['accessors'][i];v=j['bufferViews'][c['bufferView']];o=v.get('byteOffset',0)+c.get('byteOffset',0); return np.frombuffer(bn,T[c['componentType']],c['count']*S[c['type']],o)
    e=lambda x:base64.b64encode(x.tobytes()).decode()
    json.dump({'p':e(ak(pr['attributes']['POSITION'])),'n':e(ak(pr['attributes']['NORMAL'])),'u':e(ak(pr['attributes']['TEXCOORD_0'])),'i':e(ak(pr['indices']).astype(np.uint16))},open(f'{H}/{a}.json','w')); print(a,len(ak(pr['indices']))//3)
def kart(c,a,n,ad,q=55):
    # saydam kenarlarda siyah halka olmasin: rengi disari tasir
    al=(a>.5).astype(np.float32); r,m=c*al[...,None],al.copy()
    for s in(2,4,8,16,32,64):
        bl=lambda x:np.asarray(Image.fromarray((x*255).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(np.float32)/255
        br,bm=bl(r),bl(m); g=(m<.5)&(bm>.02); r[g]=(br/np.maximum(bm,.01)[...,None])[g]; m[g]=1
    yaz(np.dstack([r,a]),ad+'_r',q)
    if n is not None: k=al[...,None]; yaz(n*k+np.array([.5,.5,1])*(1-k),ad+'_n',50)
for a in('cam','yaprak','palm'):
    b=Image.open(f'out/{a}_renk.png').size; c=ac(f'out/{a}_renk.png',b,'RGBA'); z=ac(f'out/{a}_ao.png',b,'RGBA'); n=ac(f'out/{a}_normal.png',b,'RGBA')
    al=c[...,3]; k=np.maximum(al,.01)[...,None]; h=(z[...,:1]/k).clip(0,1); u=al>.5; lo,hi=np.percentile(h[...,0][u],[3,90]); ao=.4+.6*((h-lo)/(hi-lo)).clip(0,1)
    kart((c[...,:3]/k).clip(0,1)*ao,al,(n[...,:3]/k).clip(0,1),a)
g=lambda k,t,m:ac(f'{P}/c/{k}_{t}.png',1024,m)
def kes(k,x0,y0,x1,y1,b): # 280x266 onizleme koordinati
    q=lambda v:Image.fromarray((v[int(y0/266*1024):int(y1/266*1024),int(x0/280*1024):int(x1/280*1024)]*255).astype(np.uint8)).resize(b,Image.LANCZOS)
    return np.asarray(q(g(k,'Diffuse','RGB')))/255.,np.asarray(q(g(k,'Alpha','L')))/255.
ot=[kes('grass_medium_01',*r,(384,256)) for r in((56,196,143,231),(168,196,220,226),(62,234,142,256),(166,234,216,261))]
kart(np.vstack([np.hstack([ot[0][0],ot[1][0]]),np.hstack([ot[2][0],ot[3][0]])]).astype(np.float32),np.vstack([np.hstack([ot[0][1],ot[1][1]]),np.hstack([ot[2][1],ot[3][1]])]).astype(np.float32),None,'ot',60)
egr=[kes('fern_02',*r,(160,768)) for r in((22,14,68,254),(86,0,128,202))]
kart(np.hstack([egr[0][0],egr[1][0]]).astype(np.float32),np.hstack([egr[0][1],egr[1][1]]).astype(np.float32),None,'egrelti',55)
cc=[kes('flower_gazania',5,172,90,260,(256,256)),kes('flower_empodium',162,129,212,181,(256,256))]
kart(np.hstack([cc[0][0],cc[1][0]]).astype(np.float32),np.hstack([cc[0][1],cc[1][1]]).astype(np.float32),None,'cicek',55)
