class_name Oyun extends Node3D
# Oyunun baglayicisi: sahneyi kurar, mantik ile ekrani konusturur
const KISI := ["adam", "dede", "usta", "bey", "kiz", "hanim", "genc", "esnaf", "ogrenci", "teyze", "sporcu"]
const IYI := {"gpu": "Ekran kartı sağlam.", "cpu": "İşlemci sağlam.", "ram": "RAM sağlam.", "disk": "Disk sağlam.", "psu": "Güç kaynağı sağlam."}
const KAYIT_YOL := "user://kayit.txt"; const AYAR_YOL := "user://ayar.cfg"; const TAKSI := 60
var A := Arayuz.new(); var S := Ses.new(); var G := Gokyuzu.new(); var C := Sehir.new(); var O := Oyuncu.new(); var T := Trafik.new(); var oyn := Mantik.new()
var hal := "yukle"; var ekran := ""; var saticilar := {}; var pcG := Node3D.new(); var usta: Insan; var mus = null; var sec_ilan := 0; var masa := Vector3.ZERO; var odak_pc = null
var soz_y := ""; var teklif_x := 0; var at_pc = null; var at_sec := ""; var at_fiyat := 0; var m_x := 0; var d_sek := "gpu"; var t_sek := "ilan"; var yakin_i = null
var ayar := {kalite = -1, ses = .8, fare = 1., tam = true}; var olcum_t := -4.; var olcum_n := 0; var hazir := false; var ayar_oto := true; var marti_t := 5.; var kir := 0.; var toz_p: CPUParticles3D; var igne := MeshInstance3D.new(); var isik_t := 0.; var menu_t := 0.; var gorev_t := 0.; var N: Dictionary
signal kuruldu

func _ready() -> void:
	get_viewport().disable_3d = true; add_child(A); add_child(S); ayar_oku(); await kare(3); G.kalite = ayar.kalite; add_child(G); add_child(C); await C.kur(); N = C.veri.nokta; await kare()
	add_child(O); O.isinla(v3(N.dogus), 0.); O.adim_atti.connect(func(ic): S.cal(("adimic%d" % (randi() % 2)) if ic else "adim%d" % (randi() % 4), -17., randf_range(.92, 1.1))); O.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(T); T.ses = S; T.kur(C, O); await kare(); add_child(pcG); usta = Insan.yap("usta", 0); add_child(usta); usta.position = v3(N.usta); usta.rotation.y = -PI / 2
	var mb := M.model("masa").get_aabb(); masa = Vector3(-56.4, .13 + mb.end.y * 1.15, 5.95); toz_kur(); igne_kur(); A.tik.connect(func(): S.cal("tik", -14.)); A.kapatildi.connect(kapat_dugme); get_tree().auto_accept_quit = true
	if FileAccess.file_exists(KAYIT_YOL): if not oyn.yukle(FileAccess.get_file_as_string(KAYIT_YOL)): oyn.sifirla()
	await get_tree().physics_frame; await get_tree().physics_frame; esitle(); ana_menu(); hazir = true; get_viewport().disable_3d = false; await kare(2); kuruldu.emit(); var t := create_tween(); A.yukle_y.visible = false; t.tween_property(A.perde, "color:a", 0., .9)
func kare(n := 1) -> void: for i in n: await get_tree().process_frame
static func v3(l: Array) -> Vector3: return Vector3(l[0], l[1], l[2])
func yere(x: float, z: float) -> Vector3:
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 30, z), Vector3(x, -3, z))); return h.position if h else Vector3(x, C.h(z) + .13, z)

# --- ayarlar
func ayar_oku() -> void:
	var c := ConfigFile.new(); if c.load(AYAR_YOL) == OK: for k in ayar: ayar[k] = c.get_value("a", k, ayar[k])
	ayar_oto = ayar.kalite < 0 or not c.get_value("a", "elle", false)
	if ayar.kalite < 0: ayar.kalite = 2 if RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_DISCRETE_GPU else 1
	S.seviye(ayar.ses); O.hassas = ayar.fare; tam_ekran(ayar.tam)
func ayar_yaz() -> void:
	var c := ConfigFile.new(); for k in ayar: c.set_value("a", k, ayar[k])
	c.set_value("a", "elle", not ayar_oto); c.save(AYAR_YOL)
func tam_ekran(b: bool) -> void:
	if DisplayServer.get_name() != "headless" and not OS.has_environment("PENCERE"): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if b else DisplayServer.WINDOW_MODE_WINDOWED)
func kaydet() -> void: var f := FileAccess.open(KAYIT_YOL, FileAccess.WRITE); if f: f.store_string(oyn.kaydet())

# --- menuler
func ana_menu() -> void:
	hal = "menu"; ekran = "menu"; A.panel_kapat(); A.hud.visible = false; O.process_mode = Node.PROCESS_MODE_DISABLED; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; var l := []
	var var_mi := oyn.gun > 1 or oyn.stok.size() + oyn.vitrin.size() + oyn.tasinan.size() > 0
	if var_mi: l.append(A.dgm("Devam et  (%d. gün, %s)" % [oyn.gun, Mantik.tl(oyn.para)], basla))
	l.append(A.dgm("Yeni oyun", (func(): emin("Yeni oyun", "Eski kaydın silinir. Baştan başlamak istiyor musun?", yeni_oyun)) if var_mi else yeni_oyun, var_mi)); l.append(A.dgm("Ayarlar", ayarlar, true)); l.append(A.dgm("Çıkış", cik, true)); A.menu_ac(l)
func cik() -> void:
	if hal == "oyun": kaydet()
	get_tree().quit()
func emin(bas: String, s: String, f: Callable) -> void: A.panel_ac("emin", bas, [A.par(s, A.KREM, 18)], [A.dgm("Evet", f), A.dgm("Vazgeç", geri, true)], 2, false)
func geri() -> void:
	if hal == "menu": A.panel_kapat()
	else: duraklat()
