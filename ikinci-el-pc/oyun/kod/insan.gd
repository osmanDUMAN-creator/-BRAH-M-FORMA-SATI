class_name Insan extends Node3D
# Iskeletli insan. Kemiklerin durus ekseni dunya eksenidir; her uzuv icin yalnizca "hangi yone baksin" hesaplanir.
const UST := [Color(1, 1, 1), Color(.55, .75, 1.2), Color(1.25, 1.05, .85), Color(.7, 1.05, .8), Color(1.3, .7, .6), Color(1.4, 1.35, 1.2), Color(.6, .6, .65), Color(1.1, .9, 1.3)]
const ALT := [Color(1, 1, 1), Color(.7, .7, .75), Color(1.2, 1.1, .95), Color(.8, .9, 1.15)]
const SAC := [Color(1, 1, 1), Color(1.5, 1.15, .8), Color(.6, .55, .5), Color(1, .85, .7)]
var tur: String; var isk: Skeleton3D; var orgu: MeshInstance3D; var k := {}; var d := {}; var p0: Vector3; var boy := 1.7
var faz := randf() * 6.; var t := randf() * 20.; var hiz := 0.; var tut := 0.; var konus := 0.; var bakis := 0.; var konus_h := 0.

static func yap(ad: String, tohum := -1) -> Insan:
	var i := Insan.new(); i.kur(ad, tohum); return i
func kur(ad: String, tohum: int) -> void:
	tur = ad; var s: Node3D = (load("res://varlik/insan/%s.glb" % ad) as PackedScene).instantiate(); add_child(s); isk = s.find_children("*", "Skeleton3D", true, false)[0]; orgu = s.find_children("*", "MeshInstance3D", true, false)[0]
	for q in orgu.mesh.get_surface_count():
		var e := orgu.mesh.surface_get_material(q); if e and not e is ShaderMaterial: orgu.mesh.surface_set_material(q, M.insan(ad, e.resource_name == "sac"))
	for b in isk.get_bone_count(): k[isk.get_bone_name(b)] = b
	for y in ["l", "r"]: for q in [["upperarm", "lowerarm"], ["lowerarm", "hand"], ["thigh", "calf"], ["calf", "foot"]]: d[q[0] + y] = isk.get_bone_rest(k["%s_%s" % [q[1], y]]).origin.normalized()
	p0 = isk.get_bone_rest(k.pelvis).origin; boy = orgu.mesh.get_aabb().size.y; if ad == "bey": scale = Vector3.ONE * .93
	var h := tohum if tohum >= 0 else randi(); var renk := func(l: Array, n: int) -> Vector3: var c: Color = l[(h / n) % l.size()]; return Vector3(c.r, c.g, c.b)
	if h: orgu.set_instance_shader_parameter("ust", renk.call(UST, 1)); orgu.set_instance_shader_parameter("alt_", renk.call(ALT, 8)); orgu.set_instance_shader_parameter("sac", Vector3.ONE if ad in ["dede", "teyze"] else renk.call(SAC, 32))
	orgu.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; guncelle(0)

func uzuv(a: String, b: String, s: String, x: Vector3, y: Vector3) -> Quaternion:
	var q1 := Quaternion(d[a + s], x.normalized()); var q2 := Quaternion(d[b + s], y.normalized()); isk.set_bone_pose_rotation(k[a + "_" + s], q1); isk.set_bone_pose_rotation(k[b + "_" + s], q1.inverse() * q2); return q2
func soyle(sn := 2.5) -> void: konus_h = sn
func guncelle(dt: float, yeni := 0.) -> void:
	t += dt; hiz += (yeni - hiz) * minf(1, dt * 9); konus_h -= dt; konus = move_toward(konus, 1. if konus_h > 0 else 0., dt * 4)
	var w := minf(1, hiz / 1.4); var kos := clampf((hiz - 2.) / 2.6, 0, 1); faz += hiz * dt * lerpf(4.3, 2.75, kos) * 1.75 / boy; var ks := konus
	for y in [["l", 0., 1.], ["r", PI, -1.]]:
		var s: String = y[0]; var e: float = y[1]; var sx: float = y[2]; var f := faz + e; var A := sin(f) * lerpf(.42, .78, kos) * w + kos * .12; var B := A - (.06 + pow(maxf(0, cos(f)), 1.3) * lerpf(.85, 1.5, kos) * w)
		var bq := uzuv("thigh", "calf", s, Vector3(sx * .03, -cos(A), sin(A)), Vector3(sx * .02, -cos(B), sin(B))); isk.set_bone_pose_rotation(k["foot_" + s], bq.inverse() * Quaternion(Vector3.RIGHT, maxf(-.2, -B * .9) * w))
		var ka := -sin(f) * lerpf(.38, .85, kos) * w + .04 + sin(t * 1.1 + e) * .02; var kd := lerpf(.18, 1.45, kos) * w + .12; var u := Vector3(sx * (.2 - kos * .02), -cos(ka), sin(ka)); var l := Vector3(sx * lerpf(.08, -.12, kos), -cos(ka + kd), sin(ka + kd))
		if tut > 0: u = u.lerp(Vector3(sx * .3, -.95, .18), tut); l = l.lerp(Vector3(-sx * .16, -.08, 1), tut)
		if ks > 0: var j := ks * (.55 + .45 * sin(t * 2.1) if s == "l" else .5 + .5 * sin(t * 1.7 + 2)); u.z = lerpf(u.z, .35, j); l = l.lerp(Vector3(sx * (.25 + .2 * sin(t * 4.1 + e)), .25 + .25 * sin(t * 3.3 + e), .85), j)
		uzuv("upperarm", "lowerarm", s, u, l)
	isk.set_bone_pose_position(k.pelvis, p0 + Vector3(0, (absf(cos(faz)) - .6) * lerpf(.035, .075, kos) * w, 0)); isk.set_bone_pose_rotation(k.pelvis, Quaternion(Vector3.UP, sin(faz) * -.1 * w))
	var n := sin(t * 1.6) * .012; isk.set_bone_pose_rotation(k.spine_01, Quaternion(Vector3.RIGHT, lerpf(.03 * w, .2, kos) + tut * -.05)); isk.set_bone_pose_rotation(k.spine_02, Quaternion(Vector3.UP, sin(faz) * .16 * w)); isk.set_bone_pose_rotation(k.spine_03, Quaternion(Vector3.RIGHT, n)); isk.set_bone_pose_rotation(k.neck_01, Quaternion(Vector3.RIGHT, -kos * .12 - n))
	isk.set_bone_pose_rotation(k.head, Quaternion(Vector3.UP, clampf(bakis, -1.1, 1.1) + sin(t * .43) * .16 * (1 - w) * (1 - ks)) * Quaternion(Vector3.RIGHT, ks * sin(t * 3.1) * .05))
