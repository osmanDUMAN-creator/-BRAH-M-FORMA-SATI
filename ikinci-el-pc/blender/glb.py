# Kucuk GLB yazici: numpy dizilerinden, isimli malzemelerle. Dugum = ad + parcalar[(malzeme, dizi sozlugu)]
import json,struct,numpy as np
class Glb:
    def __init__(s): s.bin=bytearray(); s.bv=[]; s.ac=[]; s.mat=[]; s.me=[]; s.no=[]; s.sk=[]; s.kok=[]
    def ek(s,a,tur,hedef=None,mm=False,norm=False):
        while len(s.bin)%4: s.bin+=b'\0'
        a=np.ascontiguousarray(a); s.bv.append({'buffer':0,'byteOffset':len(s.bin),'byteLength':a.nbytes,**({'target':hedef} if hedef else {})}); s.bin+=a.tobytes()
        d={'bufferView':len(s.bv)-1,'componentType':{'f4':5126,'u4':5125,'u2':5123,'u1':5121}[a.dtype.str[1:]],'count':len(a),'type':tur}
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        s.ac.append(d); return len(s.ac)-1
    def malz(s,ad):
        for i,m in enumerate(s.mat):
            if m['name']==ad: return i
        s.mat.append({'name':ad,'doubleSided':ad.startswith('2')}); return len(s.mat)-1
    def dugum(s,ad,par,kemik=None,yer=None):
        pr=[]
        for m,d in par:
            if len(d['i'])==0: continue
            A={'POSITION':s.ek(np.asarray(d['p'],'<f4'),'VEC3',34962,True),'NORMAL':s.ek(np.asarray(d['n'],'<f4'),'VEC3',34962)}
            if 'u' in d: A['TEXCOORD_0']=s.ek(np.asarray(d['u'],'<f4'),'VEC2',34962)
            if 'u2' in d: A['TEXCOORD_1']=s.ek(np.asarray(d['u2'],'<f4'),'VEC2',34962)
            if 'c' in d: A['COLOR_0']=s.ek(np.round(np.clip(d['c'],0,1)*255).astype('u1'),'VEC4',34962,norm=True)
            if 'ki' in d: A['JOINTS_0']=s.ek(np.asarray(d['ki'],'u1'),'VEC4',34962); A['WEIGHTS_0']=s.ek(np.asarray(d['kw'],'<f4'),'VEC4',34962)
            pr.append({'attributes':A,'indices':s.ek(np.asarray(d['i'],'<u4').ravel(),'SCALAR',34963),'material':s.malz(m)})
        if not pr: return
        s.me.append({'name':ad,'primitives':pr}); nd={'name':ad,'mesh':len(s.me)-1}
        if yer is not None: nd['translation']=[float(x) for x in yer]
        if kemik:   # [ad, ust, x, y, z]
            t=len(s.no); inv=[]
            for i,(n,u,*p) in enumerate(kemik):
                q=kemik[u][2:] if u>=0 else (0,0,0); s.no.append({'name':n,'translation':[p[k]-q[k] for k in range(3)]}); m=np.eye(4,dtype='<f4'); m[3,:3]=[-x for x in p]; inv.append(m.ravel())
                if u>=0: s.no[t+u].setdefault('children',[]).append(t+i)
            s.sk.append({'joints':list(range(t,t+len(kemik))),'inverseBindMatrices':s.ek(np.array(inv,'<f4'),'MAT4'),'skeleton':t}); nd['skin']=len(s.sk)-1; s.kok.append(t)
        s.no.append(nd); s.kok.append(len(s.no)-1)
    def yaz(s,yol):
        j={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':s.kok}],'nodes':s.no,'meshes':s.me,'accessors':s.ac,'bufferViews':s.bv,'buffers':[{'byteLength':len(s.bin)}],'materials':s.mat}
        if s.sk: j['skins']=s.sk
        b=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode(); b+=b' '*(-len(b)%4); d=bytes(s.bin)+b'\0'*(-len(s.bin)%4)
        open(yol,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(b)+len(d))+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(d),b'BIN\0')+d)
