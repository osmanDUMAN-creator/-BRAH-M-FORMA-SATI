extends Node3D
# Gelistirme araci: modelleri izgara halinde gosterir. -- <cikti.png> <ad,ad,...>
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var l := a[1].split(","); var n := ceili(sqrt(l.size() * 1.6))
	var im: Array[Image] = [Image.create(1, 1, false, Image.FORMAT_R8)]; im[0].fill(Color.WHITE); im.append(im[0]); var t3 := ImageTexture3D.new(); t3.create(Image.FORMAT_R8, 1, 1, 2, false, im); RenderingServer.global_shader_parameter_set("gorus", t3)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); var s := Sky.new(); s.sky_material = ProceduralSkyMaterial.new(); e.environment.background_mode = Environment.BG_SKY; e.environment.sky = s; e.environment.tonemap_mode = Environment.TONE_MAPPER_AGX; add_child(e)
	var g := DirectionalLight3D.new(); g.rotation_degrees = Vector3(-40, -30, 0); g.shadow_enabled = true; g.light_energy = 1.6; add_child(g)
	for i in l.size():
		var me := MeshInstance3D.new(); me.mesh = M.model(l[i]); var b := me.mesh.get_aabb(); var k := .85 / maxf(b.size.x, maxf(b.size.y, b.size.z)); me.scale = Vector3.ONE * k; add_child(me)
		var x := (i % n) * 1.05; var y := -(i / n) * 1.15; me.position = Vector3(x, y, 0) - (b.get_center() * k); if a.size() > 2: me.rotation.y = float(a[2])
		var y3 := Label3D.new(); y3.text = l[i]; y3.font_size = 22; y3.pixel_size = .005; y3.position = Vector3(x, y - .5, .3); add_child(y3)
	var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; var r := ceili(l.size() / float(n)); c.size = maxf(r * 1.17, n * 1.05 * 9 / 16.); c.position = Vector3((n - 1) * .525, -(r - 1) * .575, 0) + Vector3(0, .9, 5); add_child(c); c.look_at(Vector3((n - 1) * .525, -(r - 1) * .575 - .03, 0))
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
