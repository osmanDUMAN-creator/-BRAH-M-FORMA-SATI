# Poly Haven CC0 model ve doku indirir. kullanim: indir.py model1,model2 doku1,doku2   (m/ ve t/ klasorlerine)
import json,sys,os,urllib.request as u,concurrent.futures as cf
UA={'User-Agent':'asset-fetch'}
def g(url,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(3):
        try: d=u.urlopen(u.Request(url,headers=UA),timeout=60).read(); open(p,'wb').write(d); return
        except Exception as e: err=e
    print('FAIL',url,err)
def model(a,res='1k'):
    j=json.load(u.urlopen(u.Request(f'https://api.polyhaven.com/files/{a}',headers=UA)))
    f=j['gltf'][res]['gltf']; l=[(f['url'],f'm/{a}/{a}.gltf',f['size'])]+[(v['url'],f'm/{a}/{k}',v['size']) for k,v in f.get('include',{}).items()]
    print(a,round(sum(x[2] for x in l)/1e6,1),'MB',[os.path.basename(x[1]) for x in l],[k for k in j if k not in('blend','gltf','fbx','usd','mtlx')]); return l
def tex(a,res='1k'):
    j=json.load(u.urlopen(u.Request(f'https://api.polyhaven.com/files/{a}',headers=UA)));l=[]
    for k,n in (('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
        if k in j: x=j[k][res]; x=x.get('jpg') or x.get('png'); l.append((x['url'],f't/{a}_{n}.'+x['url'].rsplit('.',1)[1],0))
        else: print(a,'yok',k)
    return l
if __name__=='__main__':
    L=[]
    for a in sys.argv[1].split(','): L+=model(a) if a else []
    for a in sys.argv[2].split(','): L+=tex(a) if a else []
    if len(sys.argv)<4:
        with cf.ThreadPoolExecutor(12) as e: list(e.map(lambda x:g(x[0],x[1]),L))
