class_name Bilgisayar extends Object
# Kasanin 3B modelini takili parcalara gore kurar. +z on yuz, +x acilan yan kapak.
const BOY := Vector3(.22, .47, .44)
const NOKTA := {"gpu": Vector3(.05, .2, -.02), "cpu": Vector3(.05, .34, -.09), "ram": Vector3(.03, .425, .07), "disk": Vector3(.05, .115, .13), "psu": Vector3(.05, .06, -.12)}
const ISIKLAR := [Color("25e0c0"), Color("ff4fa0"), Color("ffb020"), Color("4f8cff")]
static var depo := {}
static var uvler := {}
static var mt: ShaderMaterial
static var camMt: StandardMaterial3D
static var camMe: Mesh

class Orgu:
	var p := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var c := PackedFloat32Array(); var ix := PackedInt32Array()
	func nokta(a: Vector3, b: Vector3, q: Vector2, k: Color, e: float, r: float, m: float) -> void:
		p.append(a); n.append(b); u.append(q); u2.append(Vector2(r, m)); c.append_array([k.r, k.g, k.b, e])
	func dort(a: Vector3, b: Vector3, d: Vector3, f: Vector3, nn: Array, uv: Array, k: Color, e: float, r: float, m: float) -> void:   # a,b,d,f onden bakinca saatin tersine
		var t := p.size(); nokta(a, nn[0], Vector2(uv[0], uv[3]), k, e, r, m); nokta(b, nn[1], Vector2(uv[2], uv[3]), k, e, r, m); nokta(d, nn[2], Vector2(uv[2], uv[1]), k, e, r, m); nokta(f, nn[3], Vector2(uv[0], uv[1]), k, e, r, m); ix.append_array([t, t + 2, t + 1, t, t + 3, t + 2])
	func kutu(b: Vector3, o: Vector3, k: Color, r := .5, m := 0., e := 0., yuz := {}, pah := .002) -> void:
		var h := b / 2.; var q := minf(pah, minf(h.x, minf(h.y, h.z)) * .6); var bz: Array = Bilgisayar.uv("beyaz")
		for y in [["on", Vector3.RIGHT, Vector3.UP, Vector3.BACK], ["arka", Vector3.LEFT, Vector3.UP, Vector3.FORWARD], ["sag", Vector3.FORWARD, Vector3.UP, Vector3.RIGHT], ["sol", Vector3.BACK, Vector3.UP, Vector3.LEFT], ["ust", Vector3.RIGHT, Vector3.FORWARD, Vector3.UP], ["alt", Vector3.RIGHT, Vector3.BACK, Vector3.DOWN]]:
			var U: Vector3 = y[1]; var V: Vector3 = y[2]; var N: Vector3 = y[3]; var hu := absf(U.dot(h)); var hv := absf(V.dot(h)); var hn := absf(N.dot(h)); var c0 := o + N * hn; var a := hu - q; var d := hv - q; var nn := [N, N, N, N]
			dort(c0 - U * a - V * d, c0 + U * a - V * d, c0 + U * a + V * d, c0 - U * a + V * d, nn, Bilgisayar.uv(yuz[y[0]]) if yuz.has(y[0]) else bz, k, e, r, m)
			if q > .0004:   # kenar pahlari: her yuz kendi yarisini 45 derece yumusatilmis normalle kapatir
				var s := .7071
				for w in [[U, V, hu, hv], [V, -U, hv, hu], [-U, -V, hu, hv], [-V, U, hv, hu]]:
					var A: Vector3 = w[0]; var B: Vector3 = w[1]; var ha: float = w[2]; var hb: float = w[3]; var n1 := (N + A) * s; var i0 := c0 + A * (ha - q); var o0 := o + N * (hn - q * .5) + A * (ha - q * .5)
					dort(i0 - B * (hb - q), o0 - B * (hb - q), o0 + B * (hb - q), i0 + B * (hb - q), [N, n1, n1, N], bz, k, e, r, m)
	func boru(l: Array, r0: float, k: Color, r := .7, nk := 7) -> void:
		var bz: Array = Bilgisayar.uv("beyaz"); var ku := Curve3D.new(); ku.bake_interval = .012
		for i in l.size(): var a: Vector3 = l[maxi(i - 1, 0)]; var b: Vector3 = l[mini(i + 1, l.size() - 1)]; ku.add_point(l[i], -(b - a) / 6., (b - a) / 6.)
		var ps := ku.get_baked_points(); var e := Vector3.ZERO; var t0 := p.size()
		for i in ps.size():
			var t := (ps[mini(i + 1, ps.size() - 1)] - ps[maxi(i - 1, 0)]).normalized(); if e == Vector3.ZERO: e = t.cross(Vector3.BACK if absf(t.z) < .9 else Vector3.RIGHT).normalized()
			e = (e - t * e.dot(t)).normalized(); var g := t.cross(e)
			for j in nk + 1: var a := TAU * j / nk; var d := e * cos(a) + g * sin(a); nokta(ps[i] + d * r0, d, Vector2((bz[0] + bz[2]) / 2, (bz[1] + bz[3]) / 2), k, 0., r, 0.)
			if i: for j in nk: var a := t0 + (i - 1) * (nk + 1) + j; var b := a + nk + 1; ix.append_array([a, b, a + 1, a + 1, b, b + 1])
	func halka(o: Vector3, r0: float, r1: float, k: Color, e: float) -> void:   # +z'ye bakan parlak halka
		var bz: Array = Bilgisayar.uv("beyaz")
		for i in 32:
			var a := TAU * i / 32; var b := TAU * (i + 1) / 32; var A := Vector3(cos(a), sin(a), 0); var B := Vector3(cos(b), sin(b), 0); var z := Vector3.BACK
			dort(o + A * r1, o + B * r1, o + B * r0, o + A * r0, [z, z, z, z], bz, k, e, .3, 0.)
	func orgu() -> ArrayMesh:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_TEX_UV2] = u2; a[Mesh.ARRAY_CUSTOM0] = c; a[Mesh.ARRAY_INDEX] = ix
		var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return me

