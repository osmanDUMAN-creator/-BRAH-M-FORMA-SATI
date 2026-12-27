extends Node
# Malzeme deposu: isimden ShaderMaterial uretir. Isimler: "D:<doku>" (hazir model dokusu), yuzey adlari, ozel adlar.
const ANA := preload("res://golge/ana.gdshader")
const YER := preload("res://golge/yer.gdshader")
const CAM := preload("res://golge/cam.gdshader")
const CAM_EV := preload("res://golge/cam_ev.gdshader")
const ARAC := preload("res://golge/arac.gdshader")
const YAPRAK := preload("res://golge/yaprak.gdshader")
const INSAN := preload("res://golge/insan.gdshader")
const ISIK := preload("res://golge/isik.gdshader")
const SU := preload("res://golge/su.gdshader")
const UZAK := preload("res://golge/uzak.gdshader")
const CIZGI := preload("res://golge/cizgi.gdshader")
const ANA2 := preload("res://golge/ana2.gdshader")        # iki yuzu de cizilen
const INSAN_S := preload("res://golge/insan_s.gdshader")  # sac ve kas (kesik saydam)
var yuzeyler := {}
var zeminler: Array[ShaderMaterial] = []
var depo := {}
var dokular := {}      # hazir model dokularinin bilgisi (alfa vb.)
var modeller := {}     # ad -> Mesh
var boylar := {}

func _ready() -> void:
	yuzeyler = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/yuzey.json"))
	for i in 4:
		var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://varlik/varlik_%d.json" % i))
		dokular.merge(j.doku); boylar.merge(j.boy)

