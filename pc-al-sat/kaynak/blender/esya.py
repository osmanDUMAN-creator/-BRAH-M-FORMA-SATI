# Sehir esyalari: Poly Haven modellerini sadelestirir, dokularini tek atlasta toplar, kucuk ikili dosyaya yazar.
# kullanim: esya.py <polyhaven klasoru> <cikti klasoru>
import bpy,sys,json,os
import numpy as np
from PIL import Image
P,H=sys.argv[-2:]
AT=(2048,3072)
# ad: (varlik, [nesne], hedef ucgen)   hucre: (varlik, malzeme): x,y,boy
F='modular_urban_apartments_facade'; S='modular_street_seating'
PAR={'klima':('exterior_aircon_unit',['exterior_aircon_unit'],900),'kepenk':('rollershutter_door',['rollershutter_door'],400),'kepenk2':('rollershutter_door',['rollershutter_door_graffiti'],400),
 'cop':('metal_trash_can',['metal_trash_can','metal_trash_can_lid'],1300),'koli':('cardboard_box_01',['cardboard_box_01'],500),'raf':('steel_frame_shelves_01',['steel_frame_shelves_01'],1500),
 'masa':('metal_office_desk',None,1500),'lamba':('street_lamp_02',['street_lamp_02'],1800),'saksi':('planter_box_01',['planter_box_01'],700),'pano':('utility_box_01',['utility_box_01_box'],500),
 'musluk':('fire_hydrant',['fire_hydrant','fire_hydrant_cap_01','fire_hydrant_cap_02','fire_hydrant_cap_03'],900),'poset':('trashbag',['trashbag'],450),'kasa':('plastic_crate_02',['plastic_crate_02'],700),
 'kamera':('security_camera_01',['security_camera_01'],600),'tv':('television_02',['television_02'],700),'sandalye':('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_chair_01'],900),'cafemasa':('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_table'],700),
 'laptop':('classic_laptop',['classic_laptop','classic_laptop_screen'],1500),'cantam':('metal_toolbox',['metal_toolbox','metal_toolbox_lid','metal_toolbox_handle'],1100),'elarabasi':('hand_truck',['hand_truck'],1800),'dolap':('tool_cart',['tool_cart'],2500),
 'ortulu':('covered_car',['covered_car','covered_car_wheel_01','covered_car_wheel_02','covered_car_wheel_03','covered_car_wheel_04'],2600),'teker':('covered_car',['covered_car_wheel_01'],520),'rogar':('water_manhole_cover',None,200),'bariyer':('concrete_road_barrier_02',['concrete_road_barrier_02'],500),
 'oturak':(S,['seat','seat_back','back_support_l','back_support_r','legs_double'],1700),
 'pen_b':(F,['window_centered_large_01'],520),'pen_c':(F,['window_centered_double_01'],640),'pen_k':(F,['window_centered_small_01'],360),'pen_b2':(F,['window_centered_large_01'],170),'pen_c2':(F,['window_centered_double_01'],200),'pen_k2':(F,['window_centered_small_01'],130),'kapi':(F,['door_centered_small_01'],600),'kapi_b':(F,['door_centered_large_01'],760),
 'tac':(F,['crown_standard_standard_01'],210),'kornis':(F,['cornice_standard_standard_01'],18),'taban':(F,['base_standard_01'],8)}
HUC=[(F,F+'_objects',0,0,1024),('covered_car','covered_car.001',1024,0,512),('covered_car','covered_car',1536,0,512),('rollershutter_door','rollershutter_door',1024,512,512),('rollershutter_door','rollershutter_door_graffiti',1536,512,512),
 ('exterior_aircon_unit','exterior_aircon_unit_01',0,1024,512),('metal_office_desk','metal_office_desk',512,1024,512),('tool_cart','tool_cart',1024,1024,512),('cardboard_box_01','cardboard_box_01',1536,1024,512),
 ('street_lamp_02','street_lamp_02',0,1536,512),('planter_box_01','planter_box_01',512,1536,512),('utility_box_01','utility_box_01',1024,1536,512),('steel_frame_shelves_01','steel_frame_shelves_01',1536,1536,512),
 (S,S+'_timber',0,2048,512),('hand_truck','hand_truck',512,2048,512),('television_02','television_02',1024,2048,512),('classic_laptop','classic_laptop',1536,2048,512),
 ('metal_trash_can','metal_trash_can',0,2560,256),('fire_hydrant','fire_hydrant',256,2560,256),('trashbag','trashbag',512,2560,256),('plastic_crate_02','plastic_crate_02',768,2560,256),('security_camera_01','security_camera_01',1024,2560,256),('outdoor_table_chair_set_01','outdoor_table_chair_set_01_chair',1280,2560,256),('outdoor_table_chair_set_01','outdoor_table_chair_set_01_table',1536,2560,256),('metal_toolbox','metal_toolbox',1792,2560,256),
 ('exterior_aircon_unit','exterior_aircon_unit_02',0,2816,256),(S,S+'_supports',256,2816,256),(S,S+'_armrests',512,2816,256),('water_manhole_cover','water_manhole_cover',768,2816,256),('concrete_road_barrier_02','concrete_road_barrier_02',1024,2816,256),('classic_laptop','classic_laptop_screen',1280,2816,256)]