func ayarlar() -> void:
	var kal := A.sekme([[0, "Düşük"], [1, "Orta"], [2, "Yüksek"], [3, "Çok yüksek"]], ayar.kalite, func(k): ayar_oto = false; ayar.kalite = k; G.kalite_ayarla(k); ayar_yaz(); ayarlar())
	var sg := func(v: float, a: float, b: float, f: Callable) -> HSlider: var h := HSlider.new(); h.min_value = a; h.max_value = b; h.step = .05; h.value = v; h.custom_minimum_size = Vector2(210, 26); h.focus_mode = Control.FOCUS_NONE; h.value_changed.connect(f); return h
	var l := [A.bas2("Grafik"), kal, A.par("Oyun kasıyorsa düşür. Çok yüksek, güçlü ekran kartı ister.", A.SOLUK, 14), A.satir_d("Ses", sg.call(ayar.ses, 0., 1., func(v): ayar.ses = v; S.seviye(v); ayar_yaz())), A.satir_d("Fare hızı", sg.call(ayar.fare, .3, 2.5, func(v): ayar.fare = v; O.hassas = v; ayar_yaz()))]
	l.append(A.satir_d("Tam ekran", A.dgm("Açık" if ayar.tam else "Kapalı", func(): ayar.tam = not ayar.tam; tam_ekran(ayar.tam); ayar_yaz(); ayarlar(), not ayar.tam))); A.panel_ac("ayar", "Ayarlar", l, [A.dgm("Tamam", geri)], 2, false)
func duraklat() -> void:
	ekran = "dur"; fare_ver(); A.panel_ac("dur", "Duraklatıldı", [A.par("%d. gün, kasada %s." % [oyn.gun, Mantik.tl(oyn.para)], A.KREM, 18), A.par("Yürü: WASD. Bak: fare. Kullan: E ya da sol tık. Koş: Shift. Zıpla: Boşluk. Telefon: T. Harita: M. Kamera: V.", A.SOLUK)], [A.dgm("Devam et", kapat), A.dgm("Ayarlar", ayarlar, true), A.dgm("Takıldım, dükkâna dön", func(): O.isinla(v3(N.dogus), 0.); kapat(), true), A.dgm("Kaydet, ana menüye dön", func(): kaydet(); ana_menu(), true), A.dgm("Kaydet ve çık", cik, true)], 2, false)
func basla() -> void:
	A.menu_kapat(); A.panel_kapat(); hal = "oyun"; ekran = ""; A.hud.visible = true; O.process_mode = Node.PROCESS_MODE_INHERIT; O.kam.make_current(); O.odak = null; fare_al(); esitle(); hud()
	if oyn.musteri and not mus: musteri_gel()
	if oyn.gun == 1 and not oyn.stok and not oyn.vitrin and not oyn.tasinan and not sec_ilan: await get_tree().create_timer(.9).timeout; if hal == "oyun" and ekran == "": telefon()
func yeni_oyun() -> void: oyn.sifirla(); sec_ilan = 0; mus_sil(); O.isinla(v3(N.dogus), 0.); kaydet(); basla()
func fare_al() -> void: O.serbest = true; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func fare_ver() -> void: O.serbest = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; A.ipucu_goster("")
func kapat() -> void:
	A.panel_kapat(); O.odak = null; ekran = ""; A.buyuk.visible = false; if odak_pc != null: odak_pc = null; esitle()
	fare_al(); hud()
func kapat_dugme() -> void:
	if ekran == "gunsonu": return
	if ekran == "musteri": oyn.musteri_gonder(); musteri_git()
	kapat()

# --- sahneyi mantikla esitle
func esitle() -> void:
	for c in pcG.get_children(): pcG.remove_child(c); c.queue_free()
	for i in oyn.stok.size():
		var pc: Dictionary = oyn.stok[i]; var o := Bilgisayar.dugum(pc, pc == odak_pc); pcG.add_child(o)
		if pc == odak_pc: o.position = masa; o.rotation.y = -PI / 2
		else: var q: Array = N.stok[i % N.stok.size()]; o.position = Vector3(q[0], q[1], q[2] + .32 * (i / N.stok.size())); o.rotation.y = q[3]
	var vt := oyn.vitrin
	if hal != "oyun" and not vt: vt = oyn.ilan.slice(-3).map(func(i): var p: Dictionary = i.pc.duplicate(); p.fiyat = i.istenen; return p)
	for i in vt.size():
		var q: Array = N.vitrin[i]; var o := Bilgisayar.dugum(vt[i]); pcG.add_child(o); o.position = v3(q); o.rotation.y = -.45 if i < 3 else -.75
		var l := Label3D.new(); l.text = Mantik.tl(vt[i].fiyat); l.font = A.dar_k; l.font_size = 60; l.pixel_size = .0011; l.modulate = Color(.06, .08, .09); l.outline_size = 0; l.position = v3(q) + Vector3(.02, .06, .37); l.rotation.x = -.35; var ar := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(.27, .085); var am := StandardMaterial3D.new(); am.albedo_color = A.SARI; am.roughness = .6; qm.material = am; ar.mesh = qm; ar.position.z = -.002; l.add_child(ar); pcG.add_child(l); l.visibility_range_end = 40.
	for c in O.elde.get_children(): O.elde.remove_child(c); c.queue_free()
	var n := oyn.tasinan.size()
	if n and oyn.gel.has("araba"):
		var ab := MeshInstance3D.new(); ab.mesh = M.model("elarabasi"); ab.position = Vector3(0, -1.14, -.75); O.elde.add_child(ab)
		for i in n: var o := Bilgisayar.dugum(oyn.tasinan[i]); o.rotation = Vector3(0, 0, PI / 2); o.position = Vector3(.235, -.86 + i * .235, -.85); O.elde.add_child(o)
	elif n: var o := Bilgisayar.dugum(oyn.tasinan[0]); o.rotation = Vector3(.12, PI - .35, 0); o.position = Vector3(.08, .0, -.02); O.elde.add_child(o)
	O.beden.tut = 1. if n else 0.
	for k in saticilar.keys(): if not oyn.ilan.any(func(i): return is_same(i, saticilar[k].i) and i.alindi != 2): saticilar[k].g.queue_free(); saticilar.erase(k)
	var kh := M.model("koli").get_aabb().end.y
	for i in oyn.ilan:
		if i.alindi == 2: continue
		if not saticilar.has(i.id):
			if i.alindi: continue
			var y: Array = N.satici[i.yer]; var a: float = y[4]; var u := {g = Node3D.new(), i = i, ad = y[0], a = a, m = Insan.yap(i.govde, 100 + i.id * 7)}; add_child(u.g); u.g.position = yere(y[1], y[3]); u.g.add_child(u.m); u.m.rotation.y = a
			u.y = Vector3(cos(a) * .85 + sin(a) * .25, kh, -sin(a) * .85 + cos(a) * .25); var k := MeshInstance3D.new(); k.mesh = M.model("koli"); k.position = Vector3(u.y.x, 0, u.y.z); k.rotation.y = a; u.g.add_child(k); u.o = null; saticilar[i.id] = u
		var s: Dictionary = saticilar[i.id]
		if s.o: s.o.queue_free(); s.o = null
		if not i.alindi: s.o = Bilgisayar.dugum(i.pc, i.pc == odak_pc); s.g.add_child(s.o); s.o.position = s.y; s.o.rotation.y = s.a - PI / 2
	A.noktalar = []; for k in saticilar: if not saticilar[k].i.alindi: A.noktalar.append([saticilar[k].g.position, Color("ff9d5c")])
	A.noktalar.append([v3(N.dukkan), A.SARI]); A.noktalar.append([v3(N.usta_on), Color("7fd6ff")])

