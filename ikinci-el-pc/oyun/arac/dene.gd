extends Node
# Otomatik deneme: -- <mod>  (mantik: bastan sona bir satis | gez: ulasilabilirlik | kare <onek> <kalite> <durum,...>)
var y: Oyun; var hata := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var t := Time.get_ticks_msec(); y = load("res://ana.tscn").instantiate(); y.ayar_oto = false
	add_child(y); if not y.hazir: await y.kuruldu
	y.ayar_oto = false; print("acilis ms ", Time.get_ticks_msec() - t); y.oyn = Mantik.new(3); y.esitle()
	match a[0]:
		"mantik": await mantik()
		"gez": await gez()
		"kare": await kareler(a[1], int(a[2]), a[3].split(","))
	print("HATA SAYISI ", hata); get_tree().quit()
func kontrol(b: bool, s: String) -> void:
	if not b: hata += 1
	print(("tamam  " if b else "HATA   ") + s)
func bul(s: String) -> Button:
	for b in y.A.find_children("*", "Button", true, false): if b.is_visible_in_tree() and s in b.text and not b.is_queued_for_deletion(): return b
	return null
func bas(s: String) -> bool:
	var b := bul(s); if not b or b.disabled: print("   dugme yok/kapali: ", s); return false
	b.pressed.emit(); await kare(3); return true
func kare(n := 1) -> void: for i in n: await get_tree().process_frame
func tus(k: Key, sn: float) -> void:
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = true; Input.parse_input_event(e); await get_tree().create_timer(sn).timeout; e = e.duplicate(); e.pressed = false; Input.parse_input_event(e); await kare(2)
func mantik() -> void:
	var o := y.oyn; await bas("Yeni oyun"); if y.hal != "oyun": await bas("Evet")
	kontrol(y.hal == "oyun", "oyun basladi"); await get_tree().create_timer(1.2).timeout; kontrol(y.ekran == "telefon", "ilk telefon acildi")
	for s in ["Bilgisayarlarım", "Taksi", "Nasıl oynanır", "İlanlar"]: kontrol(await bas(s), "sekme " + s)
	kontrol(await bas("Satıcıya git"), "ilan secildi"); kontrol(y.ekran == "" and y.sec_ilan > 0 and y.A.hedef != null, "hedef isaretli"); var il = null
	for i in o.ilan: if i.id == y.sec_ilan: il = i
	var s: Dictionary = y.saticilar[il.id]; y.O.isinla(s.g.position + Vector3(sin(s.a), 0, cos(s.a)) * 1.8, s.a); await get_tree().create_timer(.4).timeout
	kontrol(y.yakin_i != null and "konuş" in y.yakin_i[2], "satici etkilesimi"); await tus(KEY_E, .05); kontrol(y.ekran == "satici", "satici paneli"); var h := o.bak_hak(il); await bas("Ekran kartı"); await bas("İşlemci"); await bas("RAM"); kontrol(o.bak_hak(il) < h, "parcaya bakildi %d %d %s" % [h, o.bak_hak(il), il.pc.p])
	await bas("+100"); await bas("Teklif ver"); if y.ekran == "satici": await bas("ver, al")
	kontrol(o.tasinan.size() == 1 and y.ekran == "" and y.O.elde.get_child_count() > 0, "bilgisayar alindi, elde"); y.O.isinla(Vector3(-54.5, .3, 20.5), 0.); await get_tree().create_timer(.3).timeout; await tus(KEY_W, 1.9)
	kontrol(o.stok.size() == 1 and o.tasinan.is_empty(), "dukkana yuruyup birakti  " + str(y.O.position)); await tus(KEY_W, .9); y.O.isinla(Vector3(-56.4, .2, 7.4), 0.); await get_tree().create_timer(.3).timeout; await tus(KEY_E, .05); kontrol(y.ekran == "atolye", "atolye")
	await bas("Hepsini test et"); await bas("Tozunu al"); var pc: Dictionary = o.stok[0]; o.para = 60000; y.kapat(); y.O.isinla(Oyun.v3(y.N.usta_on), -PI / 2); await get_tree().create_timer(.3).timeout; await tus(KEY_E, .05); kontrol(y.ekran == "parcaci", "parcaci")
	for t in Mantik.SIRA: var n := o.envanter.size(); await bas(Mantik.TUR[t].ad); for b in y.A.p_govde.find_children("*", "Button", true, false): if "TL" in b.text and not b.disabled: b.pressed.emit(); await kare(2); break
	kontrol(o.envanter.size() == 5, "bes parca alindi"); await bas("Dükkân için"); await bas("8.000"); kontrol(o.gel.has("tabela"), "gelistirme"); await bas("Parça sat"); await bas(" al"); kontrol(o.envanter.size() == 4, "parca satildi"); await bas("Kapat")
	y.atolye(true); await kare(3); await bas("Değiştir"); await bas("Sök"); if not pc.p.gpu or pc.p.gpu.s == 0: await bas("Değiştir")
	for t in Mantik.SIRA: if not pc.p[t] or pc.p[t].b: for q in o.envanter.size(): if o.envanter[q].t == t and not o.envanter[q].b: o.tak(pc, q); break
	y.atolye(); await kare(3); kontrol(Mantik.tam(pc), "kasa tam"); await bas("Vitrine koy"); kontrol(o.vitrin.size() == 1 and y.ekran == "", "vitrinde"); o.musteri_t = .1; y.O.isinla(Vector3(-55.5, .2, 10.5), PI); var bk := 0
	while not (y.mus and y.mus.geldi) and bk < 100: await get_tree().create_timer(.1).timeout; bk += 1
	kontrol(y.mus and y.mus.geldi, "musteri geldi"); y.O.isinla(y.mus.m.position + Vector3(0, .1, -1.8), PI); await get_tree().create_timer(.3).timeout; await tus(KEY_E, .05); kontrol(y.ekran == "musteri", "musteri paneli " + str(o.musteri.get("hal")))
	var p0 := o.para; if o.musteri.hal == "pazar": await bas("kabul et"); kontrol(o.para > p0, "satildi")
	else: await bas("Uğurla")
	await tus(KEY_T, .05); kontrol(y.ekran == "telefon", "T ile telefon"); await bas("Taksi"); await bas("Git"); await get_tree().create_timer(1.8).timeout; kontrol(y.ekran == "", "taksi"); await tus(KEY_M, .05); kontrol(y.ekran == "harita", "harita"); await tus(KEY_M, .05); await tus(KEY_ESCAPE, .05); kontrol(y.ekran == "dur", "duraklat"); await bas("Ayarlar"); await bas("Tamam"); await bas("Devam et"); o.saat = 21.1; y.telefon(); await kare(2); await bas("Günü bitir"); kontrol(y.ekran == "gunsonu" and o.gun == 2, "gun bitti"); await bas("güne başla"); kontrol(y.ekran == "telefon", "2. gun"); y.kapat()
	kontrol(FileAccess.file_exists(Oyun.KAYIT_YOL) and Mantik.new().yukle(FileAccess.get_file_as_string(Oyun.KAYIT_YOL)), "kayit"); o.para = 100500; o.hedef_tuttu(); o.kazandi = false; y.kazandi_mi(); await kare(2); kontrol(y.ekran == "kazandi", "kazanma ekrani")
