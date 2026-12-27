# Poly Haven (CC0) modellerini oyuna hazirlar: tek GLB (parca parca mesh) + kucultulmus dokular. kullanim: varlik.py <polyhaven klasoru> <oyun/varlik> <parca no> <parca sayisi>
import bpy,sys,os,numpy as np,json
from mathutils import Matrix
from PIL import Image
P,H,PAR,TOP=sys.argv[-4:]; PAR,TOP=int(PAR),int(TOP)
F='modular_urban_apartments_facade'; B='modular_factory_facade'
# ad:(model, nesneler|None, hedef ucgen, doku boyu, cephe parcasi mi)
L={
 'pen_b':(F,['window_centered_large_01'],900,1024,1),'pen_c':(F,['window_centered_double_01'],1000,1024,1),'pen_k':(F,['window_centered_small_01'],700,1024,1),
 'kapi':(F,['door_centered_small_01'],1100,1024,1),'kapi_b':(F,['door_centered_large_01'],1300,1024,1),'tac':(F,['crown_standard_standard_01'],500,1024,1),'kornis':(F,['cornice_standard_standard_01'],60,1024,1),'taban':(F,['base_standard_01'],40,1024,1),
 'fpen_b':(B,['window_centered_large_01'],700,1024,1),'fpen_o':(B,['window_centered_medium_01'],600,1024,1),'fpen_c':(B,['window_centered_double_01'],700,1024,1),'fkapi':(B,['door_centered_large_01'],600,1024,1),'fgaraj':(B,['door_garage_centered_01'],468,1024,1),'ftac':(B,['crown_standard_standard_01'],99,1024,1),'fkornis':(B,['cornice03_standard_standard_01'],99,1024,1),
 'klima':('exterior_aircon_unit',['exterior_aircon_unit'],900,512,0),'kepenk':('rollershutter_door',['rollershutter_door'],1200,512,0),'kepenk2':('rollershutter_door',['rollershutter_door_graffiti'],1200,512,0),
 'lamba':('street_lamp_02',None,6000,1024,0),'lamba2':('street_lamp_01',None,6000,512,0),'kahve':('CoffeeCart_01',None,14000,1024,0),'ankesor':('korean_public_payphone_01',None,7000,512,0),
 'dolap1':('utility_box_01',None,2500,512,0),'dolap2':('utility_box_02',None,4000,512,0),'sayac':('power_box_01',None,3000,512,0),'musluk':('fire_hydrant',None,3500,512,0),'cop':('metal_trash_can',None,2000,512,0),'poset':('trashbag',None,2500,512,0),'rogar':('water_manhole_cover',None,900,512,0),
 'bariyer':('concrete_road_barrier_02',['concrete_road_barrier_02'],1500,512,0),'ortulu':('covered_car',['covered_car','covered_car_wheel_01','covered_car_wheel_02','covered_car_wheel_03','covered_car_wheel_04'],8000,1024,0),'teker':('covered_car',['covered_car_wheel_01'],1800,512,0),
 'koli':('cardboard_box_01',None,700,1024,0),'kasa1':('plastic_crate_01',None,3000,512,0),'kasa2':('plastic_crate_02',None,2500,512,0),'kasa3':('plastic_crate_03',None,3500,512,0),'sandik':('wooden_crate_01',None,3000,512,0),
 'saksi1':('planter_box_01',None,1500,512,0),'saksi2':('planter_box_02',None,4000,512,0),'saksi3':('planter_box_03',None,5000,512,0),'bank':('painted_wooden_bench',None,900,512,0),
 'sandalye_p':('plastic_monobloc_chair_01',None,1100,512,0),'piknik':('wooden_picnic_table',None,3500,512,0),'pano':('standing_chalkboard_01',None,2400,512,0),'kaygan':('WetFloorSign_01',None,300,512,0),'simit':('lifebuoy',None,2500,512,0),'samandira':('ocean_buoy',None,4000,512,0),
 'tup':('propane_tank',None,2500,512,0),'raf1':('steel_frame_shelves_01',None,4300,512,0),'raf2':('steel_frame_shelves_03',None,5000,512,0),'raf3':('worn_metal_rack',None,3500,512,0),'lamba_m':('desk_lamp_arm_01',None,2600,512,0),'kol':('gamepad',None,3000,512,0),'koltuk':('Sofa_01',None,4100,512,0),
 'bitki1':('potted_plant_01',None,3200,512,0),'bitki2':('potted_plant_02',None,3200,512,0),'bitki4':('potted_plant_04',None,2600,512,0),'yazarkasa':('CashRegister_01',None,2200,512,0),'florasan':('mounted_fluorescent_lights',None,2500,512,0),'saat':('wall_clock',None,1800,512,0),'tornavida':('screwdrivers_02',None,3500,512,0),
 'kutu_p':('industrial_pastic_container',None,1200,512,0),'teyp':('boombox',None,2000,512,0),'merdiven':('ladder_sectioned_01',None,5000,512,0),'heykel':('horse_statue_01',None,16000,1024,0),
 'elma':('food_apple_01',None,600,256,0),'misket':('food_lime_01',None,600,256,0),'limon':('lemon',None,600,256,0),'nar':('food_pomegranate_01',None,700,256,0),'muz':('bananas',None,1500,512,0),
 'sarkit':('hanging_industrial_lamp',None,1800,512,0),'aplik':('industrial_wall_lamp',None,700,512,0),'fici':('wooden_barrels_01',None,2500,512,0),'bavul':('vintage_suitcase',None,1200,512,0),'devre':('circuit_board',None,4000,1024,0),'projektor':('security_light',None,2500,256,0),
 'lastik':('old_tyre',None,1200,512,0),'tabure':('metal_stool_01',None,2500,512,0),'cimento':('cement_bag',None,844,256,0),'cay':('tea_set_01',None,2600,512,0),'kruvasan':('croissant',None,700,256,0),
 'masa':('metal_office_desk',None,5000,1024,0),'cantam':('metal_toolbox',None,1800,512,0),'dolap':('tool_cart',None,7000,1024,0),'elarabasi':('hand_truck',None,5000,512,0),'kamera':('security_camera_01',None,3500,512,0),'tv':('television_02',None,2300,512,0),'laptop':('classic_laptop',None,2200,512,0),'konsol':('gaming_console',None,2500,512,0),
 'oturak':('modular_street_seating',['seat','seat_back','back_support_l','back_support_r','legs_double'],2200,512,0),
 'cafesandalye':('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_chair_01'],2500,512,0),'cafemasa':('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_table'],2500,512,0),
 'citler':('modular_chainlink_fence',None,14000,512,0),'yangin':('modular_fire_escape',None,9000,512,0),'direk_e':('modular_electricity_poles',['preset_01_*'],6000,512,0),'iskele':('modular_wooden_pier',['modular_wooden_pier_section_01'],9000,1024,0),'cali1':('shrub_04',None,14000,512,0),'cali2':('shrub_03',None,9000,512,0),'boru':('modular_industrial_pipes_01',None,6000,512,0),'baca':('modular_airduct_circular_01',None,6000,512,0),
}
os.makedirs(f'{H}/doku',exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); out=bpy.data.collections.new('cikti'); bpy.context.scene.collection.children.link(out)
import fnmatch
DOK={}; BIL={}
def dokular(mat,b):
    ad=mat.name.split('.')[0].replace('modular_urban_apartments_facade','kent').replace('modular_factory_facade','fab')
    if ad in DOK: return ad
    nt=mat.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); r={}
    def im(s,d=0):
        for l in s.links:
            n=l.from_node
            if n.type=='TEX_IMAGE': return n.image
            if d<5:
                for i in n.inputs:
                    x=im(i,d+1)
                    if x: return x
    r={'a':im(bs.inputs['Base Color']),'n':im(bs.inputs['Normal']),'o':im(bs.inputs['Roughness'])}; al=im(bs.inputs['Alpha'])
    for k,i in r.items():
        if not i: continue
        x=Image.open(bpy.path.abspath(i.filepath)); x=x.convert('RGBA' if k=='a' and al and 'A' in x.getbands() else 'RGB')
        x=x.resize((min(b,x.size[0]),)*2,Image.LANCZOS); x.save(f'{H}/doku/{ad}_{k}.'+('png' if x.mode=='RGBA' else 'jpg'),**({} if x.mode=='RGBA' else dict(quality=90)))
    DOK[ad]={'k':[k for k in r if r[k]],'alfa':bool(al)}; return ad
