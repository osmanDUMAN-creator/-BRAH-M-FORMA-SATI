// Oyunun ekonomisi: parcalar, bilgisayarlar, ilanlar, pazarlik, musteriler, gun sonu. Ekrandan bagimsiz, tek basina denenebilir.
export const TUR = {
  gpu: {ad: 'Ekran kartı', l: [{ad: 'Dahili grafik', f: 0, w: 0}, {ad: 'Şimşek 50', f: 3500, w: 1}, {ad: 'Şimşek 60', f: 7000, w: 1}, {ad: 'Şimşek 70', f: 12000, w: 2}, {ad: 'Şimşek 80', f: 19000, w: 2}, {ad: 'Şimşek 90', f: 30000, w: 3}]},
  cpu: {ad: 'İşlemci', l: [{ad: 'Çınar 3', f: 1500}, {ad: 'Çınar 5', f: 3000}, {ad: 'Çınar 7', f: 5500}, {ad: 'Çınar 9', f: 9500}]},
  ram: {ad: 'RAM', l: [{ad: '8 GB', f: 900}, {ad: '16 GB', f: 1900}, {ad: '32 GB', f: 4000}]},
  disk: {ad: 'Disk', l: [{ad: '500 GB HDD', f: 400}, {ad: '500 GB SSD', f: 1400}, {ad: '1 TB SSD', f: 2600}]},
  psu: {ad: 'Güç kaynağı', l: [{ad: '450 W', f: 700}, {ad: '650 W', f: 1400}, {ad: '850 W', f: 2600}]},
};
export const SIRA = ['gpu', 'cpu', 'ram', 'disk', 'psu'];
const KASA = [500, 900, 1300, 1800];
export const ARIZA = {gpu: 'Ekran kartı görüntü vermiyor', cpu: 'İşlemci aşırı ısınıyor', ram: 'RAM hata veriyor', disk: 'Diskte bozuk sektör var', psu: 'Güç kaynağı yanık kokuyor'};
export const IYI = {gpu: 'Ekran kartı sağlam', cpu: 'İşlemci sağlam', ram: 'RAM sağlam', disk: 'Disk sağlam', psu: 'Güç kaynağı sağlam'};
export const HEDEF = 100000, KIRA = 600, BASLANGIC = 12000;
export const yuvar = (x, b = 50) => Math.max(0, Math.round(x / b) * b);
export const tl = x => Math.round(x).toLocaleString('tr-TR') + ' TL';
export const parcaAd = p => p ? TUR[p.t].l[p.s].ad : 'Boş';
export const parcaDeger = p => !p ? 0 : p.b ? yuvar(TUR[p.t].l[p.s].f * .12) : TUR[p.t].l[p.s].f;
export const eksikGuc = pc => { const g = pc.p.gpu, u = pc.p.psu; return !!(g && u && !g.b && TUR.gpu.l[g.s].w > [1, 2, 3][u.s]); };
export const calisir = pc => SIRA.every(t => pc.p[t] && !pc.p[t].b) && !eksikGuc(pc);
// saglam=true: arizalar yokmus gibi degeri. bilinen=true: yalnizca oyuncunun ortaya cikardigi arizalar sayilir
export function deger(pc, {saglam = false, bilinen = false} = {}) {
  let t = KASA[pc.kasa] + 800 + (pc.p.cpu ? pc.p.cpu.s * 500 : 0), boz = 0;
  for (const k of SIRA) { const p = pc.p[k]; if (!p) { boz++; continue; } const ar = p.b && !saglam && (!bilinen || p.g); if (ar) { boz++; t += parcaDeger(p); } else t += TUR[k].l[p.s].f; }
  if (!boz && eksikGuc(pc)) boz++;
  return yuvar(t * (boz ? .82 : 1.12) * (pc.toz ? .93 : 1));
}
export const sinif = pc => { const g = pc.p.gpu?.s ?? 0; return g >= 4 ? 'Güçlü oyun PC\'si' : g >= 2 ? 'Oyun PC\'si' : g === 1 ? 'Ev PC\'si' : 'Ofis PC\'si'; };