# --- musteri
func mus_sil() -> void: if mus: mus.m.queue_free(); mus = null
func musteri_gel() -> void:
	mus_sil(); var i := Insan.yap(oyn.musteri.govde, randi() % 900 + 1); add_child(i); i.position = Vector3(-46.5, .13, 19.2); mus = {m = i, yol = [Vector3(-53.2, .13, 18.6), Vector3(-54.5, .13, 15.2), v3(N.musteri)], git = false, geldi = false}
func musteri_git() -> void: if mus: mus.git = true; mus.geldi = false; mus.yol = [Vector3(-54.5, .13, 15.2), Vector3(-54.5, .13, 18.6), Vector3(-64, .13, 19.2)]
func musteri_yuru(dt: float) -> void:
	if not mus: return
	var i: Insan = mus.m
	if mus.yol:
		var d: Vector3 = mus.yol[0] - i.position; if d.length() < .25: mus.yol.pop_front()
		else: i.position += d.normalized() * minf(1.7 * dt, d.length()); i.rotation.y = lerp_angle(i.rotation.y, atan2(d.x, d.z), 1. - exp(-dt * 7))
		i.guncelle(dt, 1.7)
	else:
		if mus.git: mus_sil(); return
		mus.geldi = true; var y := O.position - i.position; i.rotation.y = lerp_angle(i.rotation.y, atan2(y.x, y.z) if y.length() < 6 else .4, 1. - exp(-dt * 4)); i.guncelle(dt, 0.)

# --- ekranlar
func etiketle(pc: Dictionary, d: Node3D, f: Callable) -> void:
	A.etiket_sil()
	for t in Mantik.SIRA:
		var p = pc.p[t]; var ad: String = Mantik.TUR[t].ad; var y: Vector3 = Bilgisayar.NOKTA[t]; A.etiket(func(): return d.global_transform * y if is_instance_valid(d) else Vector3.ZERO, ad + ": yok" if not p else ad if not p.g else ad + (": bozuk" if p.b else ": sağlam"), f.bind(t), A.KIRMIZI if not p or (p.g and p.b) else A.YESIL if p.g else A.KREM)
func telefon() -> void:
	ekran = "telefon"; fare_ver(); var l := [A.sekme([["ilan", "İlanlar"], ["stok", "Bilgisayarlarım"], ["taksi", "Taksi"], ["nasil", "Nasıl oynanır"]], t_sek, func(k): t_sek = k; telefon())]
	match t_sek:
		"ilan":
			var L := oyn.ilan.filter(func(i): return i.alindi == 0); if not L: l.append(A.par("Bugünkü ilanlar bitti. Yarın yenileri gelir."))
			var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); l.append(A.esnek(g))
			for i in L:
				var s: Dictionary = saticilar[i.id]; var b: bool = i.id == sec_ilan
				g.add_child(A.kart([A.bas2(Mantik.sinif(i.pc)), A.par("%s, %s" % [Mantik.parca_ad(i.pc.p.gpu), Mantik.parca_ad(i.pc.p.cpu)], A.KREM, 15), A.par("%s RAM, %s" % [Mantik.parca_ad(i.pc.p.ram), Mantik.parca_ad(i.pc.p.disk)], A.KREM, 15), A.par("%s, %s, %d m" % [i.kim, s.ad, O.position.distance_to(s.g.position)], A.SOLUK, 14), A.yatay([A.esnek(A.yz(Mantik.tl(i.istenen), 25, A.SARI, A.dar_k)), A.dgm("Yoldasın" if b else "Satıcıya git", func(): sec_ilan = i.id; S.cal("iyi"); kapat(); A.haber("%s haritada işaretlendi: %s." % [i.kim, s.ad]), b)])], b))
		"stok":
			var n := 0
			for q in [[oyn.tasinan, "Elinde"], [oyn.stok, "Atölyede"], [oyn.vitrin, "Vitrinde"]]: for p in q[0]: n += 1; l.append(A.satir(Mantik.sinif(p), Mantik.tl(Mantik.deger(p, false, true)), A.KREM, "%s, %s RAM. %s%s" % [Mantik.parca_ad(p.p.gpu), Mantik.parca_ad(p.p.ram), q[1], ", etiketi " + Mantik.tl(p.fiyat) if q[1] == "Vitrinde" else ""]))
			if not n: l.append(A.par("Henüz bilgisayarın yok. İlanlardan birini seçip satıcıya git."))
		"taksi":
			l.append(A.par("Taksi seni hemen götürür. Her yolculuk %s." % Mantik.tl(TAKSI))); var y := [["Dükkânın", v3(N.dogus), 0.], ["Nuri Usta, pasajın içinde", v3(N.usta_on), -PI / 2]]
			for i in oyn.ilan: if i.alindi == 0: var s: Dictionary = saticilar[i.id]; y.append(["%s, %s" % [i.kim, s.ad], s.g.position + Vector3(sin(s.a), 0, cos(s.a)) * 2., s.a])
			for q in y: l.append(A.satir_d(q[0], A.dgm("Git", taksi.bind(q[1], q[2]), false, oyn.para < TAKSI), "%d m" % O.position.distance_to(q[1])))
		"nasil": for s in ["1. İlan seç, sarı işareti takip edip satıcıya git. Uzaksa taksi çağır.", "2. Kasanın içindeki parçalara tıkla, bozuk olanı bul. Bozuk parça fiyatı düşürür. Sonra pazarlık yap.", "3. Bilgisayarı dükkânına taşı. Atölye masasında test et, tozunu al, bozuk parçayı değiştir.", "4. Fiyatını yazıp vitrine koy. Müşteri gelince zil çalar.", "5. Yeni parçayı Bilgisayarcılar Pasajı'ndaki Nuri Usta'dan al. En çok oyun PC'si kazandırır.", "Her akşam %s kira ödenir. %s biriktirince dükkân senin olur." % [Mantik.tl(Mantik.KIRA), Mantik.tl(Mantik.HEDEF)], "Yürü: WASD. Koş: Shift. Kullan: E ya da sol tık. Telefon: T. Harita: M. Kamera: V."]: l.append(A.par(s, A.KREM, 17))
	A.panel_ac("telefon" + t_sek, "Telefon", l, [A.dgm("Günü bitir", func(): emin2("Günü bitir", "Saat daha %02d:00. Günü bitirip kirayı ödeyeyim mi?" % int(oyn.saat), gun_sonu) if oyn.saat < 20 else gun_sonu(), true)], 1)
