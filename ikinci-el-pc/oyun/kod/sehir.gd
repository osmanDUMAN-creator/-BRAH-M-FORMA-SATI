class_name Sehir extends Node3D
# sehir.glb + sehir.json -> sahne: malzemeler, cogaltilmis parcalar, carpisma, lambalar, gorus perdesi
var veri: Dictionary
var lambalar: Array[OmniLight3D] = []
var isiklar: Array = []      # trafik isigi lambalari
const LAMBA := {   # [renk, menzil, guc, gunduz de yanar mi]
	"s": [Color(1, .72, .42), 14., 7.5, false], "k": [Color(1, .78, .52), 7., 1.5, false], "a": [Color(1, .7, .38), 10., 3.6, false], "d": [Color(1, .9, .76), 6.5, 1.3, true],
	"i": [Color(1, .95, .88), 7.5, 1.5, true], "p": [Color(1, .84, .62), 11., 1.6, true], "m": [Color(1, .8, .5), 14., 3., false]}

static func kot(z: float, k: Array) -> float:
	for i in k.size() - 1:
		if z <= k[i + 1][0]: return lerpf(k[i][1], k[i + 1][1], clampf((z - k[i][0]) / (k[i + 1][0] - k[i][0]), 0, 1))
	return k[-1][1]
func h(z: float) -> float: return kot(z, veri.kot)

func gorus_yukle() -> void:
	var b := FileAccess.get_file_as_bytes("res://varlik/gorus.bin"); var im: Array[Image] = []; var n := 256
	for i in b.size() / (n * n): im.append(Image.create_from_data(n, n, false, Image.FORMAT_R8, b.slice(i * n * n, (i + 1) * n * n)))
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_R8, n, n, im.size(), false, im); set_meta("gorus", t)
	RenderingServer.global_shader_parameter_set("gorus", t); RenderingServer.global_shader_parameter_set("gorus_yer", Vector4(-170, -170, 340, 340))

func kur() -> void:
	veri = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/sehir.json")); gorus_yukle()
	var kok: Node = (load("res://varlik/sehir.glb") as PackedScene).instantiate(); add_child(kok)
	for m: MeshInstance3D in kok.find_children("*", "MeshInstance3D", true, false):
		var ad := str(m.name)
		if ad == "yuru": m.get_parent().remove_child(m); yurume(m.mesh); m.queue_free(); continue
		if ad.begins_with("g"): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; continue
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		M.kaplat(m.mesh); m.gi_mode = GeometryInstance3D.GI_MODE_STATIC
		if ad.begins_with("i"): m.visibility_range_end = 75; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if ad == "uzak": m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.ignore_occlusion_culling = true
	for f in [ornekler, arabalar, carpisma, isik_kur, perde, deniz]: await get_tree().process_frame; f.call()

func yurume(me: Mesh) -> void:
	var c := ConcavePolygonShape3D.new(); c.set_faces(me.get_faces()); c.backface_collision = true; var s := StaticBody3D.new(); var k := CollisionShape3D.new(); k.shape = c; s.add_child(k); s.name = "Yuru"; add_child(s)

static func donusum(o: Array, i := 0) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, o[i + 3]).scaled_local(Vector3(o[i + 4], o[i + 5], o[i + 6])), Vector3(o[i], o[i + 1], o[i + 2]))

const GOLGESIZ := ["ampul", "camasir", "kornis", "fkornis", "aplik", "demir", "pvc", "pvc3", "pvck", "fransiz", "ahsp", "bkapi", "kepenk", "kepenk2", "saksi1", "canak", "anten", "taban"]
func cogalt(ad: String, l: Array, renkli := true) -> MultiMeshInstance3D:
	var ic := ad.ends_with("#"); ad = ad.trim_suffix("#"); var n := MultiMeshInstance3D.new()
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = renkli; mm.mesh = M.model(ad); mm.instance_count = l.size()
	for i in l.size():
		mm.set_instance_transform(i, l[i][0]); if renkli: mm.set_instance_color(i, l[i][1])
	n.multimesh = mm; n.name = ad; add_child(n); var b := mm.mesh.get_aabb().size; var r := b.length()
	if r < 12.: n.visibility_range_end = clampf(r * 62., 32., 330.) + 30.; n.visibility_range_end_margin = 6.
	if ic: n.visibility_range_end = 34. if r > .35 else 20.
	if ic or r < .75 or ad in GOLGESIZ or ad.begins_with("pen_") or ad.begins_with("fpen_") or ad.begins_with("kapi") or ad.begins_with("sokak"): n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED if r < 2. else GeometryInstance3D.GI_MODE_STATIC
	return n

