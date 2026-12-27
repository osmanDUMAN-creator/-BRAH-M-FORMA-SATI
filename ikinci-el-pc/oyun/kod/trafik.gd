class_name Trafik extends Node3D
# Arabalar (kavsak kurallari ve isiklarla), tramvaylar, yayalar, martilar
const SERIT := 1.55; const RENK := [Color(.7, .71, .72), Color(.03, .035, .04), Color(.5, .03, .03), Color(.04, .1, .24), Color(.75, .74, .7), Color(.05, .16, .12), Color(.62, .45, .12), Color(.35, .36, .38)]
var sehir: Sehir; var oy: Node3D; var ses: Node; var arac := []; var yol := {}; var kavsak := {}; var faz_t := 0.; var tram := []; var yaya := []; var marti: MultiMeshInstance3D; var marti_v := []; var t := 0.; var isik_mt := []; var kare := 0; var tekD := {}

func kur(s: Sehir, o: Node3D, n_arac := 28, n_yaya := 32) -> void:
	sehir = s; oy = o; tekD = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/araba.json")).teker; var X: Array = s.veri.xs; var Z: Array = s.veri.zs
	for i in 4: for j in 4: for q in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
		var a: int = i + q[0]; var b: int = j + q[1]; if a < 0 or a > 3 or b < 0 or b > 3: continue
		var y := Vector2(q[0], -q[1]); var A := serit(Vector2(X[i], Z[j]), y, i, j, true); var B := serit(Vector2(X[a], Z[b]), y, a, b, false); yol[[i, j, a, b]] = {A = A, B = B, L = A.distance_to(B), y = y, ar = []}
	for i in 4: for j in 4: kavsak[[i, j]] = {ic = []}
	var kl := yol.keys(); var turler := ["sedan", "taksi", "hatch", "suv", "dolmus", "kamyonet", "taksi", "sedan", "otobus", "hatch"]
	for i in n_arac:
		var ad: String = turler[i % turler.size()]; var k = kl[(i * 7 + 3) % kl.size()]; var u := Node3D.new(); add_child(u); var g := MeshInstance3D.new(); g.mesh = M.model(ad); g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.visibility_range_end = 230; u.add_child(g); renk_ver(g, Color(.95, .62, .04) if ad in ["taksi", "dolmus"] else Color(.75, .1, .08) if ad == "otobus" else RENK[i % RENK.size()])
		var tk := []; var w: Array = tekD[ad]
		for q in 4: var m := MeshInstance3D.new(); m.mesh = M.model("tekerlek"); m.scale = Vector3.ONE * (w[2] / .325); m.position = Vector3(-w[3] if q % 2 else w[3], w[2], w[0] if q < 2 else w[1]); m.visibility_range_end = 90; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; u.add_child(m); tk.append(m)
		var bx := M.model(ad).get_aabb(); var gv := kutle(u, bx); arac.append({no = i, d = u, k = k, s = 4. + (i % 3) * 14, v = 0., tk = tk, r = w[2], b = bx.size.z, don = null, gv = gv, korna = 0., bekle = 0., c = 0.}); yol[k].ar.append(arac[-1]); if ses: arac[-1].sp = ses.surekli("motor", u, -13.)
	for q in [[26.4, -40., 1.], [29.6, 60., -1.]]:
		var u := Node3D.new(); add_child(u); var g := MeshInstance3D.new(); g.mesh = M.model("tramvay"); u.add_child(g); g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; renk_ver(g, Color(.55, .03, .03)); tram.append({d = u, z = q[0], x = q[1], y = q[2], v = 0., dur = 0., son = 999., b = M.model("tramvay").get_aabb().size.z, gv = kutle(u, M.model("tramvay").get_aabb())}); if ses: ses.surekli("tram", u, -12., 7.)
	var tur := ["adam", "kiz", "genc", "hanim", "dede", "bey", "ogrenci", "teyze", "esnaf", "sporcu"]
	for i in n_yaya: var p := Insan.yap(tur[i % tur.size()], i * 37 + 5); add_child(p); p.orgu.visibility_range_end = 95; yaya.append({m = p, h = null, v = randf_range(1.05, 1.6) * (2.6 if tur[i % tur.size()] == "sporcu" else 1.), y = 1. if i % 2 else -1., s = 0., yan = randf_range(-.5, .5), dt = 0.})
	marti = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = M.model("marti"); mm.instance_count = 16; marti.multimesh = mm; marti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; marti.custom_aabb = AABB(Vector3(-300, -5, -200), Vector3(600, 80, 500)); add_child(marti)
	for i in 16: mm.set_instance_color(i, Color.WHITE); marti_v.append([randf_range(-110, 110), randf_range(12, 34), randf_range(100, 175), randf_range(9, 30), randf() * TAU, randf_range(.18, .34) * (1 if i % 2 else -1)])
	isiklar()