func yeni(sh: Shader, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh
	for k in p: m.set_shader_parameter(k, p[k])
	return m

func doku(yol: String) -> Texture2D:
	return load("res://varlik/" + yol)

func yzy(ad: String, p := {}, sh: Shader = ANA) -> ShaderMaterial:
	var q := {tA = doku("yuzey/%s_a.jpg" % ad), tN = doku("yuzey/%s_n.jpg" % ad), tO = doku("yuzey/%s_o.jpg" % ad), olcek = yuzeyler[ad]}
	q.merge(p, true); return yeni(sh, q)

func duz(puruz: float, metal: float) -> Texture2D:   # 1x1 ORM
	var i := Image.create(4, 4, false, Image.FORMAT_RGB8); i.fill(Color(1, puruz, metal)); return ImageTexture.create_from_image(i)

const DIS := ["siva1", "siva2", "siva3", "siva4", "tugla1", "tugla2", "tugla3", "tugla4", "tas1", "tas2", "mozaik", "btb", "kaplama", "panel", "beton", "beton2"]
const DERIN := {asfalt = .012, set = .05, arnavut = .045, kaldirim = .022, meydan = .03, parke_tas = .025, baliksirti = .022, levha_tas = .028, deste = .02}
func al(ad: String) -> Material:
	if depo.has(ad): return depo[ad]
	var m: Material
	if ad.begins_with("D:"):
		var d := ad.substr(2); var b: Dictionary = dokular[d]; var p := {}
		for k in b.k: p["t" + k.to_upper()] = doku("doku/%s_%s.%s" % [d, k, "png" if k == "a" and b.alfa and ResourceLoader.exists("res://varlik/doku/%s_a.png" % d) else "jpg"])
		if d == "kent_objects" or d == "fab_windows": p.pencere = 1.; p.duz_renk = 1. if d == "kent_objects" else 0.
		elif d == "kent_glass": p.pencere = 2.
		elif d.begins_with("kent_trim"): p.duz_renk = .9; p.parlak = 2.6
		m = yeni(ANA, p)
	elif ad in DERIN: m = yzy(ad, {tH = doku("yuzey/%s_h.jpg" % ad), derin = DERIN[ad], asfalt = 1. if ad == "asfalt" else 0., soluk = .72 if ad == "deste" else 0., renk = Color(1, 1, 1) if ad != "deste" else Color(.92, .92, .92)}, YER); zeminler.append(m)
	elif yuzeyler.has(ad): m = yzy(ad, {kir = .8 if ad in DIS else .25})
	else:
		match ad:
			"boya", "2boya": m = yeni(ANA2 if ad[0] == "2" else ANA, {tO = duz(.48, 0.)})
			"metal", "2metal": m = yeni(ANA2 if ad[0] == "2" else ANA, {tO = duz(.42, .75)})
			"jant": m = yeni(ANA, {tO = duz(.22, .95)})
			"lastik": m = yeni(ANA, {tO = duz(.85, 0.)})
			"kursun": m = yzy("oluklu", {renk = Color(.42, .46, .5), olcek = 1.6, kir = .6, metal = .4})
			"ahsap_b": m = yzy("deste", {olcek = 1.4, duz_renk = .72, parlak = 3.2, renk = Color(.62, .47, .36), kir = .3})
			"kiremit_d": m = yzy("siva3", {renk = Color(.75, .33, .2)})
			"2tente": m = yeni(ANA2, {tA = tente_doku(), tO = duz(.9, 0.), olcek = 1.2, kir = .3})
			"2kumas": m = yeni(ANA2, {tO = duz(.92, 0.), kir = .2})
			"tabela": m = yeni(ANA2, {tA = doku("tabela_a.png"), tO = duz(.5, 0.)})
			"tabela_i": m = yeni(ISIK, {tA = doku("tabela_a.png"), gunduz_g = .12, gece_g = 1.5})
			"isik": m = yeni(ISIK, {gunduz_g = 1.2, gece_g = 3.5})
			"isik_l": m = yeni(ISIK, {gunduz_g = .1, gece_g = 9.})
			"isik_far": m = yeni(ISIK, {gunduz_g = .5, gece_g = 7., puruz = .08})
			"isik_stop": m = yeni(ISIK, {gunduz_g = .25, gece_g = 3., puruz = .15})
			"cam": m = yeni(CAM)
			"cam_ev": m = yeni(CAM_EV)
			"cam_ofis": m = yeni(CAM_EV, {hucre = 3.})
			"arac": m = yeni(ARAC)
			"arac_cam": m = yeni(ARAC, {cam = 1.})
			"2yaprak": m = yeni(YAPRAK, {tA = doku("yaprak_a.png"), tN = doku("yaprak_n.png")})
			"2cicek": m = yeni(YAPRAK, {tA = doku("yaprak_a.png"), tN = doku("yaprak_n.png"), cicek = 1.})
			"ahsap_boya": m = yzy("ahsap", {duz_renk = .82, olcek = 1.5, kir = .55})
			"uzak": m = yeni(UZAK)
			"uzak_y": m = yeni(UZAK, {pencere = 0.})
			"cizgi": m = yeni(CIZGI)
			"su": m = yeni(SU, {tG = su_normal()})
			"havuz": m = yeni(SU, {tG = su_normal(), dalga = .12, berrak = .9, koyu = Color(.02, .12, .1), acik = Color(.1, .3, .22)})
			_: push_warning("malzeme yok: " + ad); m = yeni(ANA)
	depo[ad] = m
	return m

func tente_doku() -> Texture2D:
	var i := Image.create(64, 8, true, Image.FORMAT_RGB8)
	for x in 64: for y in 8: i.set_pixel(x, y, Color(.95, .93, .88) if x < 32 else Color(.42, .42, .42))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)

var _sn: Texture2D
func su_normal() -> Texture2D:
	if _sn: return _sn
	var n := NoiseTexture2D.new(); n.width = 512; n.height = 512; n.seamless = true; n.as_normal_map = true; n.bump_strength = 6.; var f := FastNoiseLite.new(); f.frequency = .012; f.fractal_octaves = 4; n.noise = f; _sn = n; return n

func insan(ad: String, sac: bool) -> ShaderMaterial:
	var k := "i:%s:%s" % [ad, sac]
	if not depo.has(k): depo[k] = yeni(INSAN_S if sac else INSAN, {tA = doku("insan/%s_a.webp" % ad), tN = doku("insan/%s_n.png" % ad), tO = doku("insan/%s_o.png" % ad)})
	return depo[k]

func kaplat(me: Mesh) -> void:
	for i in me.get_surface_count():
		var e := me.surface_get_material(i)
		if e: me.surface_set_material(i, al(e.resource_name))

func model(ad: String) -> Mesh:
	if modeller.is_empty():
		for f in ["varlik_0", "varlik_1", "varlik_2", "varlik_3", "parca", "araba"]:
			var k: Node = (load("res://varlik/%s.glb" % f) as PackedScene).instantiate()
			for c in k.find_children("*", "MeshInstance3D", true, false): kaplat(c.mesh); modeller[str(c.name)] = c.mesh
			k.free()
	return modeller[ad]
