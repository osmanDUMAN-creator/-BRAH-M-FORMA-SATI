# MakeHuman (MPFB) ile CC0 insanlar: govde + kiyafet + sac + iskelet -> tek atlas, sade mesh, 18 kemik
# kullanim: insan.py <ad> <mh sistem varliklari> <cikti>
import bpy,sys,json,base64,glob,traceback
import numpy as np
from PIL import Image
from mathutils import Vector
AD,A,H=sys.argv[-3:]
K={'oyuncu':dict(g=1,y=.5,k=.55,w=.5,b=.55,ten='young_caucasian_male',sac='short02',giy='male_casualsuit05',ayak='shoes05',kas='eyebrow001',r=(0,.9,.1)),
 'adam':dict(g=1,y=.6,k=.5,w=.6,b=.45,ten='middleage_caucasian_male',sac='short04',giy='male_casualsuit03',ayak='shoes01',kas='eyebrow006',r=(.05,.9,.05)),
 'dede':dict(g=1,y=.93,k=.4,w=.65,b=.35,ten='old_caucasian_male',sac='short01',giy='male_casualsuit01',ayak='shoes04',kas='eyebrow008',r=(0,1,0)),
 'usta':dict(g=1,y=.65,k=.6,w=.82,b=.5,ten='middleage_caucasian_male',sac='short03',giy='male_worksuit01',ayak='shoes03',kas='eyebrow010',r=(.1,.8,.1)),
 'bey':dict(g=1,y=.55,k=.5,w=.45,b=.65,ten='young_caucasian_male2',sac='short02',giy='male_elegantsuit01',ayak='shoes03',kas='eyebrow005',r=(.1,.85,.05)),
 'kiz':dict(g=0,y=.45,k=.45,w=.45,b=.5,ten='young_caucasian_female',sac='ponytail01',giy='female_casualsuit01',ayak='shoes06',kas='eyebrow009',r=(.05,.9,.05)),
 'hanim':dict(g=0,y=.6,k=.45,w=.55,b=.5,ten='middleage_caucasian_female',sac='bob01',giy='female_elegantsuit01',ayak='shoes03',kas='eyebrow012',r=(.1,.85,.05))}[AD]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
sc=bpy.context.scene
md={'gender':K['g'],'age':K['y'],'muscle':K['k'],'weight':K['w'],'proportions':.6,'height':K['b'],'cupsize':.45,'firmness':.5,'race':{'asian':K['r'][0],'caucasian':K['r'][1],'african':K['r'][2]}}
ins=HS.create_human(macro_detail_dict=md); rig=HS.add_builtin_rig(ins,'game_engine')
par={'ten':ins}; bul=lambda t,n,u='mhclo':glob.glob(f'{A}/{t}/{n}/*.{u}')[0]
def ek(t,n,tur,k):
    o=HS.add_mhclo_asset(bul(t,n) if tur!='Eyes' else f'{A}/eyes/low-poly/low-poly.mhclo',ins,asset_type=tur,subdiv_levels=0,material_type='MAKESKIN'); par[k]=o
ek('eyes','','Eyes','goz'); ek('eyebrows',K['kas'],'Eyebrows','kas'); ek('hair',K['sac'],'Hair','sac'); ek('clothes',K['giy'],'Clothes','giy'); ek('clothes',K['ayak'],'Clothes','ayak')
bpy.context.view_layer.update(); print('RIG',[b.name for b in rig.data.bones][:60])
def dosya(yol,uz):   # mhmat icinden doku yolu
    d={}
    for s in open(yol,errors='ignore'):
        p=s.split()
        if len(p)>1 and p[0] in('diffuseTexture','normalmapTexture'): d[p[0]]=yol.rsplit('/',1)[0]+'/'+p[1]
    return d
mt={'ten':dosya(bul('skins',K['ten'],'mhmat'),0),'sac':dosya(bul('hair',K['sac'],'mhmat'),0),'giy':dosya(bul('clothes',K['giy'],'mhmat'),0),'ayak':dosya(bul('clothes',K['ayak'],'mhmat'),0),'kas':dosya(bul('eyebrows',K['kas'],'mhmat'),0),'goz':{'diffuseTexture':next(iter(sorted(glob.glob(f'{A}/eyes/materials/brown*.png'))))}}
print('DOKU',{k:[x.split('/')[-1] for x in v.values()] for k,v in mt.items()})
# hucreler: yuz 512, el 256...
HU={'yuz':(0,0,512),'giy':(512,0,512),'sac':(0,512,512),'ayak':(512,512,256),'goz':(768,512,256),'kas':(512,768,256),'el':(768,768,256)}
HED={'ten':1500,'giy':2600,'sac':700,'ayak':500,'goz':140,'kas':60}
KE=['pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r']
def kemik(n):
    b=rig.data.bones.get(n)
    while b and b.name not in KE: b=b.parent
    return KE.index(b.name) if b else 0
