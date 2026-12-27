# Tek tek yaprak/dal taramalarindan dal karti: renk+alfa, normal, AO (ustten dik Cycles render)
import bpy,sys,os,math,random,time
t0=time.time()
from mathutils import Vector,Matrix
ad=sys.argv[-1]; P=sys.argv[-2]; random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def img(f,cs): i=bpy.data.images.load(f); i.colorspace_settings.name=cs; return i
def mat(d,a,n,ton=(1,1,1)):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; N.clear()
    td,ta,tn=[N.new('ShaderNodeTexImage') for _ in range(3)]; td.image=img(d,'sRGB'); ta.image=img(a,'Non-Color'); tn.image=img(n,'Non-Color')
    nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.8; L.new(tn.outputs[0],nm.inputs['Color'])
    ge=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],sx.inputs[0]); ao=N.new('ShaderNodeMapRange'); L.new(sx.outputs[2],ao.inputs[0]); ao.inputs[1].default_value=-.15; ao.inputs[2].default_value=.15
    mul=N.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1; L.new(td.outputs[0],mul.inputs[6]); mul.inputs[7].default_value=(*ton,1)
    # ters yuzde normal cevrilmesin
    vt=N.new('ShaderNodeVectorMath'); vt.operation='MULTIPLY_ADD'; L.new(nm.outputs[0],vt.inputs[0]); vt.inputs[1].default_value=(.5,.5,.5); vt.inputs[2].default_value=(.5,.5,.5)
    em=N.new('ShaderNodeEmission'); em.name='em'; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); th=N.new('ShaderNodeMath'); th.operation='GREATER_THAN'; th.inputs[1].default_value=.45
    L.new(ta.outputs[0],th.inputs[0]); L.new(th.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0],o.inputs[0])
    m['s']=1; return m,{'renk':mul.outputs[2],'normal':vt.outputs[0],'ao':ao.outputs[0]}
M=[]
def kart(m,uv,p,aci,boy,z=0,yat=0,rul=0):
    # uv: x0,y0(ust),x1,y1(alt) resim koordinati; sap alt ortada
    x0,y0,x1,y1=uv; w=boy*(x1-x0)/(y1-y0); me=bpy.data.meshes.new('k'); n=4; V=[];F=[];U=[]
    for i in range(n+1):
        for s in(-.5,.5): V.append((s*w,i/n*boy,-(i/n)**2*boy*.12)); U.append((x0+(s+.5)*(x1-x0),1-(y1+(y0-y1)*i/n)))
    for i in range(n): F.append((2*i,2*i+1,2*i+3,2*i+2))
    me.from_pydata(V,[],F); u=me.uv_layers.new()
    for l in me.loops: u.data[l.index].uv=U[l.vertex_index]
    me.materials.append(m); o=bpy.data.objects.new('k',me); o.matrix_world=Matrix.Translation((p[0],p[1],z))@Matrix.Rotation(-aci,4,'Z')@Matrix.Rotation(yat,4,'X')@Matrix.Rotation(rul,4,'Y'); bpy.context.collection.objects.link(o)
