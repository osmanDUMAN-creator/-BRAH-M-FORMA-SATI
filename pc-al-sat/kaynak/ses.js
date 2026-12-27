// Butun sesler WebAudio ile uretilir, dosya yok.
let c, ana, acik = true, ugultu;
export function sesBaslat() {
  if (c) { if (c.state === 'suspended') c.resume(); return; }
  c = new (window.AudioContext || window.webkitAudioContext)(); ana = c.createGain(); ana.gain.value = acik ? .5 : 0; ana.connect(c.destination);
  const n = c.createBuffer(1, c.sampleRate * 5, c.sampleRate), d = n.getChannelData(0); let a = 0; for (let i = 0; i < d.length; i++) { a = a * .985 + (Math.random() * 2 - 1) * .12; d[i] = a; }
  const s = c.createBufferSource(), f = c.createBiquadFilter(); s.buffer = n; s.loop = true; f.type = 'lowpass'; f.frequency.value = 380; ugultu = c.createGain(); ugultu.gain.value = .16; s.connect(f).connect(ugultu).connect(ana); s.start();
}
export const sesDegis = () => { acik = !acik; if (ana) ana.gain.value = acik ? .5 : 0; return acik; };
export const icerde = v => { if (ugultu) ugultu.gain.setTargetAtTime(v ? .05 : .16, c.currentTime, .3); };
function nota(fr, t, sure, g, tip = 'sine', son = fr) { if (!c || c.state !== 'running') return; const o = c.createOscillator(), v = c.createGain(), z = c.currentTime + t; o.type = tip; o.frequency.setValueAtTime(fr, z); o.frequency.exponentialRampToValueAtTime(son, z + sure); v.gain.setValueAtTime(0, z); v.gain.linearRampToValueAtTime(g, z + .008); v.gain.exponentialRampToValueAtTime(.0004, z + sure); o.connect(v).connect(ana); o.start(z); o.stop(z + sure + .05); }
function hisirti(t, sure, g, fr, q = 1) { if (!c || c.state !== 'running') return; const n = c.createBuffer(1, c.sampleRate * sure, c.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 2; const s = c.createBufferSource(), f = c.createBiquadFilter(), v = c.createGain(); s.buffer = n; f.type = 'bandpass'; f.frequency.value = fr; f.Q.value = q; v.gain.value = g; s.connect(f).connect(v).connect(ana); s.start(c.currentTime + t); }
export const ses = {
  tik: () => nota(900, 0, .05, .06, 'triangle', 700), adim: ic => hisirti(0, .07, .14, ic ? 700 : 1100 + Math.random() * 500, .8), para: () => { hisirti(0, .09, .3, 4200, 3); nota(1318, .05, .5, .14, 'triangle'); nota(1760, .13, .7, .14, 'triangle'); }, zil: () => { nota(1568, 0, 1.1, .16); nota(1245, .28, 1.3, .15); },
  kotu: () => { nota(220, 0, .22, .16, 'square', 150); }, tak: () => { hisirti(0, .05, .4, 1800, 2); nota(180, 0, .09, .2, 'triangle', 90); }, vida: () => { for (let i = 0; i < 6; i++) hisirti(i * .06, .05, .14, 3000, 6); }, toz: () => hisirti(0, .9, .35, 2600, .5), ariza: () => { nota(340, 0, .15, .12, 'sawtooth'); nota(255, .17, .28, .12, 'sawtooth'); }, iyi: () => { nota(660, 0, .1, .1, 'triangle'); nota(990, .08, .2, .1, 'triangle'); },
  gun: () => [523, 659, 784, 1047].forEach((f, i) => nota(f, i * .13, .8, .12, 'triangle')), korna: () => { nota(392, 0, .28, .09, 'sawtooth'); nota(494, 0, .28, .09, 'sawtooth'); },
};