hc={}; at_r=np.zeros((AT[1],AT[0],3),np.float32)+.2; at_n=np.zeros((AT[1],AT[0],3),np.float32); at_n[...,:2]=.5; at_n[...,2]=.6
def ac(f,b,m='RGB'):
    x=Image.open(f); return np.asarray(x.convert(m).resize((b,b),Image.LANCZOS)).astype(np.float32)/255
def dokular(a,mad):
    # malzeme dugumlerinden doku dosyalari
    j=json.load(open(f'{P}/m/{a}/{a}.gltf')); y=lambda t:f"{P}/m/{a}/"+j['images'][j['textures'][t['index']]['source']]['uri'] if t else None
    say={}
    for m in j['materials']:   # Blender ayni adli ikinci malzemeye .001 ekler
        k=say.get(m['name'],0); say[m['name']]=k+1; ad=m['name']+(f'.{k:03d}' if k else '')
        if ad==mad:
            p=m.get('pbrMetallicRoughness',{}); return y(p.get('baseColorTexture')),y(m.get('normalTexture')),y(p.get('metallicRoughnessTexture')),p
    raise SystemExit(f'malzeme yok {a} {mad} {[m["name"] for m in j["materials"]]}')
for a,m,x,y,b in HUC:
    d,n,r,p=dokular(a,m)
    c=ac(d,b) if d else np.zeros((b,b,3),np.float32)+.05
    ar=ac(r,b) if r else np.dstack([np.ones((b,b)),np.full((b,b),p.get('roughnessFactor',1)),np.zeros((b,b))]).astype(np.float32)
    if m==F+'_objects': g=c.mean(2); g=g/np.percentile(g,60)*.55; c=np.repeat(g[...,None],3,2).clip(.05,1)
    ao=ar[...,:1] if r else 1
    at_r[y:y+b,x:x+b]=c*(.4+.6*ao); 
    if n: at_n[y:y+b,x:x+b,:2]=ac(n,b)[...,:2]
    at_n[y:y+b,x:x+b,2]=ar[...,1]; hc[(a,m)]=(x,y,b,float((ar[...,2]>.5).mean()))