func emin2(b: String, s: String, f: Callable) -> void: A.panel_ac("emin", b, [A.par(s, A.KREM, 18)], [A.dgm("Evet, bitir", f), A.dgm("Vazgeç", telefon, true)], 2, false)
func taksi(p: Vector3, a: float) -> void:
	oyn.para -= TAKSI; S.cal("korna", -14.); A.panel_kapat(); ekran = "yol"; var t := create_tween(); t.tween_property(A.perde, "color:a", 1., .45); t.tween_callback(func(): O.isinla(p + Vector3(0, .15, 0), a); O.kam.reset_physics_interpolation()); t.tween_interval(.5); t.tween_callback(kapat); t.tween_property(A.perde, "color:a", 0., .5)

func satici(i: Dictionary, ilk := false) -> void:
	var s: Dictionary = saticilar[i.id]
	if ilk:
		ekran = "satici"; fare_ver(); soz_y = Mantik.TIP[i.tip].soz; teklif_x = Mantik.yuvar(i.istenen * .85, 100); odak_pc = i.pc; esitle(); var n := Vector3(sin(s.a), 0, cos(s.a)); var m: Vector3 = s.g.position + s.y; O.odak = [m + Vector3(0, .27, 0), m + n * 1.02 + Vector3(0, .5, 0) + Vector3(n.z, 0, -n.x) * .06, .31]; s.m.soyle(2.8); S.cal("tik")
	var v := Mantik.deger(i.pc, false, true); var h := oyn.bak_hak(i); var arz := Mantik.SIRA.any(func(t): return i.pc.p[t].g and i.pc.p[t].b)
	etiketle(i.pc, s.o, func(t):
		if i.pc.p[t].g: return
		if h <= 0: S.cal("kotu"); A.haber("Bakma hakkın bitti. Artık karar ver."); return
		if oyn.bak(i, t) == "bozuk": S.cal("ariza"); soz_y = "Aaa, hiç haberim yoktu. Peki, biraz ineyim." if i.tip == "uyanik" else "Haklısın, onu düşeyim fiyattan."; teklif_x = mini(teklif_x, Mantik.yuvar(i.istenen * .85, 100)); A.haber(Mantik.ARIZA[t] + "."); s.m.soyle(1.5)
		else: S.cal("iyi"); A.haber(IYI[t])
		satici(i))
	var ozet := "%s: %s, %s, %s RAM, %s, %s.%s" % [Mantik.sinif(i.pc), Mantik.parca_ad(i.pc.p.gpu), Mantik.parca_ad(i.pc.p.cpu), Mantik.parca_ad(i.pc.p.ram), Mantik.parca_ad(i.pc.p.disk), Mantik.parca_ad(i.pc.p.psu), " Tozlu." if i.pc.toz else ""]
	A.panel_ac("satici", i.kim, [A.soz(soz_y), A.satir("İstediği fiyat", Mantik.tl(i.istenen), A.SARI), A.satir("Bu arızayla satış değeri" if arz else "Sağlamsa satış değeri", Mantik.tl(v)), A.satir("Parçaya bakma hakkın", str(h), A.KREM, "Soldaki etiketlere tıkla"), A.par(ozet, A.SOLUK, 15), A.bas2("Teklifin"), A.fiyat(teklif_x, func(x): teklif_x = x; satici(i))], [A.dgm("Teklif ver", func(): satici_son(i, oyn.teklif(i, teklif_x))), A.dgm("%s ver, al" % Mantik.tl(i.istenen), func(): satici_son(i, oyn.teklif(i, i.istenen)), true, i.istenen > oyn.para)])
func satici_son(i: Dictionary, r: Dictionary) -> void:
	soz_y = r.soz; var s: Dictionary = saticilar[i.id]; s.m.soyle(1.7)
	if r.s == "aldi": S.cal("para"); sec_ilan = 0; kapat(); esitle(); kaydet(); A.haber("%s Şimdi dükkânına taşı." % r.soz, 5.)
	elif r.s == "kustu": S.cal("kotu"); if sec_ilan == i.id: sec_ilan = 0
	else: S.cal("kotu"); satici(i)
	if r.s == "kustu": kapat(); esitle(); A.haber("%s: %s" % [i.kim, r.soz], 4.)

