# Yuksek detayli tarama -> sade mesh + pisirilmis normal/AO/renk (Blender Cycles)
import bpy,sys,time
from mathutils import Vector
src,obj,ad,tri,res=sys.argv[-5:]; tri=int(tri);res=int(res);t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('OBJ',[(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions]) for o in ms])
if obj=='?': sys.exit()
for mm in bpy.data.materials:
    if not mm.use_nodes: continue
    for nn in mm.node_tree.nodes:
        if nn.type=='BSDF_PRINCIPLED':
            for l in list(nn.inputs['Metallic'].links): mm.node_tree.links.remove(l)
            nn.inputs['Metallic'].default_value=0
            for l in list(nn.inputs['Alpha'].links): mm.node_tree.links.remove(l)
            nn.inputs['Alpha'].default_value=1
            if 'glass' in mm.name: nn.inputs['Emission Color'].default_value=(1,1,1,1); nn.inputs['Emission Strength'].default_value=1
if obj=='hep':
    for o in bpy.context.scene.objects: o.select_set(o in ms)
    bpy.context.view_layer.objects.active=ms[0]; bpy.ops.object.join(); ms=[bpy.context.view_layer.objects.active]; obj=0
hi=ms[int(obj)]
if ad=='fener':   # cam yuzeyleri at: oyunda icine isikli kutu konur
    import bmesh; bm=bmesh.new(); bm.from_mesh(hi.data); g=[i for i,x in enumerate(hi.data.materials) if 'glass' in x.name]
    print('CAM',g,[x.name for x in hi.data.materials]); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in g],context='FACES'); bm.to_mesh(hi.data)
for o in list(bpy.context.scene.objects):
    o.select_set(o==hi)
bpy.context.view_layer.objects.active=hi
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
vs=[v.co for v in hi.data.vertices]; mn=Vector(map(min,*vs));mx=Vector(map(max,*vs)); c=(mn+mx)/2; k=2/max(mx-mn)
for v in hi.data.vertices: v.co=(v.co-Vector((c.x,c.y,mn.z)))*k
lo=hi.copy(); lo.data=hi.data.copy(); lo.name=ad; bpy.context.collection.objects.link(lo)
for o in bpy.context.scene.objects: o.select_set(False)
lo.select_set(True); bpy.context.view_layer.objects.active=lo
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.002); bpy.ops.object.mode_set(mode='OBJECT')
m=lo.modifiers.new('d','DECIMATE'); lo.data.calc_loop_triangles(); m.ratio=tri/len(lo.data.loop_triangles); bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.shade_smooth()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.015); bpy.ops.object.mode_set(mode='OBJECT')
mat=bpy.data.materials.new('m'); mat.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(mat); n=mat.node_tree.nodes; ti=n.new('ShaderNodeTexImage'); n.active=ti
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.cycles.use_denoising=False
sc.world=bpy.data.worlds.new('w')
hi.select_set(True); bpy.context.view_layer.objects.active=lo
b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.06; b.max_ray_distance=.16; b.margin=8; b.use_pass_direct=b.use_pass_indirect=False; b.use_pass_color=True
for tip,sp,cs in(('NORMAL',4,'Non-Color'),('AO',48,'Non-Color'),('DIFFUSE',2,'sRGB'),('ROUGHNESS',2,'Non-Color')):
    im=bpy.data.images.new(ad+tip,res,res); im.colorspace_settings.name=cs; ti.image=im; sc.cycles.samples=sp
    bpy.ops.object.bake(type=tip); im.filepath_raw=f'out/{ad}_{tip}.png'; im.file_format='PNG'; im.save()
hi.select_set(False); lo.select_set(True)
lo.data.materials.clear()
bpy.ops.export_scene.gltf(filepath=f'out/{ad}.glb',use_selection=True,export_materials='NONE')
print('BITTI',ad,len(lo.data.polygons),round(time.time()-t0))
