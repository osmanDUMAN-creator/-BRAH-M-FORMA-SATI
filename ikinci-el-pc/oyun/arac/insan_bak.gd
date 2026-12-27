extends Node3D
func _ready() -> void:
	RenderingServer.render_loop_enabled = false; var g := Gokyuzu.new(); g.kalite = 0; g.saat = 14.; add_child(g); var i := 0
	for a in ["oyuncu", "adam", "dede", "usta", "bey", "kiz", "hanim", "genc", "esnaf", "ogrenci", "teyze", "sporcu"]:
		var m := Insan.yap(a, i * 37 + 5); add_child(m); m.position = Vector3((i % 6) * 1.1 - 2.75, 0, -2.6 * (i / 6)); i += 1; m.rotation.y = 0. if i < 7 else .6
		for q in 60: m.guncelle(.03, 1.5 if i % 2 else 0.)
	var c := Camera3D.new(); add_child(c); c.position = Vector3(0, 1.9, 4.6); c.look_at(Vector3(0, .9, 0)); c.fov = 60; await get_tree().process_frame; RenderingServer.render_loop_enabled = true
	for q in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0]); get_tree().quit()