func at_deg() -> void: at_fiyat = Mantik.yuvar(Mantik.deger(at_pc, false, true) * 1.08, 100)
func atolye(ilk := false) -> void:
	if ilk: ekran = "atolye"; fare_ver(); at_pc = null
	if not at_pc in oyn.stok: at_pc = oyn.stok[0] if oyn.stok else null; at_sec = ""; if at_pc: at_deg()
	odak_pc = at_pc; esitle(); O.odak = [masa + Vector3(0, .25, 0), masa + Vector3(.05, .47, 1.02), .31]; var vt := []
	for p in oyn.vitrin: vt.append(A.satir_d(Mantik.sinif(p), A.dgm("Geri al", func(): oyn.vitrinden_al(p); S.cal("tak"); at_pc = p; at_sec = ""; at_fiyat = p.fiyat; atolye(), true), "%s, %s" % [Mantik.parca_ad(p.p.gpu), Mantik.tl(p.fiyat)]))
	if vt: vt.push_front(A.bas2("Vitrindekiler"))
	if not at_pc: A.etiket_sil(); A.panel_ac("atolye", "Atölye", [A.par("Masada bilgisayar yok. Telefondan ilan seçip bir bilgisayar al.")] + vt); return
	var pc: Dictionary = at_pc; var d: Node3D = pcG.get_child(oyn.stok.find(pc)); etiketle(pc, d, func(t): at_sec = "" if at_sec == t else t; atolye())
	var bilinmez := Mantik.SIRA.any(func(t): return pc.p[t] and not pc.p[t].g); var eksik := Mantik.SIRA.filter(func(t): return not pc.p[t]); var bozuk := Mantik.SIRA.any(func(t): return pc.p[t] and pc.p[t].g and pc.p[t].b); var v := Mantik.deger(pc, false, true); var l := []
	if oyn.stok.size() > 1: l.append(A.sekme(range(oyn.stok.size()).map(func(i): return [i, "%d. %s" % [i + 1, Mantik.sinif(oyn.stok[i])]]), oyn.stok.find(pc), func(i): at_pc = oyn.stok[i]; at_sec = ""; at_deg(); atolye()))
	l.append(A.yatay([A.esnek(A.dgm("Hepsini test et", func(): var n := oyn.test_et(pc); S.cal("ariza" if n else "iyi"); A.haber("%d arıza bulundu." % n if n else "Yeni arıza yok, temiz."); at_deg(); atolye(), not bilinmez, not bilinmez)), A.esnek(A.dgm("Tozunu al", func(): pc.toz = false; S.cal("toz"); toz_puf(); at_deg(); atolye(), not pc.toz, not pc.toz))]))
	for t in Mantik.SIRA:
		var p = pc.p[t]; var sc: bool = at_sec == t; var ac = "Takılı değil" if not p else "Test edilmedi" if not p.g else Mantik.ARIZA[t] if p.b else "Sağlam"
		l.append(A.satir_d("%s: %s" % [Mantik.TUR[t].ad, Mantik.parca_ad(p)], A.dgm("Kapat" if sc else "Değiştir", func(): at_sec = "" if sc else t; atolye(), true), ac, A.KIRMIZI if not p or (p.g and p.b) else A.YESIL if p.g else A.SOLUK))
		if not sc: continue
		var k := []
		for q in oyn.envanter.size(): var e: Dictionary = oyn.envanter[q]; if e.t == t: k.append(A.satir_d(Mantik.parca_ad(e), A.dgm("Tak", func(): oyn.tak(pc, q); S.cal("tak"); S.cal("vida"); at_sec = ""; at_deg(); atolye(); kaydet()), "Bozuk" if e.b else "Çantanda", A.KIRMIZI if e.b else A.SOLUK))
		if not k: k.append(A.par("Çantanda %s yok. Nuri Usta'dan alabilirsin." % {"gpu": "ekran kartı", "cpu": "işlemci", "ram": "RAM", "disk": "disk", "psu": "güç kaynağı"}[t], A.SOLUK, 15))
		if p and not (t == "gpu" and p.s == 0): k.append(A.dgm("Sök, çantaya koy", func(): oyn.sok(pc, t); S.cal("vida"); at_sec = ""; at_deg(); atolye(); kaydet(), true))
		l.append(A.kart(k))
	l.append(A.satir("Sana maliyeti", Mantik.tl(pc.odenen))); l.append(A.satir("Tahmini satış değeri", Mantik.tl(v), A.YESIL if v > pc.odenen else A.KIRMIZI))
	var uy := "Eksik parça var: %s. Takmadan satamazsın." % ", ".join(eksik.map(func(t): return Mantik.TUR[t].ad)) if eksik else "Bozuk parçayla satarsan müşteri ertesi gün şikâyete gelir." if bozuk else "Güç kaynağı bu ekran kartına yetmiyor, daha güçlüsünü tak." if Mantik.eksik_guc(pc) else "Test etmeden satarsan gizli arıza çıkabilir." if bilinmez else ""
	if uy: l.append(A.par(uy, A.KIRMIZI if eksik or bozuk or Mantik.eksik_guc(pc) else A.SOLUK, 15))
	var dolu := oyn.vitrin.size() >= oyn.vitrin_boy()
	A.panel_ac("atolye", "Atölye", l + vt, [A.bas2("Etiket fiyatı"), A.fiyat(at_fiyat, func(x): at_fiyat = x; atolye()), A.dgm("Vitrin dolu" if dolu else "Vitrine koy", vitrine, false, eksik.size() > 0 or dolu or at_fiyat <= 0)])

func vitrine() -> void:
	if not oyn.vitrine_koy(at_pc, at_fiyat): return
	S.cal("tak"); S.cal("para"); A.haber("%s etiketiyle vitrinde." % Mantik.tl(at_fiyat)); kaydet()
	if oyn.stok: atolye()
	else: kapat(); esitle()
func gel_al(x: Dictionary) -> void:
	if oyn.gelistir(x.id): S.cal("gun"); A.haber(x.ad + " alındı."); esitle(); parcaci(); kaydet()
func parca_al(d: Dictionary) -> void:
	if oyn.parca_al(d): S.cal("para"); A.haber(Mantik.TUR[d.t].l[d.s].ad + " çantanda."); parcaci(); kaydet()
