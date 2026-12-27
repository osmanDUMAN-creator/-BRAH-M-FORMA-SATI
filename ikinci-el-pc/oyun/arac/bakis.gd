extends Node3D
# Gelistirme araci: sehirden kareler. -- <cikti oneki> <kalite> <saat> x,y,z,hx,hy,hz[;...]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var g := Gokyuzu.new(); g.kalite = int(a[1]); g.saat = float(a[2]); add_child(g); var t := Time.get_ticks_msec(); var s := Sehir.new(); add_child(s); await s.kur(); print("kurulum ms ", Time.get_ticks_msec() - t); s.gece_ayarla(g.gece); g.saat_ayarla(g.saat)
	var c := Camera3D.new(); c.fov = 68; c.far = 2500; c.near = .06; add_child(c); get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; get_viewport().scaling_3d_scale = 1.; get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA; var i := 0
	for k in a[3].split(";"):
		var v := k.split_floats(","); c.position = Vector3(v[0], v[1], v[2]); c.look_at(Vector3(v[3], v[4], v[5]))
		for q in 4 if g.kalite < 3 else 14: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s%d.png" % [a[0], i]); i += 1
		print("kare ", i, " cizim ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " ucgen ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