func ornekler() -> void:
	for g in veri.orn:
		var l := []
		for o in g[1]: l.append([donusum(o), Color(o[7], o[8], o[9])])
		cogalt(g[0], l)

func arabalar() -> void:
	var g := {}; var tk := {}; var te: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/araba.json")).teker
	for p in veri.park:
		var a := 0.; if absf(sin(p[3])) < .5: a = atan2(h(p[2] - 1.3) - h(p[2] + 1.3), 2.6) * (1. if cos(p[3]) > 0 else -1.)
		var t := Transform3D(Basis(Vector3.UP, p[3]) * Basis(Vector3.RIGHT, -a), Vector3(p[0], p[1], p[2])); var k := [p[4], int(floor(p[0] / 60.)), int(floor(p[2] / 60.))]
		if p[4] == "motor": t.basis = t.basis * Basis(Vector3.BACK, .16)
		g.get_or_add(k, []).append([t, Color(p[5][0], p[5][1], p[5][2])])
		if te.has(p[4]):
			var w: Array = te[p[4]]; var s: float = w[2] / .325
			for i in 4: tk.get_or_add([k[1], k[2]], []).append([t * Transform3D((Basis(Vector3.UP, PI) if i % 2 else Basis()) .scaled_local(Vector3.ONE * s), Vector3(-w[3] if i % 2 else w[3], w[2], w[0] if i < 2 else w[1])), Color.WHITE])
	for k in g: cogalt(k[0], g[k])
	for k in tk: cogalt("tekerlek", tk[k])

func carpisma() -> void:
	var s := StaticBody3D.new(); s.name = "Kutular"; add_child(s)
	for c in veri.carp:
		var k := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(absf(c[3]), absf(c[4]), absf(c[5])).max(Vector3.ONE * .02); k.shape = b; k.position = Vector3(c[0], c[1], c[2]); k.rotation.y = c[6]; s.add_child(k)

func isik_kur() -> void:
	for l in veri.lamba:
		var t: Array = LAMBA[l[3]]; var o := OmniLight3D.new(); o.position = Vector3(l[0], l[1], l[2]); o.light_color = t[0]; o.omni_range = t[1]; o.light_energy = t[2]; o.omni_attenuation = 1.3; o.light_specular = .35; o.distance_fade_enabled = true; o.distance_fade_begin = 42. if l[3] in ["s", "m"] else 24.; o.distance_fade_length = 14.; o.set_meta("tur", l[3]); o.set_meta("guc", t[2]); o.light_volumetric_fog_energy = .6; add_child(o); lambalar.append(o)

func gece_ayarla(g: float) -> void:
	for o in lambalar:
		var t: Array = LAMBA[o.get_meta("tur")]; var k := 1. if t[3] else smoothstep(.2, .5, g); o.visible = k > .01; o.light_energy = o.get_meta("guc") * k

func perde() -> void:   # gorus engelleyen binalar: arkalarindaki hicbir sey cizilmez
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for k in veri.kap:
		var a := Vector3(k[0] + .35, k[2], k[4] + .35); var b := Vector3(k[1] - .35, k[3] - .2, k[5] - .35); var t := v.size(); if a.x >= b.x or a.z >= b.z: continue
		for i in 8: v.append(Vector3(b.x if i & 1 else a.x, b.y if i & 2 else a.y, b.z if i & 4 else a.z))
		for q in [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]: ix.append(t + q)
	var o := ArrayOccluder3D.new(); o.set_arrays(v, ix); var n := OccluderInstance3D.new(); n.occluder = o; add_child(n)

func deniz() -> void:
	for d in [[-170., 110.3, 340., 110., 136, 44], [-1500., 220.3, 3000., 1300., 12, 6], [-1500., 110.3, 1330., 110., 6, 2], [170., 110.3, 1330., 110., 6, 2]]:
		var p := PlaneMesh.new(); p.size = Vector2(d[2], d[3]); p.subdivide_width = d[4]; p.subdivide_depth = d[5]; var m := MeshInstance3D.new(); m.mesh = p; m.material_override = M.al("su"); m.position = Vector3(d[0] + d[2] / 2, -1.35, d[1] + d[3] / 2); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 1.; add_child(m)