func parcaci(ilk := false) -> void:
	if ilk: ekran = "parcaci"; fare_ver(); var u := usta.position; O.odak = [u + Vector3(0, 1.38, 0), u + Vector3(-1.9, 1.6, .25), .5]; usta.soyle(2.4)
	var l := [A.soz("Hoş geldin ustam. Hepsi test edilmiş, sağlam parça."), A.sekme(Mantik.SIRA.map(func(t): return [t, Mantik.TUR[t].ad]) + [["sat", "Parça sat"], ["gel", "Dükkân için"]], d_sek, func(k): d_sek = k; parcaci())]
	if d_sek == "sat":
		for i in oyn.envanter.size(): var p: Dictionary = oyn.envanter[i]; l.append(A.satir_d(Mantik.parca_ad(p), A.dgm("%s al" % Mantik.tl(oyn.parca_fiyat(p)), func(): var f := oyn.parca_sat(i); S.cal("para"); A.haber("%s aldın." % Mantik.tl(f)); parcaci(); kaydet()), Mantik.TUR[p.t].ad + (", bozuk (hurda)" if p.b else "")))
		if not oyn.envanter: l.append(A.par("Çantanda satacak parça yok. Atölyede söktüğün parçalar buraya gelir."))
	elif d_sek == "gel":
		for x in Mantik.GELISTIRME: l.append(A.satir_d(x.ad, A.yz("Alındı", 16, A.YESIL, A.yazi_k) if oyn.gel.has(x.id) else A.dgm(Mantik.tl(x.f), gel_al.bind(x), false, x.f > oyn.para), x.ne))
	else:
		for d in oyn.dukkan: if d.t == d_sek: var y: Dictionary = Mantik.TUR[d.t].l[d.s]; l.append(A.satir_d(y.ad, A.dgm(Mantik.tl(d.f), parca_al.bind(d), false, d.f > oyn.para), "Piyasa değeri %s%s" % [Mantik.tl(y.f), ", en az %s W ister" % ["", "450", "650", "850"][y.w] if d.t == "gpu" and y.w > 1 else ""]))
	if oyn.envanter and d_sek != "sat": l.append(A.par("Çantanda: " + ", ".join(oyn.envanter.map(func(p): return Mantik.parca_ad(p) + (" (bozuk)" if p.b else ""))), A.SOLUK, 15))
	A.panel_ac("parcaci" + d_sek, "Nuri Usta", l)

func musteri_e(ilk := false) -> void:
	var m := oyn.musteri; if not m: kapat(); return
	var pc := oyn.vitrindeki(m.pc)
	if ilk: ekran = "musteri"; fare_ver(); soz_y = oyn.musteri_soz(); m_x = Mantik.yuvar((m.teklif + pc.fiyat) / 2., 100) if pc else 0; var h: Vector3 = mus.m.position; var y := (O.position - h) * Vector3(1, 0, 1); y = y.normalized() if y.length() > .2 else Vector3.BACK; mus.m.rotation.y = atan2(y.x, y.z); O.odak = [h + Vector3(0, mus.m.boy * .82, 0), h + y * 1.5 + Vector3(0, mus.m.boy * .92, 0), .4]; mus.m.soyle(3.2)
	var git := A.dgm("Uğurla" if m.hal != "pazar" else "Satma, uğurla", func(): oyn.musteri_gonder(); musteri_git(); kapat(), true)
	if m.hal != "pazar":
		var ay := [git]; if pc and m.odeyen > pc.odenen * .8: ay.push_front(A.dgm("%s yap, sat" % Mantik.tl(m.odeyen), func(): m.hal = "pazar"; m.teklif = m.odeyen; musteri_son(oyn.musteriye_sat(m.odeyen))))
		A.panel_ac("musteri", m.kim, [A.soz(soz_y), A.par("Bu müşteri şunu arıyor: %s." % Mantik.IHTIYAC[m.ih].ipucu), A.par("%s için bütçesi %s civarı." % [Mantik.sinif(pc), Mantik.tl(m.odeyen)]) if pc else null], ay); return
	A.panel_ac("musteri", m.kim, [A.soz(soz_y), A.satir("Seçtiği", Mantik.sinif(pc)), A.satir("Etiket fiyatın", Mantik.tl(pc.fiyat)), A.satir("Teklifi", Mantik.tl(m.teklif), A.YESIL if m.teklif >= pc.odenen else A.KIRMIZI), A.satir("Sana maliyeti", Mantik.tl(pc.odenen)), A.bas2("Karşı fiyatın"), A.fiyat(m_x, func(x): m_x = x; musteri_e())], [A.dgm("%s kabul et" % Mantik.tl(m.teklif), func(): musteri_son(oyn.musteriye_sat(m.teklif))), A.dgm("Karşı fiyat ver", func(): musteri_son(oyn.musteriye_sat(m_x)), true, m_x <= m.teklif), git])
func musteri_son(r: Dictionary) -> void:
	soz_y = r.soz; var ad: String = oyn.musteri.kim; if mus: mus.m.soyle(1.6)
	match r.s:
		"satti": S.cal("para"); musteri_git(); oyn.musteri_gonder(); kapat(); esitle(); kaydet(); A.haber("%s kazandın, %s %s." % [Mantik.tl(r.x), "kârın" if r.kar >= 0 else "zararın", Mantik.tl(absi(r.kar))], 4.5); kazandi_mi()
		"gitti": S.cal("kotu"); musteri_git(); oyn.musteri_gonder(); kapat(); A.haber("%s: %s" % [ad, r.soz], 4.)
		_: S.cal("kotu"); m_x = Mantik.yuvar((oyn.musteri.teklif + m_x) / 2., 100); musteri_e()
func gun_sonu() -> void:
	var o := oyn.gun_bitir(); mus_sil(); sec_ilan = 0; ekran = "gunsonu"; S.cal("gun"); fare_ver(); O.isinla(v3(N.dogus), 0.); O.odak = null; odak_pc = null; esitle(); kaydet(); var l := [A.satir("Sattığın", "%d adet, %s" % [o.adet, Mantik.tl(o.sat)]), A.satir("Satış kârı", Mantik.tl(o.kar), A.YESIL if o.kar >= 0 else A.KIRMIZI), A.satir("Aldığın bilgisayarlar", Mantik.tl(o.al)), A.satir("Parça ve dükkân", Mantik.tl(o.parca)), A.satir("Kira", Mantik.tl(o.kira))]
	for s in o.sikayet: l.append(A.satir("%s bozuk çıktı diye geldi, iade" % s.ad, Mantik.tl(s.x), A.KIRMIZI))
	l.append(A.satir("Kasada kalan", Mantik.tl(o.para), A.YESIL if o.para >= 0 else A.KIRMIZI)); l.append(A.par("Para bitti, kirayı ödeyemedin. Dükkân kapandı." if o.bitti else "Hedefe %s kaldı. Yeni ilanlar geldi." % Mantik.tl(maxi(0, Mantik.HEDEF - o.para)), A.KREM, 17))
	A.panel_ac("gunsonu", "%d. gün bitti" % o.gun, l, [A.dgm("Baştan başla", yeni_oyun) if o.bitti else A.dgm("%d. güne başla" % oyn.gun, func(): kapat(); if not kazandi_mi(): t_sek = "ilan"; telefon())], 2, false)
