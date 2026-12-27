extends Node
# Trafik denemesi: 4 dakika hizlandirilmis; sikisma ve ust uste binme var mi?
func _ready() -> void:
	var s := Sehir.new(); add_child(s); await s.kur(); var o := Node3D.new(); add_child(o); o.position = Vector3(-54, .1, 10); var t := Trafik.new(); add_child(t); t.kur(s, o); t.set_process(false); var dur := {}; var enk := 0.; var cak := 0; var yolal := 0.; var tramc := {}; var parkc := {}; var enyak := 99.
	for i in 24000:
		t._process(.03)
		for a in t.arac: yolal += a.v * .03; dur[a] = 0. if a.v > .3 else dur.get(a, 0.) + .03; enk = maxf(enk, dur[a])
		if i == 600 or i == 3000: for a in t.arac: if a.don and a.v < .1: print(i, " don takili ", a.no, a.k, a.don.k, [a.don.u, a.don.L, t.yol[a.don.k].ar.map(func(o): return [o.no, o.s, o.v]), t.kavsak[a.don.n].ic.map(func(o): return [o.no, o.don.u, o.don.k])])
		if i % 10 == 0:
			for a in t.arac:
				var p: Vector3 = a.d.position; var on: Vector3 = a.d.global_basis.z
				for w in [-.5, -.17, .17, .5]:
					var c: Vector3 = p + on * a.b * w * .8
					for q in t.tram: if absf(c.z - q.d.position.z) < 2.0 and absf(c.x - q.d.position.x) < q.b / 2 + .8: tramc[a.no] = tramc.get(a.no, 0) + 1; if tramc.size() < 4 and tramc[a.no] == 1: print("tram ", i, " ", a.no, " ", p, q.d.position, a.don != null, " v ", a.v, " ", q.v)
					for q in s.veri.park:
						var e := Vector2(c.x - q[0], c.z - q[2]); if e.length() < 1.75: parkc[str(q)] = p
		if i % 20 == 0:
			for x in t.arac.size(): for y in x: var d: float = t.arac[x].d.position.distance_to(t.arac[y].d.position); enyak = minf(enyak, d); if d < 2.3: cak += 1; if cak < 6: print(i, " ", x, " ", y, " ", t.arac[x].k, t.arac[y].k, t.arac[x].don != null, t.arac[y].don != null)
	print("tram temas ", tramc, " park temas ", parkc.size(), " ", str(parkc).left(500))
	print("en uzun bekleme sn ", enk, "  cakisma ", cak, "  en yakin ", enyak, "  ort hiz ", yolal / 720. / t.arac.size()); for a in t.arac: if dur[a] > 60: print("sikisan ", a.no, " ", a.k, " s ", a.s, " L ", t.yol[a.k].L, " b ", a.b, " sec ", a.get("sec"), " don ", a.don.k if a.don else "", " ", [a.don.u, a.don.L, t.yol[a.don.k].ar.map(func(o): return [o.no, o.s, o.v])] if a.don else "")
	get_tree().quit()