dg=bpy.context.evaluated_depsgraph_get(); parc={}
for k,o in par.items():
    # maskeler uygulanmis, iskeletsiz hal
    for m in o.modifiers:
        if m.type=='ARMATURE': m.show_viewport=False
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); q=bpy.data.objects.new('q_'+k,me); q.matrix_world=o.matrix_world
    for g in o.vertex_groups: q.vertex_groups.new(name=g.name)
    sc.collection.objects.link(q); parc[k]=q
yuk=max((parc['sac'].matrix_world@v.co).z for v in parc['sac'].data.vertices); kafa=rig.matrix_world@rig.data.bones['neck_01'].head_local; eller=[rig.matrix_world@rig.data.bones[f'hand_{s}'].head_local for s in 'lr']
import bmesh
def secili(o,hedef):
    for x in sc.objects: x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); print('N',o.name,n)
    if n>hedef: m=o.modifiers.new('d','DECIMATE'); m.ratio=hedef/n; bpy.ops.object.modifier_apply(modifier='d')
b=parc['ten']; W=b.matrix_world; bm=bmesh.new(); bm.from_mesh(b.data)
govde_g=b.vertex_groups.find('body'); dl=bm.verts.layers.deform.active
at=[]
for f in bm.faces:
    c=W@f.calc_center_median(); el=min((c-e).length for e in eller)<.24 and abs(c.x)>min(abs(e.x) for e in eller)-.05
    bilek=K['g']==0 and AD=='kiz' and abs(c.x)>.17 and c.z>.7   # kisa kol: kollar gorunur
    bacak=AD=='hanim' and c.z<.62
    ok=all(govde_g in v[dl] for v in f.verts) if govde_g>=0 else True
    if AD in('usta',): bilek=abs(c.x)>.2 and c.z>.7
    if not ok or not(c.z>kafa.z-.06 or (abs(c.x)<.1 and c.y<kafa.y-.02 and c.z>kafa.z-.2) or el or bilek or bacak): at.append(f)
bmesh.ops.delete(bm,geom=at,context='FACES'); bm.to_mesh(b.data); bm.free()
for k,o in parc.items(): secili(o,HED[k])
VS=[];IX=[];im_r=np.zeros((1024,1024,4),np.float32); im_n=np.zeros((1024,1024,3),np.float32); im_n[...,:2]=.5; im_n[...,2]=.8
def ac(f,m,b,kes=None):
    x=Image.open(f).convert(m)
    if kes: w,h=x.size; x=x.crop((int(kes[0]*w),int(kes[1]*h),int(kes[2]*w),int(kes[3]*h)))
    return np.asarray(x.resize((b,b),Image.LANCZOS)).astype(np.float32)/255
def koy(h,f,nf,puruz,kes=None,alfa=False):
    x,y,b=HU[h]; c=ac(f,'RGBA',b,kes)
    if h=='giy' and AD=='kiz':   # tisortteki logoyu sil
        import colorsys
        hs=np.asarray(Image.fromarray((c[...,:3]*255).astype(np.uint8)).convert('HSV')).astype(int); t=((hs[...,0]<40)|(hs[...,0]>235))&(hs[...,1]>90)&(hs[...,2]>70)
        gri=(hs[...,1]<70)&(hs[...,2]>70); yy,xx=np.mgrid[0:b,0:b]; mav=np.median(c[(hs[...,0]>140)&(hs[...,0]<170)&(hs[...,1]>120)][:,:3],0); c[t,:3]=mav*(.8+.3*c[t,:3].mean(1,keepdims=True))
    if not alfa: c[...,3]=1
    im_r[y:y+b,x:x+b]=c
    if nf: im_n[y:y+b,x:x+b,:2]=ac(nf,'RGB',b,kes)[...,:2]
    im_n[y:y+b,x:x+b,2]=puruz