func kazandi_mi() -> bool:
	if not oyn.hedef_tuttu(): return false
	ekran = "kazandi"; fare_ver(); S.cal("gun"); kaydet(); A.panel_ac("kazandi", "Dükkân artık senin", [A.par("%s biriktirdin ve dükkânı satın aldın. %d günde %d bilgisayar sattın." % [Mantik.tl(Mantik.HEDEF), oyn.gun, oyn.toplam], A.KREM, 18), A.par("İstersen oynamaya devam et.", A.KREM, 18)], [A.dgm("Devam et", kapat)], 2, false); return true

# --- ust bilgi ve gorev
func hud() -> void:
	var s := minf(23.98, oyn.saat); A.para_y.text = Mantik.tl(oyn.para); var y := roundi(oyn.itibar); A.bilgi.text = "%d. gün   %02d:%02d   İtibar %d/5" % [oyn.gun, int(s), int(fmod(s, 1.) * 6) * 10, y]; var g := gorev(); A.is_y.text = g[0]; A.hedef = g[1]; A.hedef_ad = g[2]
	igne.visible = g[1] != null and hal == "oyun" and ekran == ""; if igne.visible: igne.position = g[1] + Vector3(0, 2.15, 0)
func gorev() -> Array:
	var D := [v3(N.dukkan) + Vector3(0, 0, -2.6), "Dükkân"]; var U := [v3(N.usta_on), "Nuri Usta"]; var n := oyn.tasinan.size()
	if n and (not oyn.gel.has("araba") or n >= 3 or not sec_ilan): return ["Bilgisayarı dükkânına taşı.", D[0], D[1]]
	if oyn.musteri and mus and not mus.git: return ["Dükkânda müşteri bekliyor.", mus.m.position, "Müşteri"]
	for i in oyn.ilan: if i.id == sec_ilan and not i.alindi and saticilar.has(i.id): return ["%s ile buluş, bilgisayara bak." % i.kim, saticilar[i.id].g.position, i.kim]
	if oyn.stok:
		var pc: Dictionary = oyn.stok[0]; var ek := Mantik.SIRA.filter(func(t): return not pc.p[t] or (pc.p[t].g and pc.p[t].b)); var ih: bool = ek.size() > 0 and not oyn.envanter.any(func(p): return not p.b and p.t in ek); var par := 0
		for t in ek: var f := oyn.dukkan.filter(func(d): return d.t == t).map(func(d): return d.f); par += f.min() if f else 0
		if ih and par > oyn.para: return ["Paran parçaya yetmiyor. Çantandaki eski parçaları Nuri Usta'ya sat.", U[0], U[1]] if oyn.envanter else ["Paran parçaya yetmiyor. Müşteri bekle ya da bu hâliyle ucuza vitrine koy.", null, ""]
		if ih: return ["Nuri Usta'dan sağlam parça al.", U[0], U[1]]
		return ["Atölyede test et, onar, vitrine koy.", v3(N.atolye), "Atölye"]
	return ["Akşam oldu. Telefondan günü bitir." if oyn.saat >= 21 else "Müşteri beklerken yeni ilan seç (T)." if oyn.vitrin else "Telefondan bir ilan seç (T).", null, ""]
func saticiya(i: Dictionary) -> void:
	if oyn.tasinan.size() >= oyn.kapasite(): S.cal("kotu"); A.haber("El araban dolu. Önce dükkâna bırak." if oyn.gel.has("araba") else "Elin dolu. Önce dükkâna bırak.")
	else: satici(i, true)
func yakin():
	var L := []; var p := O.position; var b := -O.kam.global_basis.z
	for k in saticilar: var s: Dictionary = saticilar[k]; if not s.i.alindi: L.append([s.g.position + Vector3(s.y.x, 0, s.y.z) * .5, 2.6, "%s ile konuş" % s.i.kim, saticiya.bind(s.i)])
	L.append([usta.position, 3., "Nuri Usta ile konuş", func(): parcaci(true)]); L.append([Vector3(masa.x, .13, masa.z), 2.3, "Atölyeyi kullan", func(): atolye(true)])
	if oyn.musteri and mus and mus.geldi: L.append([mus.m.position, 2.6, "%s ile ilgilen" % oyn.musteri.kim, func(): musteri_e(true)])
	var en = null; var ed := 99.
	for q in L: var y: Vector3 = q[0] - p; var d := Vector2(y.x, y.z).length(); if absf(y.y) < 1.8 and d < q[1] and d < ed and (d < 1. or Vector2(b.x, b.z).normalized().dot(Vector2(y.x, y.z).normalized()) > .45): en = q; ed = d
	return en

# --- girdi ve dongu
func _unhandled_input(e: InputEvent) -> void:
	if hal != "oyun": return
	if e is InputEventMouseMotion and ekran == "": O.fare(e)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and ekran == "" and yakin_i: yakin_i[3].call()
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE:
				if ekran == "": duraklat()
				elif A.p_kapat.visible or ekran in ["dur", "harita"]: kapat_dugme()
			KEY_E: if ekran == "" and yakin_i: yakin_i[3].call()
			KEY_T:
				if ekran == "": S.cal("telefon", -14.); telefon()
				elif ekran == "telefon": kapat()
			KEY_M:
				if ekran == "": ekran = "harita"; A.buyuk.visible = true; O.serbest = false
				elif ekran == "harita": kapat()
			KEY_V: if ekran == "": O.ucuncu = not O.ucuncu
			KEY_F11: ayar.tam = not ayar.tam; tam_ekran(ayar.tam); ayar_yaz()