func renk_ver(m: MeshInstance3D, c: Color) -> void:   # tek ornekli cogaltma: renk COLOR ile gelir
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = m.mesh; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D()); mm.set_instance_color(0, c); var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.visibility_range_end = m.visibility_range_end; n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.get_parent().add_child(n); m.mesh = null
func kutle(u: Node3D, b: AABB) -> AnimatableBody3D:
	var g := AnimatableBody3D.new(); g.sync_to_physics = false; var c := CollisionShape3D.new(); var k := BoxShape3D.new(); k.size = Vector3(b.size.x * .94, 2.2, b.size.z * .97); c.shape = k; c.position = Vector3(0, 1.1, b.get_center().z); g.add_child(c); u.add_child(g); return g
func serit(m: Vector2, y: Vector2, _i: int, j: int, cikis: bool) -> Vector2:   # sag serit; kavsaga girerken gecidin gerisinde dur
	var sag := Vector2(-y.y, y.x); var ort := Vector2(-1.1, 0) if y.x == 0 else Vector2(0, 1.1); var u: float = 11.6 if y.x != 0 else sehir.veri.zy[j] + (7.6 if j == 1 else 6.6); var o := ort + sag * SERIT
	if y.x != 0 and j == 1: o = sag * 5.1
	return m + o + y * (u if cikis else -u)
func yesil(j: int, dogu: bool) -> bool:   # caddedeki kavsaklarda isik: 14 sn cadde, 11 sn sokak, aralarda 3 sn kirmizi
	if j != 1: return true
	var f := fmod(faz_t, 31.); return f < 14. if dogu else f > 17. and f < 28.
func isiklar() -> void:
	for i in sehir.veri.isik:
		var u := Node3D.new(); u.position = Vector3(i[0], i[1], i[2]); u.rotation.y = i[3]; add_child(u); var l := []
		for q in 3:
			var m := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = .1; s.height = .11; s.radial_segments = 14; s.rings = 6; m.mesh = s; m.position = Vector3(0, .29 - q * .29, .13); var t0 := StandardMaterial3D.new(); t0.albedo_color = [Color(.25, .02, .02), Color(.25, .16, .02), Color(.02, .22, .08)][q]; t0.roughness = .3; t0.emission_enabled = true; t0.emission = [Color(1, .08, .04), Color(1, .6, .05), Color(.1, 1, .4)][q]; m.material_override = t0; m.visibility_range_end = 140; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; u.add_child(m); l.append(t0)
		isik_mt.append([l, i[4] == "x"])
func engel(p: Vector2, y: Vector2, b: float) -> float:   # onundeki yaya ya da oyuncuya uzaklik
	var en := 99.; var L := [Vector2(oy.global_position.x, oy.global_position.z)] if absf(oy.global_position.y - sehir.h(oy.global_position.z)) < 2. else []
	for q in L: var e: Vector2 = q - p; var i := e.dot(y); if i > 0 and i < 16 and absf(e.cross(y)) < 1.7: en = minf(en, i - b / 2 - 1.2)
	return en

func _process(dt: float) -> void:
	dt = minf(dt, .1); t += dt; faz_t += dt; kare += 1
	for i in isik_mt: var y := yesil(1, i[1]); var f := fmod(faz_t, 31.); var sari: bool = f > 12. and f < 14. if i[1] else f > 26. and f < 28.; i[0][0].emission_energy_multiplier = 0. if y else 5.; i[0][1].emission_energy_multiplier = 5. if y and sari else 0.; i[0][2].emission_energy_multiplier = 4. if y and not sari else 0.
	for a in arac: araba(a, dt)
	for q in tram: tramvay(q, dt)
	yayalar(dt)
	for i in marti_v.size(): var m: Array = marti_v[i]; var a: float = m[4] + t * m[5]; var p := Vector3(m[0] + cos(a) * m[3], m[1] + sin(t * .5 + i) * 1.6, m[2] + sin(a) * m[3] * .6); var y := Vector3(-sin(a), 0, cos(a) * .6) * signf(m[5]); marti.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, atan2(y.x, y.z)) * Basis(Vector3.BACK, -.35 * signf(m[5]) + sin(t * 1.7 + i * 2) * .12), p))