AT=[0]
for k,o in parc.items():
    me=o.data; me.calc_loop_triangles(); W=o.matrix_world; uv=me.uv_layers[0].data; cn=me.corner_normals; kp=[]
    for v in me.vertices:
        d={}
        for g in v.groups:
            i=kemik(o.vertex_groups[g.group].name) if o.vertex_groups[g.group].name in rig.data.bones else None
            if i is not None: d[i]=d.get(i,0)+g.weight
        s=sorted(d.items(),key=lambda x:-x[1])[:4] or [(5 if k in('sac','kas','goz') else 0,1)]; t=sum(w for _,w in s) or 1; s=[(i,w/t) for i,w in s]+[(0,0)]*4; kp.append(s[:4])
    # ten: yuz ve kol/el icin ayri uv kirpmasi
    def hucre(t):
        if k!='ten': return k
        z=sum((W@me.vertices[i].co).z for i in t.vertices)/3; return 'yuz' if z>kafa.z-.075 else 'el'
    top={}
    for t in me.loop_triangles:
        h=hucre(t)
        if h=='yuz' and all(.2<uv[l].uv[0]<.6 and uv[l].uv[1]>.8 for l in t.loops): h='el'   # boyun, govde dokusunda durur
        if h=='yuz' and any(uv[l].uv[0]<.6 or not .12<1-uv[l].uv[1]<.9 for l in t.loops): AT[0]+=1; continue   # agiz ici vb.
        top.setdefault(h,[]).append(t)
    for h,ts in top.items():
        U=np.array([uv[l].uv for t in ts for l in t.loops]); U[:,1]=1-U[:,1]; kes=None
        if k=='ten': kes=(max(0,U[:,0].min()-.005),max(0,U[:,1].min()-.005),min(1,U[:,0].max()+.005),min(1,U[:,1].max()+.005)); print('KES',h,[round(float(x),2) for x in kes])
        koy(h,mt[k]['diffuseTexture'],mt[k].get('normalmapTexture'),{'ten':.52,'giy':.88,'sac':.5,'ayak':.55,'goz':.12,'kas':.7}[k],kes,k in('sac','kas','goz'))
        x,y,b=HU[h]; bk={}
        for t in ts:
            for l in t.loops:
                v=me.loops[l].vertex_index; p=W@me.vertices[v].co; n=(W.to_3x3()@cn[l].vector).normalized(); u,w=uv[l].uv; w=1-w
                if kes: u=(u-kes[0])/(kes[2]-kes[0]); w=(w-kes[1])/(kes[3]-kes[1])
                u=(x+1+min(1,max(0,u))*(b-2))/1024; w=(y+1+min(1,max(0,w))*(b-2))/1024
                m={'giy':1,'sac':2,'kas':2,'ayak':3,'ten':0,'goz':4}[k]; key=(v,round(u,4),round(w,4),round(n.x,1),round(n.y,1),round(n.z,1))
                if key not in bk: bk[key]=len(VS); VS.append((p.x,p.z,-p.y,n.x,n.z,-n.y,u,w,m,[i for i,_ in kp[v]],[q for _,q in kp[v]]))
                IX.append(bk[key])
a=np.array([v[:9] for v in VS],np.float64); lo,hi=a[:,:3].min(0),a[:,:3].max(0); bo=hi-lo
si=np.array([v[9] for v in VS],np.uint8); sw=np.round(np.array([v[10] for v in VS])*255).astype(np.uint8)
bl=np.round(np.hstack([a[:,3:6].clip(-1,1)*127,a[:,8:9]])).astype('i1').tobytes()+si.tobytes()+sw.tobytes()+np.round((a[:,:3]-lo)/bo*65535).astype('<u2').tobytes()+np.round(a[:,6:8]*65535).astype('<u2').tobytes()+np.array(IX,'<u2').tobytes()
kem=[]
for n in KE:
    bb=rig.data.bones[n]; h_=rig.matrix_world@bb.head_local; pr=bb.parent
    while pr and pr.name not in KE: pr=pr.parent
    kem.append([n,KE.index(pr.name) if pr else -1,round(h_.x,4),round(h_.z,4),round(-h_.y,4)])
json.dump({'n':len(VS),'i':len(IX),'lo':list(lo),'bo':list(bo),'kem':kem,'b':base64.b64encode(bl).decode()},open(f'{H}/i_{AD}.json','w'))
al=im_r[...,3]; 
Image.fromarray((im_r.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/i_{AD}_r.avif',quality=62,subsampling='4:4:4',speed=6)
Image.fromarray((im_n.clip(0,1)*255+.5).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(f'{H}/i_{AD}_n.avif',quality=55,subsampling='4:4:4',speed=6)
print('INSAN',AD,'atilan',AT[0],'ucgen',len(IX)//3,'kose',len(VS),'boy',[round(float(x),2) for x in bo],kem[5],kem[9])