static func uv(ad: String) -> Array:
	if uvler.is_empty(): uvler = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/pc.json"))
	return uvler[ad]
static func hx(s: String) -> Color: return Color(s).srgb_to_linear()
static func gr(v: float) -> Color: return Color(v, v, v)

static func orgu(pc: Dictionary, acik := false) -> Mesh:
	var p: Dictionary = pc.p; var key := "%d,%d,%s,%s" % [pc.kasa, pc.renk, pc.toz, acik]
	for t in Mantik.SIRA: key += "," + (str(p[t].s) if p[t] else "x")
	if depo.has(key): return depo[key]
	var Y := Orgu.new(); var T: bool = pc.toz; var w := BOY.x; var h := BOY.y; var d := BOY.z; var eski: bool = pc.kasa == 0; var beyaz: bool = pc.kasa == 3; var cam: bool = pc.kasa >= 2
	var tz := func(c: Color, k := .5) -> Color: return c.lerp(Color(.36, .32, .26) * Color(k, k, k) * 1.6, k * .55) if T else c
	var gov: Color = tz.call(hx("b9b29d") if eski else hx("e4e6e6") if beyaz else hx("17191b"), .5); var ic: Color = tz.call(hx("8d8f8c") if eski else hx("cfd3d3") if beyaz else hx("1c1f21"), .8); var r := .8 if T else .42; var m := .1 if eski else .25; var rgb: Color = ISIKLAR[pc.renk].srgb_to_linear()
	Y.kutu(Vector3(w, .012, d), Vector3(0, h - .006, 0), gov, r, m, 0, {}, .004); Y.kutu(Vector3(w, .014, d), Vector3(0, .022, 0), gov, r, m, 0, {}, .004); Y.kutu(Vector3(.01, h - .03, d), Vector3(-w / 2 + .005, h / 2 + .008, 0), gov, r, m); Y.kutu(Vector3(w, h - .03, .01), Vector3(0, h / 2 + .008, -d / 2 + .005), gov, r, m, 0, {"arka": "izgara"})
	for s in [-1, 1]: for t in [-1, 1]: Y.kutu(Vector3(.03, .016, .04), Vector3(s * .08, .008, t * .16), gr(.02), .9)
	for s in [-1, 1]: Y.kutu(Vector3(.012, h - .03, .014), Vector3(w / 2 - .006, h / 2, s * (d / 2 - .012)), gov, r, m)
	if eski:
		Y.kutu(Vector3(w, h - .02, .02), Vector3(0, h / 2 + .008, d / 2), gov, r, m, 0, {}, .006); Y.kutu(Vector3(.15, .042, .012), Vector3(0, h - .075, d / 2 + .008), gov * .85, .5); Y.kutu(Vector3(.02, .008, .01), Vector3(.05, h - .085, d / 2 + .015), gr(.2)); Y.kutu(Vector3(.15, .03, .012), Vector3(0, h - .13, d / 2 + .008), gov * .8, .5); Y.kutu(Vector3(.03, .03, .012), Vector3(0, h - .2, d / 2 + .01), gr(.72), .3, .4); Y.kutu(Vector3(.008, .005, .01), Vector3(.03, h - .2, d / 2 + .012), Color(.2, 1, .3), .5, 0, 2)
		for i in 7: Y.kutu(Vector3(.12, .005, .006), Vector3(0, .06 + i * .016, d / 2 + .011), gr(.05))
	else:
		Y.kutu(Vector3(w, h - .02, .012), Vector3(0, h / 2 + .008, d / 2 - .002), Color(2.6, 2.65, 2.65) if beyaz else gr(1), r, m, 0, {"on": "izgara"}); var n := 1 if pc.kasa == 1 else 3
		for i in n:
			var y := .25 if n == 1 else .1 + i * .135; if cam: Y.halka(Vector3(0, y, d / 2 + .0052), .054, .0605, rgb, 2.4)
			Y.kutu(Vector3(.125, .125, .02), Vector3(0, y, d / 2 - .03), gr(1), .6, 0, 0, {"arka": "fan"})
			if n == 1: Y.halka(Vector3(0, y, d / 2 + .0052), .057, .06, gr(.25), 0.)
		Y.kutu(Vector3(.012, .004, .004), Vector3(.06, h - .02, d / 2 + .004), gr(1), .5, 0, 2)
	if not cam and not acik: Y.kutu(Vector3(.008, h - .03, d - .02), Vector3(w / 2 - .002, h / 2 + .008, 0), gov, r, m)
	if cam or acik:
		Y.kutu(Vector3(.004, .32, .3), Vector3(-.085, .295, -.05), tz.call(gr(1.6), .7), .5, .1, 0, {"sag": "anakart"}); Y.kutu(Vector3(w - .03, .004, d - .03), Vector3(0, .1, 0), ic, .55, .3); if not eski: Y.kutu(Vector3(.004, .075, d - .16), Vector3(w / 2 - .02, .062, .06), ic, .55, .3)
		Y.kutu(Vector3(.02, .05, .11), Vector3(-.075, .4, -.14), Color(.08, .09, .1), .5, .5)
		for i in 5: Y.kutu(Vector3(.024, .012, .014), Vector3(-.075, .30 + i * .02, -.176), gr(.03), .6)      # arka baglanti kutulari
		for i in 8: Y.kutu(Vector3(.012, .009, .009), Vector3(-.077, .385 - i * .0115, -.112), Color(.10, .11, .12), .35, .5)
		for q in [[.225, .2], [.17, .16], [.14, .08]]: Y.kutu(Vector3(.011, .007, q[1]), Vector3(-.078, q[0], -.18 + q[1] / 2), gr(.03) if not cam else gr(.5), .4, .4)
		if p.psu: Y.kutu(Vector3(.15, .08, .15), Vector3(-.01, .062, -.12), tz.call(gr(1.3)), .55, .3, 0, {"sag": "psu", "sol": "psu"})
		if p.cpu:
			var bs: int = p.cpu.s; var H: float = [.05, .1, .125, .14][bs]; var z := -.07; var y := .345; Y.kutu(Vector3(.02, .06, .06), Vector3(-.075, y, z), Color(.6, .55, .5), .3, .9)
			for i in 14: Y.kutu(Vector3(H, .0016, .075 + bs * .008), Vector3(-.065 + H / 2, y - .052 + i * .008, z), tz.call(Color(.72, .74, .76), .7), .32, .9, 0, {}, 0)
			if bs: for q in [-.022, 0., .022]: Y.boru([Vector3(-.07, y + q, z + .02), Vector3(-.065 + H * .5, y + q, z + .021), Vector3(-.066 + H, y + q, z + .02)], .003, Color(.72, .42, .26), .25)
			Y.kutu(Vector3(.012, .112, .1), Vector3(-.06 + H, y, z), gr(1.5), .55, 0, 0, {"sag": "fan"}); if bs > 1: Y.kutu(Vector3(.004, .118, .106), Vector3(-.063 + H, y, z), rgb, .5, 0, 1.6)
		if p.ram:
			var n: int = [1, 2, 4][p.ram.s]
			for i in 4: Y.kutu(Vector3(.008, .14, .005), Vector3(-.08, .355, .028 + i * .0135), gr(.03), .5)
			for i in n:
				Y.kutu(Vector3(.042, .135, .006), Vector3(-.062, .355, .028 + i * .0135), tz.call(Color(.13, .14, .16) if p.ram.s else Color(.03, .16, .1)), .4, .4); if p.ram.s: Y.kutu(Vector3(.004, .13, .006), Vector3(-.04, .355, .028 + i * .0135), rgb, .4, 0, 2.6 if p.ram.s > 1 else .15)
		if p.gpu and p.gpu.s:
			var s: int = p.gpu.s; var L: float = [0, .17, .21, .25, .29, .315][s]; var H: float = [0, .028, .036, .044, .054, .062][s]; var z := -.2 + L / 2; var y := .205
			Y.kutu(Vector3(.115, H, L), Vector3(-.018, y, z), tz.call(gr(1), .8), .45, .2, 0, {"alt": "gpu"}, .004); Y.kutu(Vector3(.115, .004, L), Vector3(-.018, y + H / 2 + .002, z), tz.call(Color(.55, .57, .6) if s > 3 else gr(.075), .9), .35, .7); Y.kutu(Vector3(.003, H * .7, L * .9), Vector3(.041, y, z), tz.call(gr(1.6), .3), .4, .3, 0, {"sag": "gpu"})
			if s > 1:
				Y.kutu(Vector3(.003, .005, L * .8), Vector3(.0425, y + H * .42, z), rgb, .4, 0, 3. if s > 2 else 1.2)
				for q in [0., .012, .006]: Y.boru([Vector3(.03 - q * .3, y + H / 2, z + .02 + q), Vector3(.045, y + .05, z + .06 + q), Vector3(.005, y + .02, .165 + q), Vector3(-.04, .1, .16 + q)], .0036, gr(.018), .65)
		if p.disk:
			if p.disk.s == 0: Y.kutu(Vector3(.1, .026, .146), Vector3(0, .117, .12), tz.call(Color(.62, .64, .66)), .35, .8, 0, {"ust": "disk"}, .003)
			else: Y.kutu(Vector3(.07, .008, .1), Vector3(0, .107, .12), tz.call(gr(1)), .4, .2, 0, {"ust": "disk"})
		Y.boru([Vector3(-.07, .3, .1), Vector3(-.02, .28, .14), Vector3(-.03, .2, .17), Vector3(-.05, .1, .16)], .008, gr(.02), .7); Y.boru([Vector3(-.07, .44, -.13), Vector3(-.03, .455, -.16), Vector3(-.06, .3, -.195), Vector3(-.05, .1, -.18)], .005, gr(.02), .7); Y.boru([Vector3(-.075, .16, .09), Vector3(-.05, .15, .12), Vector3(-.02, .13, .19), Vector3(0, .11, .17)], .003, Color(.35, .02, .02), .5)
		if cam: Y.kutu(Vector3(.003, .003, d - .06), Vector3(w / 2 - .03, h - .02, 0), rgb, .4, 0, 2.8)
	var g := Y.orgu(); if not mt: mt = M.yeni(preload("res://golge/pc.gdshader"), {tA = M.doku("pc_a.png")})
	g.surface_set_material(0, mt); depo[key] = g; if depo.size() > 90: depo.erase(depo.keys()[0])
	return g

static func dugum(pc: Dictionary, acik := false) -> Node3D:
	var g := Node3D.new(); var m := MeshInstance3D.new(); m.mesh = orgu(pc, acik); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.add_child(m)
	if pc.kasa >= 2 and not acik:
		if not camMt:
			camMt = StandardMaterial3D.new(); camMt.albedo_color = Color(.02, .03, .035, .16); camMt.roughness = .04; camMt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; camMt.metallic_specular = .7
			var q := QuadMesh.new(); q.size = Vector2(BOY.z - .03, BOY.y - .035); q.material = camMt; camMe = q
		var c := MeshInstance3D.new(); c.mesh = camMe; c.rotation.y = PI / 2; c.position = Vector3(BOY.x / 2, BOY.y / 2 + .008, 0); c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.add_child(c)
	return g