func araba(a: Dictionary, dt: float) -> void:
	var hedef := 8.5; var p: Vector2; var y: Vector2
	if a.don:   # kavsakta donus egrisi
		var d: Dictionary = a.don; var u: float = d.u / d.L; p = d.a.bezier_interpolate(d.b, d.c, d.e, u); y = (d.a.bezier_interpolate(d.b, d.c, d.e, minf(u + .02, 1.)) - p).normalized() if u < .98 else yol[d.k].y; hedef = 4.6 if d.kiv else 7.5
		var on := 99.
		for o in kavsak[d.n].ic: if o != a and o.don.ey == d.ey and o.don.u > d.u: on = minf(on, Vector2(o.d.position.x, o.d.position.z).distance_to(p) - (o.b + a.b) / 2 - 1.2)
		for o in yol[d.k].ar: on = minf(on, d.L - d.u + o.s - (o.b + a.b) / 2 - 1.2)
		hedef = minf(hedef, sqrt(maxf(0, on - .2) * 6.)); hedef = minf(hedef, maxf(0, engel(p, y, a.b) - 1.) * 1.2); a.v = move_toward(a.v, hedef, dt * (9. if hedef < a.v else 2.6)); d.u += a.v * dt
		if d.u >= d.L: kavsak[d.n].ic.erase(a); a.k = d.k; a.s = d.u - d.L; a.don = null; a.c = 0.; yol[d.k].ar.append(a)
	else:
		var yo: Dictionary = yol[a.k]; y = yo.y; p = yo.A + y * a.s; var kal: float = yo.L - a.s; var son := kal
		for o in yo.ar: if o != a and (o.s > a.s or (o.s == a.s and o.no > a.no)): son = minf(son, o.s - a.s - (o.b + a.b) / 2 - 1.4)
		var dn: Array = [a.k[2], a.k[3]]
		if kal < 13. and not a.has("sec"):
			var l := []; for q in [[1, 0], [-1, 0], [0, 1], [0, -1]]: var kk := [dn[0], dn[1], dn[0] + q[0], dn[1] + q[1]]; if yol.has(kk) and not (Vector2(q[0], -q[1]) == -y): l.append(kk); if Vector2(q[0], -q[1]) == y: l.append(kk)
			a.sec = l.pick_random()
		if kal < 1.4 and a.has("sec") and gecebilir(a, dn, y):
			var e: Dictionary = yol[a.sec]; var kiv: bool = e.y != y; var A: Vector2 = p; var E: Vector2 = e.A; var r := A.distance_to(E) * (.42 if kiv else .33); var bz := {a = A, b = A + y * r, c = E - e.y * r, e = E, u = 0., k = a.sec, n = dn, kiv = kiv, ey = y, sol = y.cross(e.y) < -.5}; var L := 0.; var o := A
			for i in range(1, 13): var q := A.bezier_interpolate(bz.b, bz.c, E, i / 12.); L += q.distance_to(o); o = q
			bz.L = L; a.don = bz; yo.ar.erase(a); kavsak[dn].ic.append(a); a.erase("sec"); a.bekle = 0.
		son = minf(son, engel(p, y, a.b)); hedef = minf(hedef, sqrt(maxf(0, son - .3) * 7.)); a.v = move_toward(a.v, hedef, dt * (10. if hedef < a.v else 2.4)); a.s = minf(a.s + a.v * dt, yo.L)
		if engel(p, y, a.b) < 3. and a.v < .3: a.bekle += dt; if a.bekle > 2.5 and ses: ses.cal3("korna", a.d.global_position); a.bekle = -5.
	var h0 := sehir.h(p.y + y.y * 1.3); var h1 := sehir.h(p.y - y.y * 1.3); var T := Transform3D(Basis(Vector3.UP, atan2(y.x, y.y)) * Basis(Vector3.RIGHT, -atan2(h0 - h1, 2.6)), Vector3(p.x, (h0 + h1) / 2, p.y)); a.d.global_transform = T
	if a.has("sp"): a.sp.pitch_scale = .62 + a.v * .06
	if a.v > .05: for m in a.tk: m.rotate_object_local(Vector3.RIGHT, a.v * dt / a.r)
func gecebilir(a: Dictionary, n: Array, y: Vector2) -> bool:
	if not yesil(n[1], y.x != 0): return false
	if n[1] == 1 and (y.x == 0 or yol[a.sec].y.x == 0):   # raylari kesiyor: tramvaya yol ver
		for q in tram:
			var e: float = (sehir.veri.xs[n[0]] - q.x) * q.y
			if e > -q.b / 2 - 9. and e < q.b / 2 + 30. and (q.v > .5 or yesil(1, true)): return false
	for o in yol[a.sec].ar: if o.s < (a.b + o.b) / 2 + 3.: return false
	for o in kavsak[n].ic:
		if o.don.k == a.sec: return false
		if o.don.ey == y:
			if o.don.u < (a.b + o.b) / 2 + 2.: return false
			continue
		var sol: bool = y.cross(yol[a.sec].y) < -.5; if o.don.ey == -y and not sol and not o.don.sol: continue
		return false
	return true