const AD = [['Emre', 'e'], ['Hasan Amca', 'd'], ['Zeynep', 'k'], ['Kerem', 'b'], ['Sevgi Hanım', 'h'], ['Murat', 'a'], ['Burak', 'e'], ['Rıza Dede', 'd'], ['Elif', 'k'], ['Cem Bey', 'b'], ['Nermin Hanım', 'h'], ['Volkan', 'a'], ['Onur', 'a'], ['Derya', 'k'], ['Tarık Bey', 'b']];
export const TIP = {
  durust: {soz: 'Her şeyi açık açık söylerim, gizlim saklım yok.', min: .86, sabir: 4},
  acele: {soz: 'Taşınıyorum, bugün elden çıkarmam lazım.', min: .72, sabir: 3},
  inatci: {soz: 'Fiyatı belli, çok da pazarlık yapmam.', min: .93, sabir: 2},
  uyanik: {soz: 'Tertemiz, hiç sorunu yok, alan kazanır!', min: .8, sabir: 3},
};
export const IHTIYAC = [
  {ad: 'ofis', soz: 'Evrak işleri için sessiz sakin bir bilgisayar arıyorum.', uyar: p => p.p.gpu.s <= 2, enaz: () => true, but: [6500, 12000], ipucu: 'ucuz ve sağlam bir ofis PC\'si'},
  {ad: 'okul', soz: 'Okul için hızlı açılan bir şey lazım, SSD olsun.', uyar: p => p.p.gpu.s <= 2 && p.p.disk.s >= 1, but: [7500, 15000], ipucu: 'SSD\'li bir ev PC\'si'},
  {ad: 'oyun', soz: 'Oyun oynayacağım, ekran kartı iyi olsun, 16 GB RAM şart.', uyar: p => p.p.gpu.s >= 2 && p.p.ram.s >= 1, but: [15000, 34000], ipucu: 'Şimşek 60 ve üstü, 16 GB RAM\'li PC'},
  {ad: 'yayin', soz: 'Yayın açıyorum, en güçlüsünden istiyorum.', uyar: p => p.p.gpu.s >= 4 && p.p.cpu.s >= 2 && p.p.ram.s >= 1, but: [32000, 68000], ipucu: 'Şimşek 80 ve üstü, güçlü işlemcili PC'},
];
export const GELISTIRME = [
  {id: 'araba', ad: 'El arabası', f: 3500, ne: 'Bir seferde 3 bilgisayar taşırsın.'},
  {id: 'test', ad: 'Test çantası', f: 4500, ne: 'Satıcıda 2 parçaya daha bakabilirsin.'},
  {id: 'vitrin', ad: 'Büyük vitrin', f: 6000, ne: 'Vitrine 3 yerine 6 bilgisayar sığar.'},
  {id: 'tabela', ad: 'Işıklı tabela', f: 8000, ne: 'Müşteriler daha sık gelir.'},
];