func gez() -> void:
	y.basla(); y.T.process_mode = Node.PROCESS_MODE_DISABLED; await get_tree().create_timer(.3).timeout; var sp := y.get_world_3d().direct_space_state; var A := .6; var k := CapsuleShape3D.new(); k.radius = .25; k.height = 1.25; var q := PhysicsShapeQueryParameters3D.new(); q.shape = k; q.exclude = [y.O.get_rid()]; var g := {}; var b := Vector3(-54.6, .13, 19.2); var kuy := [b]; g[Vector3i(roundi(b.x / A), 0, roundi(b.z / A))] = true; var i := 0; var son := Time.get_ticks_msec(); var dis := 0; var nokta := [b]
	while i < kuy.size() and Time.get_ticks_msec() - son < 50000:
		var p: Vector3 = kuy[i]; i += 1
		for d in [Vector3(A, 0, 0), Vector3(-A, 0, 0), Vector3(0, 0, A), Vector3(0, 0, -A)]:
			var u: Vector3 = p + d; var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(u + Vector3(0, .85, 0), u - Vector3(0, .95, 0), 4294967295, [y.O.get_rid()])); if not r or r.normal.y < .55: continue
			var key := Vector3i(roundi(u.x / A), roundi(r.position.y / 1.2), roundi(u.z / A)); if g.has(key): continue
			q.transform = Transform3D(Basis(), r.position + Vector3(0, 1.08, 0)); if sp.intersect_shape(q, 1): continue
			g[key] = true; kuy.append(r.position); if absf(u.x) > 149.5 or u.z > 139 or u.z < -104.5: dis += 1; if dis < 6: print("  sinir disi ", r.position)
	print("gezilen ", kuy.size(), " ms ", Time.get_ticks_msec() - son); var ul := func(h: Vector3, m := 1.3) -> bool: return kuy.any(func(p): return p.distance_to(h) < m)
	kontrol(i == kuy.size(), "tarama bitti"); kontrol(dis == 0, "sehrin disina cikilmiyor %d" % dis)
	for s in y.N.satici: var e := y.yere(s[1], s[3]) + Vector3(sin(s[4]), 0, cos(s[4])) * 1.6; e = y.yere(e.x, e.z); kontrol(ul.call(e), "%s %s" % [s[0], e])
	for s in [["atolye", Vector3(-56.4, .13, 7.4)], ["musteri", Oyun.v3(y.N.musteri)], ["usta", Oyun.v3(y.N.usta_on)], ["ust gecit", Vector3(70, 6.9, 28)], ["merdivenli sokak ustu", Vector3(-70, 8.7, -89)], ["iskele ucu", Vector3(0, .15, 136)], ["cami avlu", Vector3(-15, 5.45, -56)], ["meydan", Vector3(5, .13, -5)], ["park", Vector3(60, .15, 61)]]: kontrol(ul.call(s[1]), s[0])
	var im := Image.create(340 * 2, 340 * 2, false, Image.FORMAT_RGB8); for p in kuy: im.set_pixel(clampi(int((p.x + 170) * 2), 0, 679), clampi(int((p.z + 150) * 2), 0, 679), Color(.2 + p.y * .08, 1, .4)); im.set_pixel(clampi(int((p.x + 170) * 2) + 1, 0, 679), clampi(int((p.z + 150) * 2), 0, 679), Color(.2 + p.y * .08, 1, .4))
	im.save_png("user://gez.png")
