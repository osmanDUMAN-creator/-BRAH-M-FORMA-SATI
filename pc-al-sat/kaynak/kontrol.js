// Joystick (Web Serial), klavye ve dokunmatik girisini tek bir {x, y, bas} degerine indirir.
const $ = id => document.getElementById(id);
export const giris = {x: 0, y: 0, fx: 0, fy: 0, kapali: false, bas: false, joystick: false, ayarda: false};   // y: asagi +, bas: bu karede basildi
const ham = {a: [0, 0], b: 0, bastiSay: 0};
let orta = null, ornek = [], sihirbaz = 0, tutma = 0, birak = false;
let harita = null;                                       // {yi, ys, xs}: yukari hangi eksen, hangi isaret
try { harita = JSON.parse(localStorage.getItem('pcalsat-yon')); } catch (e) {}
const yaz = s => { $('joyyazi').textContent = s; };
const varsayilan = "Joystick'in varsa Nano'yu tak ve bağla. Olmasa da olur, klavye ve fare yeter.";
const hazir = 'Joystick hazır. Başlamak için joystick\'e bas.';
yaz(varsayilan);

function satir(s) {
  const m = s.trim().match(/^(\d{1,4}),(\d{1,4}),([01])$/);
  if (!m) return;
  const v = [+m[1], +m[2]], b = +m[3];
  if (!orta) {
    ornek.push(v);
    if (ornek.length < 25) return;
    orta = [0, 1].map(i => ornek.reduce((t, o) => t + o[i], 0) / ornek.length);
    giris.joystick = true; $('yon').hidden = false;
    if (harita) yaz(hazir); else ayarBaslat();
  }
  ham.a = v.map((d, i) => {
    const n = d < orta[i] ? (d - orta[i]) / Math.max(1, orta[i]) : (d - orta[i]) / Math.max(1, 1023 - orta[i]);
    return Math.abs(n) < .12 ? 0 : Math.sign(n) * (Math.abs(n) - .12) / .88;
  });
  if (b && !ham.b && !sihirbaz) ham.bastiSay++;
  ham.b = b;
  if (sihirbaz) sihir();
}

// Modul nasil takilirsa takilsin yonler dogru olsun: once yukari, sonra saga ittirip ogreniriz
function ayarBaslat() { sihirbaz = 1; tutma = 0; birak = false; giris.ayarda = true; yaz('Yön ayarı 1/2: Joystick\'i YUKARI it ve bekle.'); }
let yeni = {};
function sihir() {
  const [p, q] = ham.a.map(Math.abs);
  if (birak) { if (p + q < .15) { birak = false; tutma = 0; if (sihirbaz === 3) bitir(); } return; }
  const i = sihirbaz === 1 ? (p > q ? 0 : 1) : 1 - yeni.yi;
  tutma = Math.abs(ham.a[i]) > .6 && Math.abs(ham.a[1 - i]) < .6 ? tutma + 1 : 0;
  if (tutma < 12) return;
  if (sihirbaz === 1) { yeni = {yi: i, ys: -Math.sign(ham.a[i])}; sihirbaz = 2; yaz('Yön ayarı 2/2: Şimdi SAĞA it ve bekle.'); }
  else { yeni.xs = Math.sign(ham.a[i]); sihirbaz = 3; yaz('Tamam, şimdi bırak.'); }
  birak = true;
}
function bitir() {
  harita = yeni; sihirbaz = 0; giris.ayarda = false; yaz(hazir);
  try { localStorage.setItem('pcalsat-yon', JSON.stringify(harita)); } catch (e) {}
}
$('yon').onclick = () => { if (giris.joystick) ayarBaslat(); };

