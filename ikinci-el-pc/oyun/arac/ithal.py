# Dokular ve modeller icin Godot .import ayarlarini yazar (sikistirma, normal haritasi, mipmap). kullanim: ithal.py <oyun>
import sys,glob,os
O=sys.argv[1]
SINIR=lambda f: 512 if ('/doku/' in f and f.rsplit('.',1)[0][-2:] in('_n','_o')) or ('/insan/' in f and '_n.' in f) else 0   # indirme boyutu icin
def doku(f,n):
    if os.path.exists(f+'.import'): return
    open(f+'.import','w').write(f'''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://{os.path.relpath(f,O)}"

[params]

compress/mode=2
compress/high_quality=false
compress/lossy_quality=0.8
compress/hdr_compression=1
compress/normal_map={1 if n else 2}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit={SINIR(f)}
detect_3d/compress_to=0
''')
for u in('jpg','png','webp'):
    for f in glob.glob(f'{O}/varlik/**/*.{u}',recursive=True):
        if '/arayuz/' in f: continue
        doku(f,f.rsplit('.',1)[0].endswith('_n'))
# ayni golgelendiricinin iki yuzlu / kesik saydam turevleri
r=lambda f:open(f'{O}/golge/{f}.gdshader').read()
open(f'{O}/golge/ana2.gdshader','w').write(r('ana').replace('render_mode ','render_mode cull_disabled, ',1)); open(f'{O}/golge/insan_s.gdshader','w').write(r('insan').replace('render_mode ','render_mode cull_disabled, ',1).replace('#ifdef SAC','#ifndef SAC'))
