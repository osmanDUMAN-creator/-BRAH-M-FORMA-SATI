class_name Ses extends Node
# Tek seferlik sesler, 3B sesler ve ortam (sehir, deniz, ic mekan)
var depo := {}; var ortam := {}; var havuz: Array[AudioStreamPlayer] = []; var hz := 0; var ana := 1.
func _ready() -> void:
	for a in ["sehir", "deniz", "ic"]: var p := AudioStreamPlayer.new(); p.stream = al(a); p.volume_db = -60; add_child(p); p.play(); ortam[a] = p
	for i in 8: var p := AudioStreamPlayer.new(); add_child(p); havuz.append(p)
func al(a: String) -> AudioStream:
	if not depo.has(a): depo[a] = load("res://ses/%s.wav" % a)
	return depo[a]
func cal(a: String, db := -8., perde := 1.) -> void: var p := havuz[hz]; hz = (hz + 1) % 8; p.stream = al(a); p.volume_db = db; p.pitch_scale = perde; p.play()
func cal3(a: String, y: Vector3, db := 0.) -> void:
	var p := AudioStreamPlayer3D.new(); p.stream = al(a); p.unit_size = 9.; p.max_distance = 120.; p.volume_db = db; p.pitch_scale = randf_range(.94, 1.06); add_child(p); p.global_position = y; p.finished.connect(p.queue_free); p.play()
func surekli(a: String, d: Node3D, db := -8., boy := 5.) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new(); p.stream = al(a); p.unit_size = boy; p.max_distance = 60.; p.volume_db = db; d.add_child(p); p.play(randf() * 2.); return p
func ortam_ayarla(dt: float, deniz: float, ic: bool) -> void:
	var h := {"sehir": -17. if not ic else -31., "deniz": lerpf(-55., -12., deniz) if not ic else -50., "ic": -24. if ic else -60.}
	for k in h: ortam[k].volume_db = move_toward(ortam[k].volume_db, h[k], dt * 40.)
func seviye(v: float) -> void: ana = v; AudioServer.set_bus_volume_db(0, linear_to_db(maxf(v, .0001))); AudioServer.set_bus_mute(0, v < .01)