func tramvay(q: Dictionary, dt: float) -> void:
	var hd := 9.; q.dur -= dt; if q.dur > 0: hd = 0.
	for X in sehir.veri.xs: var e: float = (X - q.x) * q.y - q.b / 2 - 11.; if e > -1.5 and e < 14 and not yesil(1, true): hd = minf(hd, maxf(0., e) * .9)
	for D in ([-17., -80., 118.] if q.y > 0 else [17., -66., 124.]): var e: float = (D - q.x) * q.y; if e > 0 and e < 16 and D != q.son: hd = minf(hd, e * .8 + .25); if e < .3: q.dur = 7.; q.son = D
	if absf(q.x + q.y * q.b / 2) > 143 and signf(q.x) == q.y: q.y = -q.y; q.son = 999.; q.dur = 9.; hd = 0.; q.v = 0.
	for i in 4:   # kavsakta raylarin ustunde araba varsa bekle
		var e: float = (sehir.veri.xs[i] - q.x) * q.y - q.b / 2
		if e > -9. and e < 26.:
			for o in kavsak[[i, 1]].ic:
				if o.don.ey.x == 0 or o.don.kiv: var f: float = (o.d.position.x - q.x) * q.y - q.b / 2 - o.b / 2 - 1.5; if f > -3.: hd = minf(hd, sqrt(maxf(0., f) * 6.))
	var en := engel(Vector2(q.x, q.z), Vector2(q.y, 0), q.b); if oy.global_position.y < 2.: hd = minf(hd, maxf(0, en - 1.) * 1.1)
	if en < 7 and q.v < 4 and q.dur < 0 and ses and fmod(t, 3.) < dt: ses.cal3("can", q.d.global_position)
	q.v = move_toward(q.v, hd, dt * (4. if hd < q.v else 1.3)); q.x += q.v * q.y * dt; q.d.global_position = Vector3(q.x, 0, q.z); q.d.rotation.y = PI / 2
func yer(H: Array, s: float) -> Array:   # kaldirim halkasinda s metre: [nokta, yon]
	var a: float = H[1] - H[0]; var b: float = H[3] - H[2]; s = fposmod(s, 2 * (a + b))
	if s < a: return [Vector2(H[0] + s, H[2]), Vector2(1, 0)]
	if s < a + b: return [Vector2(H[1], H[2] + s - a), Vector2(0, 1)]
	if s < 2 * a + b: return [Vector2(H[1] - (s - a - b), H[3]), Vector2(-1, 0)]
	return [Vector2(H[0], H[3] - (s - 2 * a - b)), Vector2(0, -1)]
func yayalar(dt: float) -> void:
	var o := Vector2(oy.global_position.x, oy.global_position.z); var yeni := 0; var kam := get_viewport().get_camera_3d()
	for i in yaya.size():
		var y: Dictionary = yaya[i]; var m: Insan = y.m
		if not y.h or Vector2(m.position.x, m.position.z).distance_to(o) > 105:   # oyuncunun cevresinde yeniden dogur
			if yeni > 2: continue
			yeni += 1; var h: Array = sehir.veri.halka.pick_random(); var s := randf() * 400.; var e: Vector2 = yer(h, s)[0]; var u := e.distance_to(o); if u > 95 or (u < 45 and y.h): continue
			y.h = h; y.s = s
		var q := yer(y.h, y.s); var p: Vector2 = q[0]; var v: Vector2 = q[1] * y.y; var hz: float = y.v; var on := o - p; if on.length() < 1.3 and on.dot(v) > 0: hz = 0.
		y.s += hz * y.y * dt; p += Vector2(-v.y, v.x) * y.yan * .55; var hd := atan2(v.x, v.y); m.rotation.y = lerp_angle(m.rotation.y, hd, 1. - exp(-dt * 6)); var x := Vector3(p.x, sehir.h(p.y) + .13, p.y); m.position = x if m.position.distance_to(x) > 3 else m.position.lerp(x, 1. - exp(-dt * 8)); y.dt += dt
		var uz := p.distance_to(o); m.visible = uz < 95; if not m.visible or (uz > 25 and (kare + i) % (2 if uz < 50 else 4)) or (kam and uz > 6 and kam.is_position_behind(m.position)): continue
		m.guncelle(minf(y.dt, .2), hz); y.dt = 0.
