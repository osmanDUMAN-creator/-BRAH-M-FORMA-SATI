// Tum sesler WebAudio ile uretilir, dosya yok.
let c, ana, yanki, acik = true;
export function sesBaslat() {
  if (c) { if (c.state === 'suspended') c.resume(); return; }
  c = new (window.AudioContext || window.webkitAudioContext)();
  ana = c.createGain(); ana.gain.value = acik ? .5 : 0; ana.connect(c.destination);
  yanki = c.createDelay(1); yanki.delayTime.value = .38;
  const g = c.createGain(); g.gain.value = .38; yanki.connect(g).connect(yanki); g.connect(ana);
  const n = c.createBuffer(1, c.sampleRate * 4, c.sampleRate), d = n.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const s = c.createBufferSource(); s.buffer = n; s.loop = true;      // dalga sesi
  const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420;
  const v = c.createGain(); v.gain.value = .07;
  const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = .13; lg.gain.value = .045; l.connect(lg).connect(v.gain); l.start();
  s.connect(f).connect(v).connect(ana); s.start();
}
export function sesDegis() { acik = !acik; if (ana) ana.gain.value = acik ? .5 : 0; return acik; }
function nota(fr, t, sure, g, tip = 'sine', yan = true, son = fr) {
  if (!c || c.state !== 'running') return;
  const o = c.createOscillator(), v = c.createGain(), z = c.currentTime + t;
  o.type = tip; o.frequency.setValueAtTime(fr, z); o.frequency.exponentialRampToValueAtTime(son, z + sure);
  v.gain.setValueAtTime(0, z); v.gain.linearRampToValueAtTime(g, z + .012); v.gain.exponentialRampToValueAtTime(.0005, z + sure);
  o.connect(v).connect(ana); if (yan) v.connect(yanki); o.start(z); o.stop(z + sure + .05);
}
const DIZI = [220, 261.6, 293.7, 329.6, 392, 440, 523.3, 587.3];
export const ses = {
  zipla: () => nota(280, 0, .18, .16, 'triangle', false, 560),
  fener: k => [0, 2, 4, 7].forEach((a, i) => nota(DIZI[a] * (1 + k * .02) * 1.5, i * .09, .9, .2, 'triangle')),
  hasar: () => { nota(170, 0, .4, .35, 'sawtooth', false, 55); nota(90, .02, .5, .3, 'sine', false, 40); },
  ez: () => { nota(620, 0, .25, .2, 'square', true, 150); },
  kazan: () => [0, 2, 4, 5, 7, 5, 7].forEach((a, i) => nota(DIZI[a] * 2, i * .16, 1.4, .2, 'triangle')),
  kaybet: () => [4, 3, 1, 0].forEach((a, i) => nota(DIZI[a], i * .25, 1, .25, 'triangle')),
  adim: () => nota(120 + Math.random() * 40, 0, .06, .07, 'triangle', false, 60),
};
let sira = 2;
export function muzik(dt) {
  if ((sira -= dt) > 0) return;
  sira = .8 + Math.random() * 1.9;
  nota(DIZI[Math.random() * 8 | 0] * (Math.random() < .3 ? 2 : 1), 0, 2.4, .055, 'sine');
  if (Math.random() < .3) nota(110, 0, 4, .07, 'sine');
}