Image.fromarray((at_r.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/esya_r.avif',quality=58,subsampling='4:4:4',speed=6)
Image.fromarray((at_n.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/esya_n.avif',quality=54,subsampling='4:4:4',speed=6)
# kenar suslemeleri u yonunde tekrar eder: ayri serit doku
tr=np.zeros((1024,1024,3),np.float32); tn=tr.copy()
for i,t in enumerate(('trim_01','trim_02')):
    d,n,r,p=dokular(F,f'{F}_{t}'); k=lambda f:np.asarray(Image.open(f).convert('RGB').resize((1024,512),Image.LANCZOS)).astype(np.float32)/255
    c,a=k(d),k(r); tr[i*512:i*512+512]=c*(.4+.6*a[...,:1]); tn[i*512:i*512+512]=np.dstack([k(n)[...,:2],a[...,1]])
g=tr.mean(2); tr=np.repeat((g/np.percentile(g,60)*.6)[...,None],3,2)
Image.fromarray((tr.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/trim_r.avif',quality=55,speed=6); Image.fromarray((tn.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/trim_n.avif',quality=54,subsampling='4:4:4',speed=6)
liste=[]; kutu=bytearray(); yuklu=None
for ad,(a,nes,hed) in PAR.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{P}/m/{a}/{a}.gltf')
    ob=[o for o in bpy.context.scene.objects if o.type=='MESH' and (nes is None or o.name in nes or o.name.replace(a+'_','') in nes)]
    if nes and len(ob)<len(nes): print('EKSIK',ad,[o.name for o in bpy.context.scene.objects])
    bpy.context.view_layer.update()
    if ad=='oturak':
        for o in ob: print('OT',o.name,[round(x,2) for x in o.location],[[round(x,2) for x in o.bound_box[i]] for i in(0,6)])
    for o in ob:
        me=o.data; me.calc_loop_triangles()
        if a==F: o.matrix_world.translation=(0,0,0)
    for o in bpy.context.scene.objects: o.select_set(o in ob)
    bpy.context.view_layer.objects.active=ob[0]
    if ad=='oturak':   # bank: iki ayak, iki sirt destegi, oturma ve sirt tahtasi
        for o in list(ob):
            if 'legs' in o.name:
                o.location=(-.62,0,0); k=o.copy(); k.data=o.data.copy(); k.location=(.62,0,0); bpy.context.collection.objects.link(k); ob.append(k)
            elif 'support' in o.name: o.location=(.62 if o.name.endswith('_r') else -.62,0,.45)
            else: o.location=(0,0,.47 if o.name=='seat' else .72)
        for o in bpy.context.scene.objects: o.select_set(o in ob)
        bpy.context.view_layer.update()
    if len(ob)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.data.calc_loop_triangles(); n0=len(o.data.loop_triangles)
    if n0>hed: m=o.modifiers.new('d','DECIMATE'); m.ratio=hed/n0; bpy.ops.object.modifier_apply(modifier='d')
    me=o.data; me.calc_loop_triangles(); uv=me.uv_layers[0].data; cn=me.corner_normals
    V=np.array([v.co for v in me.vertices]); mn,mx=V.min(0),V.max(0)
    if a!=F: V-=np.array([(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]])
    # govde / kenar / cam gruplari
    grup={}
    for t in me.loop_triangles:
        mt=me.materials[t.material_index].name; g='cam' if ('glass' in mt or 'bulb' in mt) else 'kenar' if 'trim_0' in mt else 'ana'
        L=grup.setdefault(g,([],{},[])); ix=[]
        for l in t.loops:
            v=me.loops[l].vertex_index; u,w=uv[l].uv; w=1-w; nn=cn[l].vector; met=0
            if g=='ana':
                mk=mt if (a,mt) in hc else next((q for (p2,q) in hc if p2==a and mt.startswith(q)),None) or next(q for (p2,q) in hc if p2==a)
                x,y,b,met=hc[(a,mk)]; u=(u%1.0001); w=(w%1.0001); u=(x+1+u*(b-2))/AT[0]; w=(y+1+w*(b-2))/AT[1]
            elif g=='kenar': w=min(.998,max(.002,w))/2+(.5 if 'trim_02' in mt else 0); u=(u+4)/8
            k=(v,round(u,4),round(w,4),round(nn.x,1),round(nn.y,1),round(nn.z,1))
            if k not in L[1]: L[1][k]=len(L[0]); p=V[v]; L[0].append((p[0],p[2],-p[1],nn.x,nn.z,-nn.y,u,w,met))
            ix.append(L[1][k])
        L[2].extend(ix)
    for g,(vs,_,ix) in grup.items():
        A=np.array(vs,np.float64); lo,hi=A[:,:3].min(0),A[:,:3].max(0); bo=np.maximum(hi-lo,1e-5)
        pk=np.round((A[:,:3]-lo)/bo*65535).astype('<u2'); uk=np.round(A[:,6:8].clip(0,1)*65535).astype('<u2'); nk=np.round(np.hstack([A[:,3:6],A[:,8:9]]).clip(-1,1)*127).astype('i1')
        while len(kutu)%4: kutu.append(0)
        e={'ad':ad,'g':g,'n':len(vs),'i':len(ix),'lo':[round(float(x),5) for x in lo],'bo':[round(float(x),5) for x in bo],'o':len(kutu)}
        kutu+=nk.tobytes()+pk.tobytes()+uk.tobytes()+np.array(ix,'<u2').tobytes(); liste.append(e)
        print('P',ad,g,'ucgen',len(ix)//3,'kose',len(vs),'boy',[round(float(x),2) for x in bo],'lo',[round(float(x),2) for x in lo])
import base64
json.dump({'l':liste,'b':base64.b64encode(bytes(kutu)).decode()},open(f'{H}/esya.json','w'),ensure_ascii=False); print('TOPLAM',len(kutu))
