# Poly Haven yuzey dokulari + tabela/afis atlasi + yazi tipleri. kullanim: doku.py <polyhaven> <kaynak node_modules> <yaprak klasoru> <oyun>
import sys,os,json,random,math,concurrent.futures as cf,urllib.request as u,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P,NM,YA,O=sys.argv[-4:]; V=O+'/varlik'
# ad: (poly haven, boy metre, boyut px, yukseklik haritasi)
Y={'asfalt':('asphalt_02',3,2048,1),'set':('cobblestone_floor_08',2,1024,1),'arnavut':('cobblestone_square',1,1024,1),'kaldirim':('concrete_pavers_02',2,1024,1),'meydan':('large_grey_tiles',3,1024,1),'parke_tas':('pavement_03',2,1024,1),'baliksirti':('herringbone_brick_02',1.8,1024,1),'levha_tas':('pavement_02',2.1,1024,1),
 'siva1':('painted_plaster_wall',2,1024,0),'siva2':('plastered_wall',2,1024,0),'siva3':('worn_plaster_wall',1.8,1024,0),'siva4':('beige_wall_001',3,512,0),'tugla1':('red_brick_03',1,1024,0),'tugla2':('brick_wall_10',1.9,1024,0),'tugla3':('yellow_brick',2,1024,0),'tugla4':('white_bricks',1.5,1024,0),
 'tas1':('sandstone_blocks_08',3,1024,0),'tas2':('old_stone_wall',2,1024,0),'tas3':('marble_01',1.5,512,0),'mozaik':('square_tiles_03',2,1024,0),'btb':('rectangular_facade_tiles_02',2.1,1024,0),'kaplama':('exterior_wall_cladding',2,512,0),'panel':('concrete_tile_facade',2.1,512,0),'beton':('concrete_wall_008',2.7,1024,0),'beton2':('concrete_wall_006',2,512,0),
 'kiremit':('clay_roof_tiles_02',2.5,1024,0),'arduvaz':('grey_roof_01',8,1024,0),'ahsap':('wood_plank_wall',1,512,0),'deste':('wood_floor_deck',1.8,1024,1),'oluklu':('corrugated_iron',1.1,512,0),'trapez':('box_profile_metal_sheet',2,512,0),'pasli':('rusty_painted_metal',2.2,512,0),
 'karo':('interior_tiles',1.9,512,0),'parke':('laminate_floor_02',1.7,512,0),'mozaik_zemin':('terrazzo_tiles',2,512,0),'cim':('leafy_grass',2,1024,0),'toprak':('forrest_ground_01',2,512,0),'santiye':('rocky_trail',2,1024,0),'granit':('granite_tile_03',1.8,512,0),'kabuk':('bark_brown_02',1,512,0)}