func _notification(w: int) -> void: if w == NOTIFICATION_WM_CLOSE_REQUEST and hal == "oyun": kaydet()

func _process(dt: float) -> void:
	if not hazir: return
	dt = minf(dt, .1); oto_kalite(dt); usta.guncelle(dt); var p := O.position
	for k in saticilar: var s: Dictionary = saticilar[k]; var y: Vector3 = p - s.g.position; if y.length() < 45: s.m.bakis = lerpf(s.m.bakis, wrapf(atan2(y.x, y.z) - s.a, -PI, PI) if y.length() < 7 and absf(wrapf(atan2(y.x, y.z) - s.a, -PI, PI)) < 1.5 else 0., dt * 4); s.m.guncelle(dt)
	musteri_yuru(dt); G.saat_ayarla(minf(oyn.saat, 22.6)); isik_t -= dt; if isik_t < 0: isik_t = .5; C.gece_ayarla(G.gece)
	var ic := p.z > 4.5 and p.z < 16.5 and p.x > -59 and p.x < -50; S.ortam_ayarla(dt, smoothstep(55., 108., p.z), ic); marti_t -= dt; if marti_t < 0: marti_t = randf_range(4., 13.); S.cal3("marti%d" % (randi() % 2), Vector3(p.x + randf_range(-30, 30), 18, maxf(p.z + 10, 112))); if randf() < .12: S.cal3("vapur", Vector3(9, 6, 140), 6.)
	igne.rotation.y += dt * 1.6; igne.position.y += sin(Time.get_ticks_msec() * .003) * .0015
	if hal == "menu": menu_kam(dt); return
	A.oy_p = p; A.oy_a = O.yaw
	if ekran == "":
		var o := oyn.ilerle(dt)
		if o == "musteri": S.cal("zil"); A.haber("Dükkâna müşteri geldi!", 5.); musteri_gel()
		elif o == "kacti": musteri_git(); A.haber("Müşteri beklemekten sıkılıp gitti.")
		elif o == "aksam": A.haber("Akşam oldu. İşin bitince telefondan günü bitir.", 6.)
		if ic and oyn.tasinan: var n := oyn.birak(); S.cal("tak"); A.haber("Bilgisayar atölyede." if n == 1 else "%d bilgisayar atölyede." % n); esitle(); kaydet()
		yakin_i = yakin(); A.ipucu_goster(yakin_i[2] if yakin_i else "")
	gorev_t -= dt; if gorev_t < 0: gorev_t = .2; hud()
func menu_kam(dt: float) -> void:   # menude sehrin ustunde yavas ucus
	menu_t += dt; var l := [[Vector3(-44, 13, 32), Vector3(-6, 5, 2), Vector3(14, 12, 31), Vector3(2, 6, -20)], [Vector3(-72, 5, 98), Vector3(-30, 5, 40), Vector3(-40, 9, 118), Vector3(0, 6, 60)], [Vector3(-66, 2.4, 24), Vector3(-54, 2.4, 10), Vector3(-50.5, 2.2, 22.5), Vector3(-55, 2.2, 10)], [Vector3(-10, 34, 128), Vector3(0, 6, 0), Vector3(30, 30, 124), Vector3(0, 6, -20)]]; var u := fmod(menu_t, 48.); var q: Array = l[int(u / 12)]; var f := fmod(u, 12.) / 12.; O.kam.make_current(); O.kam.fov = 58; O.kam.h_offset = 0; O.kam.global_transform = Transform3D(Basis(), (q[0] as Vector3).lerp(q[2], f)).looking_at((q[1] as Vector3).lerp(q[3], f)); O.beden.orgu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
func oto_kalite(dt: float) -> void:   # kasiyorsa kendiliginden bir kademe dusur
	if not ayar_oto: return
	olcum_t += dt; if olcum_t < 0: olcum_n = 0; return
	olcum_n += 1; if olcum_t < 4.: return
	var f := olcum_n / olcum_t; olcum_t = -1.; olcum_n = 0
	if f < 33 and ayar.kalite > 0 and DisplayServer.window_is_focused(): ayar.kalite -= 1; G.kalite_ayarla(ayar.kalite); ayar_yaz(); olcum_t = -3.
func toz_kur() -> void:
	toz_p = CPUParticles3D.new(); toz_p.emitting = false; toz_p.one_shot = true; toz_p.amount = 90; toz_p.lifetime = 1.5; toz_p.explosiveness = .85; toz_p.direction = Vector3(0, .5, 1); toz_p.spread = 55; toz_p.gravity = Vector3(0, -.12, 0); toz_p.initial_velocity_min = .2; toz_p.initial_velocity_max = .9; toz_p.damping_min = .6; toz_p.damping_max = 1.2; toz_p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; toz_p.emission_box_extents = Vector3(.18, .2, .08); toz_p.scale_amount_min = .3; toz_p.scale_amount_max = 1.
	var q := QuadMesh.new(); q.size = Vector2(.07, .07); var m := StandardMaterial3D.new(); var gt := GradientTexture2D.new(); gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(.5, .5); gt.fill_to = Vector2(1, .5); var gd := Gradient.new(); gd.colors = PackedColorArray([Color(1, 1, 1, .55), Color(1, 1, 1, 0)]); gt.gradient = gd; m.albedo_texture = gt; m.albedo_color = Color(.62, .55, .45, .5); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.vertex_color_use_as_albedo = true; q.material = m; toz_p.mesh = q; add_child(toz_p); toz_p.position = masa + Vector3(0, .25, .12)
func toz_puf() -> void: toz_p.restart()
func igne_kur() -> void:   # hedefin ustunde donen sari igne
	var c := CylinderMesh.new(); c.top_radius = .17; c.bottom_radius = 0; c.height = .42; c.radial_segments = 4; var m := StandardMaterial3D.new(); m.albedo_color = Color("ffb400"); m.emission_enabled = true; m.emission = Color("ffb400"); m.emission_energy_multiplier = .9; m.roughness = .35; c.material = m; igne.mesh = c; igne.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; igne.visible = false; add_child(igne)