for ad,(mdl,ns,hed,db,cephe) in list(L.items())[PAR::TOP]:
    p=f'{P}/m/{mdl}/{mdl}.gltf'
    if not os.path.exists(p): print('YOK',ad,mdl); continue
    onc=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); yeni=[o for o in bpy.data.objects if o not in onc]; bpy.context.view_layer.update()
    sec=[o for o in yeni if o.type=='MESH' and (ns is None or any(fnmatch.fnmatch(o.name.split('.')[0],n) for n in ns))]
    if not sec: print('NESNE YOK',ad,[o.name for o in yeni][:12]); continue
    if cephe: sec=sec[:1]
    MW=[(o,o.matrix_world.copy()) for o in sec]
    for o,m in MW:
        o.parent=None; o.data=o.data.copy(); o.data.transform((Matrix.Diagonal(m.to_scale()).to_4x4() if cephe else m)); o.matrix_world=Matrix()
    for x in bpy.data.objects: x.select_set(False)
    for o in sec:
        o.select_set(True)
        if o.data.shape_keys: o.shape_key_clear()
    bpy.context.view_layer.objects.active=sec[0]
    if len(sec)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=ad; o.data.name=ad; o.data.calc_loop_triangles(); n=len(o.data.loop_triangles)
    if n>hed*1.05: m=o.modifiers.new('d','DECIMATE'); m.ratio=hed/n; bpy.ops.object.modifier_apply(modifier='d')
    if ad=='raf1': o.data.transform(Matrix.Scale(.1,4))
    V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); lo,hi=V.min(0),V.max(0)
    if not cephe: o.data.transform(Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))); 
    for s in o.material_slots:
        d=dokular(s.material,db); m=bpy.data.materials.get('D:'+d) or bpy.data.materials.new('D:'+d); s.material=m
    for c in o.users_collection: c.objects.unlink(o)
    out.objects.link(o)
    for x in yeni:
        try:
            if x!=o: bpy.data.objects.remove(x)
        except ReferenceError: pass
    BIL[ad]=[round(float(x),2) for x in (hi-lo)]; o.data.calc_loop_triangles(); print('V',ad,n,'->',len(o.data.loop_triangles),BIL[ad],[round(float(x),2) for x in lo] if cephe else '')
for x in bpy.data.objects: x.select_set(x.name in out.objects)
bpy.ops.export_scene.gltf(filepath=f'{H}/varlik_{PAR}.glb',export_format='GLB',use_selection=True,export_image_format='NONE',export_tangents=False,export_yup=True,export_animations=False)
json.dump({'boy':BIL,'doku':DOK},open(f'{H}/varlik_{PAR}.json','w'))