let bagli = false;
$('baglan').onclick = async () => {
  if (bagli) return;
  if (!('serial' in navigator)) return yaz('Bu tarayıcı joystick\'i okuyamıyor. Bilgisayarda Chrome veya Edge ile aç.');
  let port;
  try { port = await navigator.serial.requestPort(); } catch (e) { return yaz('Port seçilmedi. Listeden Nano\'nun portunu seç.'); }
  try { await port.open({baudRate: 115200}); } catch (e) { return yaz('Port açılamadı. Arduino IDE\'deki Seri Port Ekranı\'nı kapatıp tekrar dene.'); }
  bagli = true; orta = null; ornek = []; $('baglan').hidden = true;
  yaz('Ortası ayarlanıyor, joystick\'e dokunma.');
  const bekle = setTimeout(() => { if (!orta) yaz('Nano\'dan veri gelmiyor. joystick_nano.ino yüklü mü, doğru port mu, kontrol et.'); }, 5000);
  try {
    const coz = new TextDecoder(), oku = port.readable.getReader();
    for (let t = ''; ;) {
      const {value, done} = await oku.read();
      if (done) break;
      const s = (t + coz.decode(value, {stream: true})).split('\n');
      t = s.pop(); if (t.length > 200) t = '';
      s.forEach(satir);
    }
    oku.releaseLock();
  } catch (e) {}
  clearTimeout(bekle);
  try { await port.close(); } catch (e) {}
  bagli = false; sihirbaz = 0; ham.a = [0, 0]; ham.b = 0;
  giris.joystick = giris.ayarda = false; $('baglan').hidden = false; $('yon').hidden = true;
  yaz('Joystick bağlantısı koptu. USB\'yi kontrol edip tekrar bağla.');
  giris.koptu = true;
};

const tus = new Set(), yonTus = {ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd', ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r'};
addEventListener('keydown', e => {
  if (giris.kapali) return;
  if (e.target.tagName === 'BUTTON' && (e.code === 'Space' || e.code === 'Enter')) return;
  if (yonTus[e.code]) { tus.add(yonTus[e.code]); e.preventDefault(); }
  if (e.code === 'Space' || e.code === 'KeyE') { if (!e.repeat) ham.bastiSay++; e.preventDefault(); }
});
addEventListener('keyup', e => tus.delete(yonTus[e.code]));
addEventListener('blur', () => tus.clear());

let fare = null; $('c').addEventListener('mousedown', e => { fare = [e.clientX, e.clientY]; }); addEventListener('mouseup', () => { fare = null; });
addEventListener('mousemove', e => { if (!fare) return; giris.fx += e.clientX - fare[0]; giris.fy += e.clientY - fare[1]; fare = [e.clientX, e.clientY]; });
let parmak = null; const dok = {x: 0, y: 0};
$('c').addEventListener('pointerdown', e => {
  if (e.pointerType === 'mouse') return;
  if (parmak) { ham.bastiSay++; return; }
  parmak = {id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), uzak: 0};
});
addEventListener('pointermove', e => {
  if (!parmak || e.pointerId !== parmak.id) return;
  dok.x = (e.clientX - parmak.x) / 60; dok.y = (e.clientY - parmak.y) / 60;
  parmak.uzak = Math.max(parmak.uzak, Math.hypot(dok.x, dok.y));
});
const kalk = e => {
  if (!parmak || e.pointerId !== parmak.id) return;
  if (e.type === 'pointerup' && parmak.uzak < .2 && performance.now() - parmak.t < 300) ham.bastiSay++;
  parmak = null; dok.x = dok.y = 0;
};
addEventListener('pointerup', kalk); addEventListener('pointercancel', kalk);

export function girisOku() {
  let x = 0, y = 0;
  if (giris.joystick && harita && !sihirbaz) { y = ham.a[harita.yi] * harita.ys; x = ham.a[1 - harita.yi] * harita.xs; }
  x += tus.has('r') - tus.has('l') + dok.x; y += tus.has('d') - tus.has('u') + dok.y;
  const u = Math.hypot(x, y); if (u > 1) { x /= u; y /= u; }
  giris.x = x; giris.y = y;
  giris.bas = ham.bastiSay > 0; ham.bastiSay = 0;
  const g = sihirbaz ? ham.a : [x, y];
  $('top').style.transform = `translate(${g[0] * 20}px,${g[1] * 20}px)`; $('top').className = ham.b ? 'b' : '';
  return giris;
}