export class Oyun {
  constructor(rnd = Math.random) { this.rnd = rnd; this.sifirla(); }
  r(a, b) { return a + (b - a) * this.rnd(); }
  sec(l) { return l[Math.floor(this.rnd() * l.length)]; }
  sifirla() {
    Object.assign(this, {para: BASLANGIC, gun: 1, saat: 9, itibar: 3, no: 1, stok: [], vitrin: [], envanter: [], ilan: [], tasinan: [], gel: {}, musteri: null, musteriT: 6, sikayet: [], gunluk: {al: 0, sat: 0, parca: 0, kar: 0, adet: 0}, kazandi: false, bitti: false, toplam: 0});
    this.ilanYenile(true); this.dukkanYenile();
  }
  kaydet() { const {rnd, ...o} = this; return JSON.stringify(o); }
  yukle(s) { const o = JSON.parse(s); if (!o.gun) throw new Error('kayit'); Object.assign(this, o); }
  parca(t, s, b = false) { return {t, s, b, g: false}; }
  pcYap(kademe) {
    const g = Math.max(0, Math.min(5, Math.round(kademe + this.r(-.6, .6)))), c = Math.max(0, Math.min(3, Math.round(g * .62 + this.r(-.5, .7)))), w = TUR.gpu.l[g].w;
    return {id: this.no++, kasa: Math.min(3, Math.max(0, Math.round(g * .6 + this.r(-.6, .8)))), renk: Math.floor(this.rnd() * 4), toz: this.rnd() < .55, odenen: 0, fiyat: 0,
      p: {gpu: this.parca('gpu', g), cpu: this.parca('cpu', c), ram: this.parca('ram', Math.max(0, Math.min(2, Math.round(g * .42 + this.r(-.5, .6))))), disk: this.parca('disk', Math.max(0, Math.min(2, Math.round(g * .4 + this.r(-.4, .8))))), psu: this.parca('psu', Math.max(w - 1, Math.min(2, Math.round(g * .4 + this.r(-.3, .4)))))}};
  }
  // ilanlar oyuncunun butcesine gore: hep alabilecegi birkac tane olur
  ilanYenile(ilk) {
    const but = Math.max(6000, this.para + this.stok.concat(this.vitrin).reduce((t, p) => t + p.odenen * .4, 0)), ust = but < 14000 ? 1.6 : but < 26000 ? 2.6 : but < 45000 ? 3.6 : 5; this.ilan = this.ilan.filter(i => i.alindi === 0 && this.rnd() < .25 && !ilk);
    const yerler = [...Array(10).keys()].filter(i => !this.ilan.some(x => x.yer === i)), adlar = AD.map((_, i) => i).filter(i => !this.ilan.some(x => x.kim === AD[i][0]));
    while (this.ilan.length < 5) {
      const n = this.ilan.length, k = n < 2 ? this.r(.1, Math.min(1.2, ust)) : this.r(.4, ust), pc = this.pcYap(k), tip = this.sec(['durust', 'durust', 'acele', 'inatci', 'uyanik', 'uyanik']);
      const a = this.rnd() < (ilk && n === 0 ? 0 : tip === 'uyanik' ? .85 : tip === 'inatci' ? .3 : .45) ? (this.rnd() < .25 ? 2 : 1) : 0, l = SIRA.filter(t => t !== 'gpu' || pc.p.gpu.s > 0);
      for (let i = 0; i < a; i++) { const t = l.splice(Math.floor(this.rnd() * l.length), 1)[0]; pc.p[t].b = true; if (tip === 'durust') pc.p[t].g = true; }
      if (pc.p.gpu.s === 0) pc.p.gpu.g = true;
      const istenen = yuvar(deger(pc, {bilinen: true}) * this.r(.74, .9) * (tip === 'acele' ? .94 : 1), 100), kim = AD[adlar.splice(Math.floor(this.rnd() * adlar.length), 1)[0]];
      this.ilan.push({id: this.no++, pc, tip, kim: kim[0], govde: kim[1], yer: yerler.splice(Math.floor(this.rnd() * yerler.length), 1)[0], istenen, taban: istenen * (TIP[tip].min + this.r(-.03, .03)), sabir: TIP[tip].sabir, hak: 3, alindi: 0, son: 0});
    }
  }
  bakHak(i) { return i.hak + (this.gel.test ? 2 : 0); }
  // satıcıda bir parcaya bak: ariza cikarsa fiyat duser
  bak(i, t) {
    const p = i.pc.p[t]; if (p.g || this.bakHak(i) <= 0) return null; i.hak--; p.g = true;
    if (p.b) { const f = TUR[t].l[p.s].f, ind = f * 1.05 + 300; i.istenen = Math.max(300, yuvar(i.istenen - ind * .8, 100)); i.taban = Math.max(200, Math.min(i.istenen * .95, i.taban - ind * .8)); }
    return p.b;
  }
  teklif(i, x) {
    if (x > this.para) return {s: 'para', soz: 'O kadar paran yok.'};
    if (x >= i.taban) return this.satinAl(i, Math.min(x, i.istenen));
    const o = x / i.taban; i.sabir -= o < .7 ? 2 : 1;
    if (i.sabir <= 0) { i.alindi = 2; return {s: 'kustu', soz: 'Bu fiyata olmaz, vazgeçtim. Başkasına satarım.'}; }
    i.istenen = Math.max(yuvar(i.taban * 1.01, 100), yuvar(i.istenen - (i.istenen - i.taban) * this.r(.25, .5), 100));
    return {s: 'karsi', soz: o < .7 ? `Dalga mı geçiyorsun? En az ${tl(i.istenen)} isterim.` : o < .9 ? `Yok, o çok düşük. ${tl(i.istenen)} olur.` : `Yaklaştın. ${tl(i.istenen)} ver, el sıkışalım.`};
  }
  satinAl(i, x) { this.para -= x; i.alindi = 1; i.pc.odenen = x; this.tasinan.push(i.pc); this.gunluk.al += x; return {s: 'aldi', x, soz: `Anlaştık, ${tl(x)}. Hayırlı olsun!`}; }
  get kapasite() { return this.gel.araba ? 3 : 1; }
  get vitrinBoy() { return this.gel.vitrin ? 6 : 3; }
  birak() { const n = this.tasinan.length; this.stok.push(...this.tasinan); this.tasinan = []; return n; }
  // --- atolye
  testEt(pc) { let n = 0; for (const t of SIRA) { const p = pc.p[t]; if (p) { if (p.b && !p.g) n++; p.g = true; } } return n; }
  temizle(pc) { pc.toz = false; }
  sok(pc, t) { const p = pc.p[t]; if (!p || (t === 'gpu' && p.s === 0)) return false; pc.odenen -= Math.min(pc.odenen, p.b ? 0 : parcaDeger(p) * .8); this.envanter.push(p); pc.p[t] = t === 'gpu' ? {...this.parca('gpu', 0), g: true} : null; return true; }
  tak(pc, p) { const k = this.envanter.indexOf(p); if (k < 0) return false; this.envanter.splice(k, 1); const e = pc.p[p.t]; if (e && !(p.t === 'gpu' && e.s === 0)) this.envanter.push(e); pc.p[p.t] = p; pc.odenen += p.b ? 0 : (p.odenen ?? parcaDeger(p) * .8); return true; }
  vitrineKoy(pc, fiyat) { if (this.vitrin.length >= this.vitrinBoy || SIRA.some(t => !pc.p[t])) return false; this.stok = this.stok.filter(p => p !== pc); pc.fiyat = fiyat; this.vitrin.push(pc); if (this.musteriT > 14) this.musteriT = this.r(6, 14); return true; }
  vitrindenAl(pc) { this.vitrin = this.vitrin.filter(p => p !== pc); this.stok.push(pc); }
  // --- parcaci
  dukkanYenile() { this.dukkan = []; for (const t of SIRA) for (let s = t === 'gpu' ? 1 : 0; s < TUR[t].l.length; s++) if (this.rnd() < .85 || s < 2) this.dukkan.push({t, s, f: yuvar(TUR[t].l[s].f * this.r(.78, .96))}); }
  parcaAl(d) { if (d.f > this.para) return false; this.para -= d.f; this.gunluk.parca += d.f; this.envanter.push({...this.parca(d.t, d.s), g: true, odenen: d.f}); return true; }
  parcaSat(p) { const f = p.g === false && p.b ? yuvar(TUR[p.t].l[p.s].f * .12) : p.b ? parcaDeger(p) : yuvar(parcaDeger(p) * .6); this.envanter.splice(this.envanter.indexOf(p), 1); this.para += f; this.gunluk.parca -= f; return f; }
  gelistir(id) { const g = GELISTIRME.find(x => x.id === id); if (this.gel[id] || g.f > this.para) return false; this.para -= g.f; this.gunluk.parca += g.f; this.gel[id] = 1; return true; }
  // --- musteri
  musteriGetir() {
    const uygun = [], kim = this.sec(AD);
    for (const pc of this.vitrin) for (const n of IHTIYAC) if (n.uyar(pc)) uygun.push([pc, n]);
    const [pc, n] = uygun.length && this.rnd() < .86 ? this.sec(uygun) : [null, this.sec(IHTIYAC)], gorunen = pc ? deger(pc, {bilinen: false, saglam: !this.farkEder(pc)}) : 0;
    const odeyen = pc ? Math.min(gorunen * this.r(.95, 1.2) * (1 + (this.itibar - 3) * .035), this.r(...n.but) * 1.1) : 0;
    this.musteri = {kim: kim[0], govde: kim[1], ih: IHTIYAC.indexOf(n), pc: pc?.id ?? 0, odeyen: yuvar(odeyen), sabir: 3, teklif: 0, sure: 75};
    const m = this.musteri; if (!pc) m.hal = 'yok'; else if (pc.fiyat > odeyen * 1.35) m.hal = 'pahali'; else { m.hal = 'pazar'; m.teklif = pc.fiyat <= odeyen * .92 ? pc.fiyat : yuvar(Math.min(pc.fiyat, odeyen) * this.r(.84, .92), 100); }
    return m;
  }
  farkEder(pc) { return pc.toz || SIRA.some(t => pc.p[t].b && t === 'gpu') || eksikGuc(pc); }
  musteriSoz() {
    const m = this.musteri, pc = this.vitrin.find(p => p.id === m.pc), n = IHTIYAC[m.ih];
    if (m.hal === 'yok') return `${n.soz} Vitrinde bana göre bir şey göremedim.`; if (m.hal === 'pahali') return `${n.soz} Şu güzelmiş ama ${tl(pc.fiyat)} bana çok pahalı.`;
    return m.teklif >= pc.fiyat ? `${n.soz} Bunu beğendim, ${tl(pc.fiyat)} tamam, alıyorum.` : `${n.soz} Şuna ${tl(m.teklif)} versem olur mu?`;
  }
  // kabul / karsi fiyat
  musteriyeSat(x) {
    const m = this.musteri, pc = this.vitrin.find(p => p.id === m.pc); if (!pc) return {s: 'gitti', soz: ''};
    if (x <= Math.max(m.teklif, m.odeyen)) {
      const kar = x - pc.odenen, sorun = !calisir(pc); this.para += x; this.vitrin = this.vitrin.filter(p => p !== pc); this.gunluk.sat += x; this.gunluk.kar += kar; this.gunluk.adet++; this.toplam++;
      if (sorun) this.sikayet.push({x: yuvar(x * .5), ad: m.kim}); else this.itibar = Math.min(5, this.itibar + .15); m.hal = 'aldi'; return {s: 'satti', x, kar, soz: 'Teşekkürler, hayırlı işler!'};
    }
    if (--m.sabir <= 0 || x > m.odeyen * 1.4) { m.hal = 'gitti'; return {s: 'gitti', soz: 'Kusura bakma, bütçemi aşıyor. Kolay gelsin.'}; }
    m.teklif = Math.min(m.odeyen, yuvar(m.teklif + (m.odeyen - m.teklif) * this.r(.45, .8), 100)); return {s: 'karsi', soz: `O fazla. ${tl(m.teklif)} son teklifim olsun.`};
  }
  musteriGonder() { this.musteri = null; this.musteriT = this.r(16, 32) * (this.gel.tabela ? .62 : 1) * (1.35 - this.itibar * .1); }
  // sn: gercek saniye. Donen olay: 'musteri' | 'kacti' | 'aksam' | null
  ilerle(sn) {
    const e = this.saat; this.saat += sn / 30; let o = null;                         // 30 sn = 1 saat, gun 6 dakika
    if (this.musteri) { if (this.musteri.hal !== 'aldi' && this.musteri.hal !== 'gitti' && (this.musteri.sure -= sn) <= 0) { this.musteriGonder(); o = 'kacti'; } }
    else if (this.vitrin.length && this.saat < 20.5 && (this.musteriT -= sn) <= 0) { this.musteriGetir(); o = 'musteri'; }
    if (e < 21 && this.saat >= 21) o = 'aksam'; return o;
  }
  gunBitir() {
    const g = this.gunluk, oz = {gun: this.gun, ...g, kira: KIRA, sikayet: this.sikayet};
    this.para -= KIRA; for (const s of this.sikayet) { this.para -= s.x; this.itibar = Math.max(1, this.itibar - .7); } this.sikayet = [];
    this.birak(); oz.para = this.para; this.gunluk = {al: 0, sat: 0, parca: 0, kar: 0, adet: 0}; this.musteri = null; this.musteriT = 8; this.gun++; this.saat = 9; this.ilanYenile(); this.dukkanYenile();
    if (this.para < 0 && !this.stok.length && !this.vitrin.length) this.bitti = true; else if (this.para < -6000) this.bitti = true; oz.bitti = this.bitti; return oz;
  }
  hedefTuttu() { if (!this.kazandi && this.para >= HEDEF) { this.kazandi = true; return true; } return false; }
}
