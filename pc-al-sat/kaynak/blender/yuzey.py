# Zemin ve duvar dokularini (renk*AO, normal.xy+puruzluluk, yukseklik) kucuk AVIF dosyalarina cevirir. kullanim: yuzey.py <polyhaven> <hedef>
import sys
import numpy as np
from PIL import Image
P,H=sys.argv[1:3]; B=1024
def ac(f,b,m='RGB'):
    x=Image.open(f)
    if x.mode.startswith('I'): x=Image.fromarray((np.asarray(x).astype(np.float32)/257).clip(0,255).astype(np.uint8))
    return np.asarray(x.convert(m).resize((b,b),Image.LANCZOS)).astype(np.float32)/255
def yaz(a,ad,q): Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{H}/{ad}.avif',quality=q,subsampling='4:4:4',speed=6)
# (doku, ad, griye cevir, dusuk frekansi duzelt)
for k,a,gri in (('asphalt_02','asfalt',0),('concrete_pavement_02','kaldirim',0),('cobblestone_floor_08','arnavut',0),('square_tiles_03','meydan',0),('red_brick_03','tugla',0),('painted_worn_brick','boyali',1),('plastered_wall_04','siva',1),('granite_tile_03','granit',0),('laminate_floor_02','parke',0),('interior_tiles','karo',0)):
    f=lambda t:f'{P}/t/{k}_{t}.jpg'; arm=ac(f('arm'),B); c=ac(f('diff'),B)*(.4+.6*arm[...,:1])
    if gri: g=c.mean(2); c=np.repeat((g/np.percentile(g,55)*.72)[...,None],3,2)
    yaz(c,'y_'+a+'_r',50); yaz(np.dstack([ac(f('nor'),B)[...,:2],arm[...,1]]),'y_'+a+'_n',46)
    h=ac(f('disp'),512,'L'); lo,hi=np.percentile(h,[1,99]); yaz((h-lo)/(hi-lo+1e-6),'y_'+a+'_h',55)
