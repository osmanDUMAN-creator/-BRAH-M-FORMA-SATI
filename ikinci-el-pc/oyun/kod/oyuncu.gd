class_name Oyuncu extends CharacterBody3D
# Fareyle bak, WASD ile yuru, Shift kos. V: birinci / ucuncu sahis.
var kam := Camera3D.new(); var kol := SpringArm3D.new(); var beden: Insan; var elde := Node3D.new()
var yaw := PI; var egim := 0.; var hassas := 1.; var serbest := false; var ucuncu := false; var adim := 0.; var sallan := 0.; var yon := PI
var odak = null            # [bakilan yer, kamera yeri, ekran kaymasi]
var od_t := 0.; var od_son := []; var hedef_hiz := 0.
signal adim_atti(ic: bool)

func _ready() -> void:
	var c := CollisionShape3D.new(); var k := CapsuleShape3D.new(); k.radius = .27; k.height = 1.76; c.shape = k; c.position.y = .88; add_child(c)
	floor_max_angle = deg_to_rad(56); floor_snap_length = .45; safe_margin = .02; kam.fov = 72; kam.near = .05; kam.far = 2600; kam.top_level = true; add_child(kam); kam.make_current(); kam.add_child(elde); elde.position = Vector3(.0, -.52, -.62)
	beden = Insan.yap("oyuncu", 0); add_child(beden); kol.spring_length = 2.9; kol.position = Vector3(0, 1.62, 0); var s := SphereShape3D.new(); s.radius = .18; kol.shape = s; kol.add_excluded_object(get_rid()); add_child(kol)
func fare(e: InputEventMouseMotion) -> void:
	yaw = wrapf(yaw - e.relative.x * .0023 * hassas, -PI, PI); egim = clampf(egim - e.relative.y * .0021 * hassas, -1.45, 1.4)
func isinla(p: Vector3, a: float) -> void: position = p; velocity = Vector3.ZERO; yaw = a; yon = a + PI; egim = 0; reset_physics_interpolation()
func ileri() -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))

func _physics_process(dt: float) -> void:
	var g := Vector2.ZERO
	if serbest: g = Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)), float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))).limit_length(1.)
	var kos := Input.is_physical_key_pressed(KEY_SHIFT); hedef_hiz = 7.6 if kos and g.y <= 0.1 else 3.9; var v := (Vector3(cos(yaw), 0, -sin(yaw)) * g.x - ileri() * g.y) * hedef_hiz; var a := 1. - exp(-dt * (11. if is_on_floor() else 2.5))
	velocity.x = lerpf(velocity.x, v.x, a); velocity.z = lerpf(velocity.z, v.z, a); velocity.y = velocity.y - 15. * dt if not is_on_floor() else -1.
	if serbest and Input.is_physical_key_pressed(KEY_SPACE) and is_on_floor(): velocity.y = 4.6
	basamak(dt); move_and_slide(); if position.y < -8: isinla(Vector3(-54.5, .3, 20.5), PI)
	var h := Vector2(velocity.x, velocity.z).length(); if is_on_floor(): adim += h * dt
	if adim > (2.3 if h > 5 else 1.55): adim = 0; adim_atti.emit(position.x > -59 and position.x < -50 and position.z > 5 and position.z < 16.4)
	if h > .4: yon = lerp_angle(yon, atan2(velocity.x, velocity.z), 1. - exp(-dt * 10))
	beden.rotation.y = yon if ucuncu else yaw + PI; beden.guncelle(dt, h)
func basamak(dt: float) -> void:   # kaldirim gibi alcak engelleri tirman
	var y := Vector3(velocity.x, 0, velocity.z) * dt; if not is_on_floor() or y.length() < .004: return
	var ek := y.normalized() * maxf(y.length(), .12); if not test_move(global_transform, ek): return
	var u := global_transform.translated(Vector3.UP * .32); if test_move(global_transform, Vector3.UP * .32) or test_move(u, ek): return
	var c := KinematicCollision3D.new(); if test_move(u.translated(ek), Vector3.DOWN * .32, c) and c.get_normal().y > .7: position.y += .32 + c.get_travel().y + .01

func _process(dt: float) -> void:
	var h := Vector2(velocity.x, velocity.z).length(); sallan += h * dt * 1.9; var goz := get_global_transform_interpolated().origin + Vector3(0, 1.66, 0); var yy := Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, egim), goz)
	if ucuncu: kol.rotation = Vector3(egim * .8 - .06, yaw, 0); yy.origin = kol.global_transform * Vector3(.42, 0, kol.get_hit_length())
	else: yy.origin += yy.basis.x * sin(sallan) * .018 * minf(h / 4, 1) + Vector3(0, absf(cos(sallan)) * .03 * minf(h / 4, 1.2) - .015, 0)
	if odak: od_son = odak; od_t = minf(1, od_t + dt * 2.6)
	else: od_t = maxf(0, od_t - dt * 3.2)
	var e := smoothstep(0., 1., od_t); kam.h_offset = 0; kam.fov = lerpf(72. + clampf(h - 4.5, 0, 3) * 1.6, 50., e)
	if e > 0: var o := Transform3D(Basis(), od_son[1]).looking_at(od_son[0]); yy = yy.interpolate_with(o, e); kam.h_offset = od_son[2] * e
	kam.global_transform = yy; beden.orgu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if ucuncu and od_t < .4 else GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; elde.visible = od_t < .3 and not ucuncu; elde.position.y = -.52 + sin(sallan * 2) * .008 * minf(h / 4, 1)