c=P+'/c/'; R=random.uniform
def sap(m,uv,pts,w):
    me=bpy.data.meshes.new('s'); V=[];F=[];U=[]
    for i,(x,y,z) in enumerate(pts):
        a=pts[min(i+1,len(pts)-1)];b=pts[max(i-1,0)];dx,dy=a[0]-b[0],a[1]-b[1];l=math.hypot(dx,dy);k=w*(1-.8*i/(len(pts)-1))
        for s in(-1,1): V.append((x+s*dy/l*k,y-s*dx/l*k,z)); U.append((uv[0]+(s+1)/2*(uv[2]-uv[0]),uv[1]+(uv[3]-uv[1])*i/(len(pts)-1)))
    for i in range(len(pts)-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
    me.from_pydata(V,[],F);u=me.uv_layers.new()
    for l in me.loops: u.data[l.index].uv=U[l.vertex_index]
    me.materials.append(m);o=bpy.data.objects.new('s',me);bpy.context.collection.objects.link(o)
if ad=='cam':
    W,H,rw,rh=.625,1.0,480,768
    m=mat(c+'fir_sapling_medium_twigs_diff.png',c+'fir_sapling_medium_twigs_alpha.png',c+'fir_sapling_medium_twigs_nor_gl.png',(1.25,1.3,1.1)); M.append(m)
    A=(85/280,99/266,180/280,204/266); T=[A,(183/280,0/266,264/280,90/266),(177/280,119/266,264/280,218/266)]
    sap(m[0],(.02,.1,.12,.9),[(math.sin(i*.8)*.006,i/9*.86,-.03) for i in range(10)],.011)
    for i in range(12):
        t=i/11; y=.03+t*.74; b=(.36-.2*t)*(.75 if i<1 else 1)
        for s in(-1,1): kart(m[0],T[(i*2+(s>0))%3],(0,y+R(-.015,.015)),s*(1.0-.35*t+R(-.1,.1)),b*R(.9,1.12),R(-.03,.03),R(-.25,.05),R(-.3,.3))
    kart(m[0],A,(0,.72),0,.27,.02); kart(m[0],A,(0,.5),.15,.27,.03); kart(m[0],T[1],(0,.3),-.15,.27,.03)
elif ad=='yaprak':
    W,H,rw,rh=1,1,768,768
    m=mat(c+'island_tree_02_leaves_diff.png',c+'island_tree_02_leaves_alpha.png',c+'island_tree_02_leaves_nor_gl.png',(1.0,1.15,.8)); M.append(m)
    L8=[(4,0,42,98),(47,0,97,90),(102,0,136,86),(145,0,184,87),(194,0,230,100),(4,162,52,266),(62,150,99,266),(118,157,158,266)]; L8=[(a/280,b/266,d/280,e/266) for a,b,d,e in L8]
    k=(.0,.0,.0,.0)
    for d in range(11):
        a=d/11*6.283+R(-.2,.2); u=R(.28,.4); 
        for i in range(8):
            t=(i+1)/8; x=.5+math.sin(a)*u*t; y=.5+math.cos(a)*u*t
            for s in(-1,1): kart(m[0],random.choice(L8),(x,y),a+s*R(.5,1.1),R(.11,.155),R(-.05,.12)+.08*(1-t),R(-.5,.35),R(-.6,.6))
elif ad=='palm':
    W,H,rw,rh=.62,1.0,512,1024
    m=mat(c+'grass_medium_02_Diffuse.png',c+'grass_medium_02_Alpha.png',c+'grass_medium_02_nor_gl.png',(.75,1.05,.6)); M.append(m)
    bl=(262/280,0/266,272/280,250/266)
    for i in range(46):
        t=i/45; y=.05+t*.86; b=.31*math.sin(math.pi*(.17+.76*t))**.8
        for s in(-1,1): kart(m[0],(258/280,2/266,275/280,262/266),(0,y+R(-.004,.004)),s*(1.12-.75*t+R(-.07,.07)),max(.1,b),R(0,.02),R(-.2,.1),s*.5)
    sap(m[0],(262/280,.1,270/280,.9),[(0,i/9*.95,.05) for i in range(10)],.012)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(W,H); co=bpy.data.objects.new('c',cam); co.location=((.5 if ad=='yaprak' else 0),.5,5); bpy.context.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=40; sc.cycles.use_denoising=False; sc.render.film_transparent=True; sc.render.resolution_x=rw; sc.render.resolution_y=rh; sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.view_settings.view_transform='Raw' if False else 'Standard'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='8'
for k in('renk','normal','ao'):
    for m,o in M:
        em=m.node_tree.nodes['em']; m.node_tree.links.new(o[k],em.inputs[0])
    sc.view_settings.view_transform='Standard' if k=='renk' else 'Raw'; sc.render.filepath=f'{os.path.abspath('out')}/{ad}_{k}.png'; bpy.ops.render.render(write_still=True); print('BITTI',ad,k,round(time.time()-t0))