UA={'User-Agent':'asset-fetch'}
def indir(ad):
    p,_,b,h=Y[ad]
    if b>1024:   # yakindan gorulen zeminler 2K
        j=json.load(u.urlopen(u.Request(f'https://api.polyhaven.com/files/{p}',headers=UA)))
        for k,n in(('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
            f=f'{P}/t2/{p}_{n}.jpg'; os.makedirs(P+'/t2',exist_ok=True)
            if not os.path.exists(f): open(f,'wb').write(u.urlopen(u.Request(j[k]['2k']['jpg']['url'],headers=UA)).read())
    r=P+('/t2/' if b>1024 else '/t/')+p
    for n,c in(('diff','a'),('nor','n'),('arm','o'))+((('disp','h'),) if h else ()):
        x=Image.open(f'{r}_{n}.jpg'); x=x.convert('L' if c=='h' else 'RGB'); s=b//2 if c in'oh' else b
        if c=='h': a=np.asarray(x,np.float32); lo,hi=np.percentile(a,[.5,99.5]); x=Image.fromarray(((a-lo)/(hi-lo)).clip(0,1).__mul__(255).astype(np.uint8))
        x.resize((s,s),Image.LANCZOS).save(f'{V}/yuzey/{ad}_{c}.jpg',quality=90)
# --- yazi tipleri: latin + turkce ek birlestir
def yazitipi():
    from fontTools.ttLib import TTFont; from fontTools.merge import Merger; import tempfile
    for a,(k,w) in {'yazi':('barlow',500),'yazi_k':('barlow',700),'dar':('barlow-condensed',600),'dar_k':('barlow-condensed',700)}.items():
        t=[]
        for s in('latin','latin-ext'):
            f=TTFont(f'{NM}/@fontsource/{k}/files/{k}-{s}-{w}-normal.woff2'); f.flavor=None; q=tempfile.mktemp('.ttf'); f.save(q); t.append(q)
        Merger().merge(t).save(f'{O}/arayuz/{a}.ttf')
# --- atlas
B=4096; UV={}; atlas=Image.new('RGB',(B,B),(128,128,128)); D=ImageDraw.Draw(atlas); kur=[0,0,0]; rn=random.Random(7)
def yer(ad,w,h):
    if kur[0]+w>B: kur[0]=0; kur[1]+=kur[2]+4; kur[2]=0
    x,y=kur[0],kur[1]; kur[0]+=w+4; kur[2]=max(kur[2],h); assert y+h<=B,ad; UV[ad]=[(x+1)/B,(y+1)/B,(x+w-1)/B,(y+h-1)/B]; return x,y
def ft(b,k='dar_k'): return ImageFont.truetype(f'{O}/arayuz/{k}.ttf',b)
def yaz(d,s,x,y,b,c,k='dar_k',en=None,ha='mm'):
    f=ft(b,k)
    while en and d.textlength(s,font=f)>en and b>10: b-=2; f=ft(b,k)
    d.text((x,y),s,font=f,fill=c,anchor=ha)
TAB=[('İKİNCİ EL PC','#ffd21f','#17211d'),('NURİ USTA • PC PARÇA','#e8e6dc','#a3231c'),('BİLGİSAYARCILAR PASAJI','#1b2a33','#f3d58a'),('ÇAY EVİ','#7a1f16','#f6e9cf'),('ÇINAR KİTABEVİ','#17394a','#f3e6c4'),('BERBER NECMİ','#f2efe6','#20304a'),('MANAV','#2c5a2b','#ffe9a0'),('ECZANE','#f4f7f4','#0e7a45'),('KIRTASİYE','#d9a21b','#2a1a10'),('TERZİ SABRİ','#3a2a3f','#ecd9b4'),('ESNAF LOKANTASI','#8c2a18','#fff1d0'),('ÇİÇEKÇİ','#e9d5d6','#6a2346'),('SİMİT FIRINI','#c9853a','#2b1505'),('SAATÇİ','#101010','#d7b56a'),('KUAFÖR ASLI','#e7e1ee','#4a2470'),('HIRDAVAT','#1e4d8c','#ffffff'),('BAKKAL','#b3261e','#ffffff'),('KASAP','#ffffff','#a11414'),('BALIKÇI','#0e4a66','#dff3ff'),('KAHVECİ','#2b1b12','#e6c79a'),('PASTANE','#f3e3e0','#8a2f4c'),('OPTİK','#0c2b4a','#9fe0ff'),('TELEFONCU','#141414','#38d0ff'),('OYUN SALONU','#1a0f33','#ff4fd0'),('AYAKKABI','#e0d7c3','#3a2414'),('MOBİLYA','#3d4a3a','#f0e6cf'),('ANTİKA','#3a2a1a','#d9b36c'),('MÜZİK EVİ','#101a2a','#ffb020'),('YAZICI & TONER','#e9edf0','#c2300f'),('KABLO DÜNYASI','#0f3a2e','#7dffb8'),('LAPTOP HASTANESİ','#f0f4f7','#0a5fa8'),('EKRAN KARTI DOKTORU','#1b1b1f','#8cff4a'),('KASA & FAN','#26282c','#ff7a3a'),('RETRO OYUN','#2a1040','#ffe14a'),('OTO TAMİR','#22262a','#ffcf33'),('KAPORTA BOYA','#7a2a14','#f7ead0'),('MARANGOZ','#5a3a20','#f3dcb0'),('DEMİR DOĞRAMA','#2e3338','#d9dee2'),('BÜFE','#d23a1e','#ffffff'),('DÖNERCİ','#b0231a','#ffe28a'),('TEKSTİL','#d8cfc0','#2a3a5a'),('OYUNCAKÇI','#ffcc33','#c22a6a'),('FOTOĞRAFÇI','#202020','#f2f2f2'),('SAHAF','#4a3524','#f0dfbd'),('KURU TEMİZLEME','#dfeef7','#14507a'),('SPOR','#102a5a','#ffffff'),('SEYAHAT','#0f6a72','#f3fbfb'),('EMLAK','#f4c21a','#111111')]
def cizim():
    for i,(s,z,c) in enumerate(TAB):
        x,y=yer(f'tab{i}',1020,128); D.rectangle((x,y,x+1020,y+128),fill=z)
        if i%3!=1: D.rectangle((x+10,y+10,x+1010,y+118),outline=c,width=4)
        yaz(D,s,x+510,y+64,92,c,en=940)
    x,y=yer('saat',512,512); D.rectangle((x,y,x+512,y+512),fill='#e9e2cf'); cx,cy=x+256,y+256; D.ellipse((x+8,y+8,x+504,y+504),fill='#f7f2e4',outline='#2a241c',width=12)
    for i in range(60):
        a=i*math.pi/30; r=222 if i%5 else 205; D.line((cx+math.sin(a)*r,cy-math.cos(a)*r,cx+math.sin(a)*236,cy-math.cos(a)*236),fill='#2a241c',width=4 if i%5 else 9)
    for i,s in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']): a=i*math.pi/6; yaz(D,s,cx+math.sin(a)*170,cy-math.cos(a)*170,50,'#2a241c')
    AF=[('ALIRIZ','SATARIZ','#17211d','#ffd21f'),('TAMİR','BAKIM','#8c2a18','#fff1d0'),('ŞİMŞEK 90','GELDİ','#17394a','#9fe0d0'),('KONSER','15 AĞUSTOS','#5a1040','#ffc0e0'),('SİNEMA','YAZ GECELERİ','#101a33','#ffcf66'),('KİRALIK','DAİRE','#e8e3d5','#b3231c'),('KAYIP KEDİ','ADI PAMUK','#f3f3ee','#222222'),('TİYATRO','BU AKŞAM','#7a1212','#f7e6c8')]
    for i,(a,b,z,c) in enumerate(AF):
        x,y=yer(f'afis{i}',256,384); D.rectangle((x,y,x+256,y+384),fill=z); D.rectangle((x+10,y+10,x+246,y+374),outline=c,width=5); yaz(D,a,x+128,y+62,70,c,en=215); yaz(D,b,x+128,y+335,52,c,en=215)
        if i in(0,1): D.rounded_rectangle((x+78,y+110,x+178,y+285),8,fill=c); D.rectangle((x+90,y+124,x+166,y+160),fill=z); D.ellipse((x+98,y+190,x+158,y+250),fill=z)
        elif i==2: D.polygon([(x+150,y+110),(x+80,y+215),(x+125,y+215),(x+105,y+290),(x+180,y+180),(x+133,y+180)],fill=c)
        elif i in(3,7): [D.ellipse((x+128-r,y+200-r,x+128+r,y+200+r),outline=c,width=5) for r in(20,42,64,86)]
        elif i==4: D.ellipse((x+70,y+130,x+190,y+250),fill=c); D.rectangle((x+20,y+230,x+236,y+290),fill='#0a0f1e')
        else: D.polygon([(x+128,y+110),(x+215,y+185),(x+190,y+185),(x+190,y+280),(x+66,y+280),(x+66,y+185),(x+41,y+185)],fill=c)
    for i,(a,b,z,c) in enumerate([('YENİ NESİL','ŞİMŞEK 90','#07131c','#39e0ff'),('SÜTLÜ KAHVE','KEYFİNE BAK','#3a1f12','#ffdcae'),('TATİL','MAVİYE KAÇ','#0a5a8a','#ffffff'),('EVİNİZE FİBER','1000 MEGA','#5a0fa0','#ffe14a')]):
        x,y=yer(f'pano{i}',1024,512); g=Image.new('RGB',(1024,512),z); d=ImageDraw.Draw(g); q=tuple(int(z[k:k+2],16) for k in(1,3,5)); 
        for r in range(700,0,-14): t=1-r/700; d.ellipse((760-r,260-r,760+r,260+r),fill=tuple(int(v+(int(c[1+2*k:3+2*k],16)-v)*t*.55) for k,v in enumerate(q)))
        yaz(d,a,60,150,120,c,ha='lm',en=620); yaz(d,b,60,300,150,'#ffffff',ha='lm',en=640); d.rectangle((60,400,300,412),fill=c)
        if i==0: [d.rounded_rectangle((640+k*0,150,980,330),18,fill='#10181d',outline=c,width=5) for k in(0,)]; [d.ellipse((670+k*150,170,810+k*150,310),fill='#050809',outline=c,width=5) for k in(0,1)]
        if i==1: d.ellipse((680,140,960,220),fill='#fff6ea'); d.polygon([(680,180),(960,180),(900,420),(740,420)],fill='#f3e6d6'); d.ellipse((700,155,940,210),fill='#5a3018')
        if i==2: d.ellipse((760,60,900,200),fill='#ffe07a'); d.polygon([(600,360),(1024,300),(1024,512),(560,512)],fill='#e9cf9a')
        if i==3: [d.arc((820-r,300-r,820+r,300+r),200,340,fill='#ffe14a',width=22) for r in(60,120,180)]; d.ellipse((795,280,845,330),fill='#ffe14a')
        atlas.paste(g,(x,y))
    # raf urunleri: uzaktan dolu raf gorunumu
    def raf(ad,renk,bic):
        x,y=yer(ad,512,512); D.rectangle((x,y,x+512,y+512),fill='#2a211a')
        for k in range(4):
            yb=y+k*128+116; D.rectangle((x,yb,x+512,yb+12),fill='#8a6a48'); q=x+4
            while q<x+500:
                w,h=bic(); w=min(w,x+508-q); c=rn.choice(renk); D.rectangle((q,yb-h,q+w-2,yb),fill=c); D.rectangle((q+w*.15,yb-h*.75,q+w*.8,yb-h*.45),fill=rn.choice(['#f3eee0','#1c1c1c','#ffd24a',c])); D.line((q,yb-h,q,yb),fill='#00000055'); q+=w
    raf('raf_kitap',['#7a2a22','#1f4a5a','#d9c08a','#3a5a34','#22304a','#a8622a','#efe6d0'],lambda:(rn.randint(9,22),rn.randint(70,104)))
    raf('raf_kutu',['#c2452a','#1b5a8a','#e3b02a','#2f7a4a','#efefef','#30343a','#7a3a8a'],lambda:(rn.randint(30,70),rn.randint(40,100)))
    raf('raf_sise',['#2f5a2a','#7a1f1a','#c9a04a','#dfe9ea','#1f3a5a','#a8582a'],lambda:(rn.randint(14,24),rn.randint(60,96)))
    raf('raf_elek',['#15181b','#1f2428','#2a3036','#dfe3e6','#0f3a4a','#b51f2a'],lambda:(rn.randint(50,110),rn.randint(40,96)))
    raf('raf_bez',['#b56a5a','#d9c9a8','#4a5a7a','#7a8a5a','#c9a23a','#efe9df','#5a2f3a'],lambda:(rn.randint(36,60),rn.randint(50,90)))
    for i in range(6): x,y=yer(f'plaka{i}',256,60); D.rectangle((x,y,x+256,y+60),fill='#f4f4ee'); D.rectangle((x,y,x+24,y+60),fill='#1b3fa0'); yaz(D,['34 PC 2027','34 KRT 90','34 EL 458','06 ANK 23','35 İZM 07','34 FAN 12'][i],x+140,y+31,52,'#111',en=205)
    x,y=yer('taksi',256,64); D.rectangle((x,y,x+256,y+64),fill='#ffe9a0'); yaz(D,'TAKSİ',x+128,y+33,58,'#111')
    for i,s in enumerate(['T1 MEYDAN','34 SAHİL','ÖĞRENCİ SERVİSİ','DOLMUŞ']): x,y=yer(f'hat{i}',512,64); D.rectangle((x,y,x+512,y+64),fill='#0b0b0b'); yaz(D,s,x+256,y+33,54,'#ffae2a',en=480)
    for i,s in enumerate(['Meydan Cd.','Sahil Yolu','Çınar Sk.','Pasaj Sk.','Yokuş Sk.','Cami Sk.','Üst Yol','Merdivenli Sk.']): x,y=yer(f'sokak{i}',384,96); D.rectangle((x,y,x+384,y+96),fill='#143a7a'); D.rectangle((x+5,y+5,x+379,y+91),outline='#ffffff',width=3); yaz(D,s,x+192,y+50,56,'#ffffff',en=340)
    def levha(ad,f): x,y=yer(ad,192,192); g=Image.new('RGB',(192,192),'#7d8286'); f(ImageDraw.Draw(g)); atlas.paste(g,(x,y))
    levha('lv_dur',lambda d:(d.regular_polygon((96,96,92),8,22.5,fill='#c0161c',outline='#ffffff'),yaz(d,'DUR',96,98,78,'#fff')))
    levha('lv_park',lambda d:(d.rounded_rectangle((4,4,188,188),16,fill='#1450a8',outline='#fff',width=6),yaz(d,'P',96,100,150,'#fff')))
    levha('lv_yaya',lambda d:(d.rounded_rectangle((4,4,188,188),16,fill='#1450a8',outline='#fff',width=6),d.polygon([(96,30),(166,160),(26,160)],fill='#fff'),d.ellipse((86,62,106,82),fill='#111'),d.line((96,82,92,118),fill='#111',width=10),d.line((92,118,78,148),fill='#111',width=8),d.line((92,118,112,148),fill='#111',width=8)))
    levha('lv_hiz',lambda d:(d.ellipse((4,4,188,188),fill='#fff',outline='#c0161c',width=20),yaz(d,'30',96,100,100,'#111')))
    levha('lv_durak',lambda d:(d.rounded_rectangle((4,4,188,188),16,fill='#c9181f'),yaz(d,'T',96,84,120,'#fff'),yaz(d,'TRAMVAY',96,160,38,'#fff')))
    x,y=yer('tente',256,256); [D.rectangle((x+i*32,y,x+i*32+32,y+256),fill='#ffffff' if i%2 else '#bdbdbd') for i in range(8)]
    x,y=yer('ekran',512,288); [D.line((x,y+i,x+512,y+i),fill=(13+i//8,59+i//4,70+i//7)) for i in range(288)]; D.rectangle((x+60,y+40,x+310,y+210),fill='#0b1f22'); [D.rectangle((x+76,y+66+i*22,x+130+rn.randint(20,160),y+76+i*22),fill='#4fc08d') for i in range(6)]
    x,y=yer('beyaz',64,64); D.rectangle((x,y,x+64,y+64),fill='#ffffff'); print('atlas dolu',kur)
    atlas.save(f'{V}/tabela_a.png'); json.dump(UV,open(f'{V}/tabela.json','w'))
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as e: list(e.map(indir,Y))
    yazitipi(); cizim(); json.dump({k:v[1] for k,v in Y.items()},open(f'{V}/yuzey.json','w'))
    r=Image.open(YA+'/yaprak_renk.png').convert('RGBA'); print('yaprak',r.size); r.resize((1024,1024),Image.LANCZOS).save(f'{V}/yaprak_a.png'); Image.open(YA+'/yaprak_normal.png').convert('RGB').resize((1024,1024)).save(f'{V}/yaprak_n.png')