func kareler(onek: String, kal: int, l: PackedStringArray) -> void:   # her durumda: once cizim kapali hazirlik, sonra birkac kare
	y.G.kalite_ayarla(kal); var vp := get_viewport(); vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = 1.; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA; y.A.perde.visible = false; y.oyn.gun = 2; var n := 0
	for d in l:
		var o := y.oyn; if not d.begins_with("menu") and y.hal != "oyun": y.basla()
		if not d.begins_with("menu") and y.ekran != "": y.kapat()
		if ":" in d: var v := d.split(":"); o.saat = float(v[1]); d = v[0]
		match d:
			"telefon": y.telefon()
			"satici": var s: Dictionary = y.saticilar[o.ilan[0].id]; y.O.isinla(s.g.position + Vector3(sin(s.a), 0, cos(s.a)) * 2.2, s.a); y.satici(s.i, true); y.O.od_t = 1.
			"atolye":
				if not o.stok: o.stok.append(o.pc_yap(4.)); o.stok.append(o.pc_yap(1.)); o.stok.append(o.pc_yap(3.)); y.esitle()
				y.O.isinla(Vector3(-56.3, .2, 8.4), 0); y.atolye(true); y.O.od_t = 1.
			"usta": y.O.isinla(Oyun.v3(y.N.usta_on), -PI / 2); y.parcaci(true); y.O.od_t = 1.
			"dukkan": y.O.isinla(Vector3(-53.4, .2, 15.2), .35)
			"cadde": y.O.isinla(Vector3(-47, .2, 20.5), 1.9)
			"meydan": y.O.isinla(Vector3(-24, .2, 14), -.95)
			"tasi": o.tasinan = [o.pc_yap(4.)]; y.esitle(); y.O.isinla(Vector3(-70, .2, 78), 0)
			"sahil": y.O.isinla(Vector3(-20, .2, 105), -2.2)
			"harita": y.ekran = "harita"; y.A.buyuk.visible = true
			"musteri": o.vitrin.append(o.pc_yap(3.)); o.vitrin[0].fiyat = 21000; y.esitle(); o.musteri_getir(); y.musteri_gel(); y.mus.yol = []; y.mus.m.position = Oyun.v3(y.N.musteri); await kare(2); y.O.isinla(Vector3(-54.6, .2, 11), PI); y.musteri_e(true); y.O.od_t = 1.
			"ucuncu": y.O.ucuncu = true; y.O.isinla(Vector3(-8, .2, 20), -.5)
			"menu2": y.menu_t = 6.
			"menu3": y.menu_t = 11.
			"menu4": y.menu_t = 18.
			"menu5": y.menu_t = 30.
			"menu6": y.menu_t = 42.
			"cami": y.O.isinla(Vector3(-10, 5.2, -53), .35)
			"merdiven": y.O.isinla(Vector3(-70.8, 3.1, -46), -.05)
			"gecit": y.O.isinla(Vector3(70, 7.1, 34), .75)
			"iskele": y.O.isinla(Vector3(-2, .3, 131), .35)
			"park": y.O.isinla(Vector3(56, .3, 60), -1.5)
			"carsi": y.O.isinla(Vector3(-70, .2, 78), 0)
			"dur": y.duraklat()
			"ustadis": y.O.isinla(Vector3(.6, .2, 64.6), -PI / 2 + .45)
			"usta2": y.O.isinla(Vector3(2.6, .2, 60.6), -PI / 2 - .5)
		RenderingServer.render_loop_enabled = false; await get_tree().create_timer(.7).timeout; RenderingServer.render_loop_enabled = true; await kare(int(OS.get_environment("KARE")) if OS.has_environment("KARE") else 3); await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; vp.get_texture().get_image().save_png("%s%d.png" % [onek, n]); n += 1; print("kare ", d, " cizim ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
