# Butun sesler burada sentezlenir (kayit yok). kullanim: ses.py <oyun/ses>
import sys,numpy as np,wave
O=sys.argv[1]; F=32000; rn=np.random.default_rng(5); pi=np.pi
T=lambda s:np.arange(int(F*s))/F
def yaz(ad,x,g=.8):
    x=x/(np.abs(x).max()+1e-9)*g; w=wave.open(f'{O}/{ad}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def bant(x,a,b,dongu=False):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/F); X*=1/(1+(f/max(b,1))**6)*(1-1/(1+(f/max(a,1))**6)); return np.fft.irfft(X,len(x))
gur=lambda s:rn.standard_normal(int(F*s))
def nota(f,s,t0=0,g=1,L=None,tip='sin',son=None):
    L=L or s; t=T(L); y=np.zeros(len(t)); q=t-t0; m=(q>=0)&(q<s); q=q[m]; fr=f if son is None else f*(son/f)**(q/s); ph=2*pi*np.cumsum(np.broadcast_to(fr,q.shape))/F
    v=np.sin(ph) if tip=='sin' else np.sign(np.sin(ph)) if tip=='kare' else 2*np.abs(2*((ph/2/pi)%1)-1)-1 if tip=='ucgen' else 2*((ph/2/pi)%1)-1
    y[m]=v*np.minimum(q/.006,1)*np.exp(-q*5/s)*g; return y
def zil(f,s,L,t0=0,g=1): return sum(nota(f*k,s*d,t0,g*a,L) for k,a,d in((1,1,1),(2.01,.5,.7),(2.99,.3,.5),(4.2,.18,.35),(5.4,.1,.25)))
# ortam: sehir ugultusu (uzak trafik, insan mirildanmasi), dongu bastan sona dikissiz cunku FFT suzgeci cevrimsel
L=16; t=T(L); uz=bant(gur(L),40,260)*2.2*(1+.35*np.sin(2*pi*t/L*3))+bant(gur(L),300,1400)*.35
mir=np.zeros(len(t))
for _ in range(90):
    a=rn.integers(0,len(t)-F//2); n=int(F*rn.uniform(.08,.22)); f0=rn.choice([110,130,190,220])*rn.uniform(.9,1.15); q=np.arange(n)/F; s=sum(np.sin(2*pi*f0*k*q*(1+.03*np.sin(9*q)))*np.exp(-((f0*k-rn.choice([500,700,1100]))/350)**2) for k in range(1,14)); mir[a:a+n]+=s*np.hanning(n)*rn.uniform(.2,1)
yaz('sehir',uz/np.abs(uz).max()+mir/np.abs(mir).max()*.10,.7)
d=bant(gur(L),120,900); z=(.35+.65*np.clip(np.sin(2*pi*t/L*2)*.6+np.sin(2*pi*t/L*3+1)*.4,0,1)**1.4); yaz('deniz',d*z+bant(gur(L),900,5000)*.35*z**2,.7)
ic=bant(gur(8),50,180)+.05*np.sin(2*pi*100*T(8)); yaz('ic',ic,.35)
m=T(4); mo=sum(np.sin(2*pi*31*k*m+rn.uniform(0,6))*(1/k**.8) for k in range(1,22))+bant(gur(4),60,500)*3; yaz('motor',bant(mo,30,700),.7)
tr=bant(gur(4),80,600)*2+sum(np.sin(2*pi*f*m)*.2 for f in(180,360,540)); yaz('tram',tr,.6)
for i in range(4): q=T(.16); y=bant(gur(.16),180,1500+i*250)*np.exp(-q*38)+.5*np.sin(2*pi*(78+i*6)*q)*np.exp(-q*45); yaz(f'adim{i}',y,.6)
for i in range(2): q=T(.13); yaz(f'adimic{i}',bant(gur(.13),200,900)*np.exp(-q*50)+.6*np.sin(2*pi*(105+i*9)*q)*np.exp(-q*40),.5)
def marti(n):
    y=np.zeros(int(F*(n*.42+.4)))
    for i in range(n): s=.34; q=T(s); f=1150+700*np.sin(pi*(q/s)**.6)-380*(q/s); p=2*pi*np.cumsum(f)/F; a=int(F*i*.42); y[a:a+len(q)]+=(np.sin(p)+.6*np.sin(2*p)+.35*np.sin(3*p))*np.hanning(len(q))*(1-.12*i)
    return y+bant(rn.standard_normal(len(y)),900,3000)*.01
yaz('marti0',marti(3),.6); yaz('marti1',marti(5),.6)
yaz('tik',nota(1100,.06,0,1,.08,'ucgen',760),.35)
yaz('para',np.pad(bant(gur(.07),2500,8000)*np.exp(-T(.07)*50)*.6,(0,int(F*.93)))+zil(1568,.7,1.0,.05)[:F]*.7+zil(2093,.85,1.0,.13)[:F]*.7,.6)
yaz('zil',zil(1568,1.0,1.9)+zil(1245,1.4,1.9,.3),.6)
yaz('kotu',nota(210,.26,0,1,.3,'kare',140)*.5+nota(205,.26,0,1,.3,'sin',138),.45)
yaz('tak',np.pad(bant(gur(.05),900,5000)*np.exp(-T(.05)*90),(0,int(F*.1)))+nota(190,.12,0,.8,.15,'sin',85),.6)
v=np.zeros(int(F*.7)); q=T(.05); [v.__setitem__(slice(int(F*i*.075),int(F*i*.075)+len(q)),bant(gur(.05),1800,6000)*np.exp(-q*70)) for i in range(8)]; yaz('vida',v,.4)
q=T(1.0); yaz('toz',bant(gur(1.0),900,7000)*np.minimum(q/.08,1)*np.exp(-q*2.4),.5)
yaz('ariza',nota(340,.16,0,1,.5,'testere')*.6+nota(250,.3,.18,1,.5,'testere')*.6,.4)
yaz('iyi',zil(880,.35,.55)+zil(1318,.4,.55,.09),.45)
yaz('gun',sum(zil(f,1.0,1.7,i*.14) for i,f in enumerate((523,659,784,1047))),.55)
q=T(.5); k=sum(np.sin(2*pi*f*h*q)/h for f in(392,494) for h in range(1,8)); yaz('korna',k*np.minimum(q/.02,1)*np.minimum((.5-q)/.05,1),.5)
yaz('can',zil(1180,.9,1.5)+zil(1180,.9,1.5,.28)+zil(1180,.9,1.5,.56),.6)
q=T(1.6); vp=sum(np.sin(2*pi*f*h*q)/h**1.3 for f in(98,123) for h in range(1,9)); yaz('vapur',vp*np.minimum(q/.15,1)*np.minimum((1.6-q)/.3,1),.6)
q=T(.35); yaz('telefon',(np.sin(2*pi*1400*q)*(q<.12)+np.sin(2*pi*1870*q)*(q>.15))*np.minimum((.35-q)/.1,1),.35)
print('tamam')
