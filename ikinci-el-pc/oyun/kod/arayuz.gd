class_name Arayuz extends CanvasLayer
# Ekrandaki her sey: ust bilgi, kucuk harita, panel, parca etiketleri, hedef isareti, menuler
const KOYU := Color(.055, .075, .085, .93); const SARI := Color("ffd21f"); const KREM := Color("efe9dc"); const SOLUK := Color("a9b0ae"); const YESIL := Color("7bd88f"); const KIRMIZI := Color("ff8a75"); const CIZ := Color(1, 1, 1, .09)
var tema := Theme.new(); var dar: Font; var dar_k: Font; var yazi: Font; var yazi_k: Font
var kok := Control.new(); var hud := Control.new(); var para_y: Label; var bilgi: Label; var is_y: Label; var ipucu: PanelContainer; var ipucu_y: Label; var haber_k: PanelContainer; var haber_y: Label; var haber_t := 0.; var nisan: Control
var panel: PanelContainer; var p_bas: Label; var p_govde: VBoxContainer; var p_ayak: VBoxContainer; var p_kay: ScrollContainer; var p_kapat: Button; var p_ad := ""; var etiketler := []; var et_kat := Control.new(); var isaret: Control; var harita: Control; var buyuk: Control; var menu: Control; var perde: ColorRect; var yukle_y: Label
var hedef = null; var hedef_ad := ""; var oy_p := Vector3.ZERO; var oy_a := 0.; var noktalar := []; var har_doku: Texture2D; var tus: Label; var hk := Panel.new()
signal tik; signal kapatildi

func kutu(renk := KOYU, r := 12, ic := 14, kenar := CIZ) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = renk; s.set_corner_radius_all(r); s.set_content_margin_all(ic); s.border_color = kenar; s.set_border_width_all(1); s.anti_aliasing = true; return s
func _ready() -> void:
	dar = load("res://arayuz/dar.ttf"); dar_k = load("res://arayuz/dar_k.ttf"); yazi = load("res://arayuz/yazi.ttf"); yazi_k = load("res://arayuz/yazi_k.ttf"); har_doku = load("res://varlik/harita.png")
	tema.default_font = yazi; tema.default_font_size = 16; tema.set_color("font_color", "Label", KREM)
	var d := kutu(SARI, 9, 9, Color(0, 0, 0, 0)); d.content_margin_left = 16; d.content_margin_right = 16; var dh := d.duplicate(); dh.bg_color = SARI.lightened(.25); var dp := d.duplicate(); dp.bg_color = SARI.darkened(.15); var dd := d.duplicate(); dd.bg_color = Color(1, 1, 1, .06)
	for k in [["normal", d], ["hover", dh], ["pressed", dp], ["disabled", dd], ["focus", StyleBoxEmpty.new()]]: tema.set_stylebox(k[0], "Button", k[1])
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]: tema.set_color(k, "Button", Color(.06, .08, .09))
	tema.set_color("font_disabled_color", "Button", Color(1, 1, 1, .32)); tema.set_font("font", "Button", yazi_k); tema.set_font_size("font_size", "Button", 16)
	var kb := StyleBoxFlat.new(); kb.bg_color = Color(1, 1, 1, .2); kb.set_corner_radius_all(4); kb.content_margin_left = 6; tema.set_stylebox("grabber", "VScrollBar", kb); tema.set_stylebox("grabber_highlight", "VScrollBar", kb); tema.set_stylebox("grabber_pressed", "VScrollBar", kb); tema.set_stylebox("scroll", "VScrollBar", StyleBoxEmpty.new())
	kok.theme = tema; kok.set_anchors_preset(Control.PRESET_FULL_RECT); kok.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(kok)
	for c in [hud, et_kat]: c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; kok.add_child(c)
	hud_kur(); panel_kur(); perde = ColorRect.new(); perde.color = Color(.05, .07, .08); perde.set_anchors_preset(Control.PRESET_FULL_RECT); perde.mouse_filter = Control.MOUSE_FILTER_IGNORE; kok.add_child(perde)
	yukle_y = yz("Şehir hazırlanıyor", 30, KREM, dar_k); yukle_y.set_anchors_preset(Control.PRESET_FULL_RECT); yukle_y.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; yukle_y.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; perde.add_child(yukle_y)

func yz(s: String, b := 16, c := KREM, f: Font = null) -> Label:
	var l := Label.new(); l.text = s; l.add_theme_font_size_override("font_size", b); l.add_theme_color_override("font_color", c); if f: l.add_theme_font_override("font", f)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func sar(l: Label) -> Label: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; return l
func dgm(s: String, f: Callable, iki := false, kapali := false) -> Button:
	var b := Button.new(); b.text = s; b.disabled = kapali; b.focus_mode = Control.FOCUS_NONE; b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if iki:
		var n := kutu(Color(1, 1, 1, .09), 9, 9, Color(1, 1, 1, .12)); n.content_margin_left = 14; n.content_margin_right = 14; var h := n.duplicate(); h.bg_color = Color(1, 1, 1, .19); b.add_theme_stylebox_override("normal", n); b.add_theme_stylebox_override("hover", h); b.add_theme_stylebox_override("pressed", h)
		for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, KREM)
	b.pressed.connect(func(): tik.emit(); f.call()); return b
func yatay(l: Array, ara := 8) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", ara); for c in l: h.add_child(c)
	return h
func esnek(c: Control) -> Control: c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; return c

func hud_kur() -> void:
	var g := PanelContainer.new(); g.add_theme_stylebox_override("panel", kutu(KOYU, 14, 16)); g.position = Vector2(20, 18); hud.add_child(g); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 1); g.add_child(v); para_y = yz("", 38, SARI, dar_k); bilgi = yz("", 16, KREM); v.add_child(para_y); v.add_child(bilgi); is_y = yz("", 17, KREM, yazi_k); is_y.custom_minimum_size.x = 290; sar(is_y); var a := HSeparator.new(); var sb := StyleBoxLine.new(); sb.color = Color(1, 1, 1, .14); a.add_theme_stylebox_override("separator", sb); a.add_theme_constant_override("separation", 13); v.add_child(a); v.add_child(is_y); g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nisan = Control.new(); nisan.set_anchors_preset(Control.PRESET_CENTER); nisan.draw.connect(func(): nisan.draw_circle(Vector2.ZERO, 3.2, Color(0, 0, 0, .35)); nisan.draw_circle(Vector2.ZERO, 2., Color(1, 1, 1, .9))); hud.add_child(nisan)
	ipucu = PanelContainer.new(); var ib := kutu(KOYU, 12, 11); ib.content_margin_right = 18; ipucu.add_theme_stylebox_override("panel", ib); hud.add_child(ipucu); var e := PanelContainer.new(); var eb := kutu(SARI, 7, 2, Color(0, 0, 0, 0)); eb.content_margin_left = 10; eb.content_margin_right = 10; e.add_theme_stylebox_override("panel", eb); e.add_child(yz("E", 19, Color(.06, .08, .09), dar_k)); ipucu_y = yz("", 18, KREM, yazi_k); ipucu.add_child(yatay([e, ipucu_y], 12)); ipucu.visible = false
	haber_k = PanelContainer.new(); haber_k.add_theme_stylebox_override("panel", kutu(KOYU, 12, 15)); haber_y = yz("", 18, KREM); haber_k.add_child(haber_y); kok.add_child(haber_k); haber_k.modulate.a = 0; haber_k.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tus = yz("T telefon     M harita     Shift koş     Esc menü", 14, Color(1, 1, 1, .62)); tus.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .7)); tus.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 20); hud.add_child(tus)
	isaret = Control.new(); isaret.set_anchors_preset(Control.PRESET_FULL_RECT); isaret.mouse_filter = Control.MOUSE_FILTER_IGNORE; isaret.draw.connect(isaret_ciz); hud.add_child(isaret)
	harita = Control.new(); harita.custom_minimum_size = Vector2(200, 200); harita.size = Vector2(200, 200); harita.clip_contents = true; harita.mouse_filter = Control.MOUSE_FILTER_IGNORE; harita.draw.connect(harita_ciz.bind(false)); hk.add_theme_stylebox_override("panel", kutu(KOYU, 14, 0)); hk.mouse_filter = Control.MOUSE_FILTER_IGNORE; hk.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); hk.offset_left = -232; hk.offset_right = -20; hk.offset_top = 18; hk.offset_bottom = 230; hud.add_child(hk); hk.add_child(harita); harita.position = Vector2(6, 6)
	buyuk = Control.new(); buyuk.set_anchors_preset(Control.PRESET_FULL_RECT); buyuk.mouse_filter = Control.MOUSE_FILTER_IGNORE; buyuk.draw.connect(harita_ciz.bind(true)); buyuk.visible = false; kok.add_child(buyuk)

func dunya2(p: Vector3) -> Vector2: return Vector2((p.x + 170) * 4, (p.z + 150) * 4)
const YERLER := [["Dükkânın", -54.5, 10], ["Bilgisayarcılar Pasajı", 0, 74], ["Nuri Usta", 14, 62], ["Çarşı", -70, 64], ["Park", 70, 78], ["Meydan", 0, 8], ["Cami", 0, -72], ["Merdivenli Sokak", -70, -68], ["Sanayi", -128, -66], ["Şantiye", 57, -70], ["Vapur iskelesi", 0, 128], ["Sahil", -70, 104], ["Otopark", -124, 70], ["Üst geçit", 70, 28]]
func harita_ciz(b: bool) -> void:
	var c: Control = buyuk if b else harita; var o: Vector2; var k: float
	if b: var e := c.size; k = (e.y - 60) / 1360.; o = Vector2((e.x - 1360 * k) / 2, 30); c.draw_rect(Rect2(Vector2.ZERO, e), Color(.03, .05, .06, .82)); c.draw_texture_rect(har_doku, Rect2(o, Vector2(1360, 1360) * k), false)
	else: k = .42; o = Vector2(100, 100) - dunya2(oy_p) * k; c.draw_rect(Rect2(0, 0, 200, 200), Color(.36, .38, .38)); c.draw_texture_rect(har_doku, Rect2(o, Vector2(1360, 1360) * k), false)
	if b:
		for y in YERLER: var q := o + dunya2(Vector3(y[1], 0, y[2])) * k; var w := dar_k.get_string_size(y[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x; c.draw_string_outline(dar_k, q + Vector2(-w / 2, 5), y[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 7, Color(.05, .07, .08, .9)); c.draw_string(dar_k, q + Vector2(-w / 2, 5), y[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 17, KREM)
	for n in noktalar: var q := o + dunya2(n[0]) * k; c.draw_circle(q, 5.5 if b else 4.5, Color(.05, .07, .08)); c.draw_circle(q, 4. if b else 3.2, n[1])
	if hedef != null:
		var q := o + dunya2(hedef) * k; if not b: q = q.clamp(Vector2(9, 9), Vector2(191, 191))
		c.draw_circle(q, 8, Color(.05, .07, .08)); c.draw_circle(q, 6, SARI)
	var p := o + dunya2(oy_p) * k; var y := Vector2(-sin(oy_a), -cos(oy_a)); var s := Vector2(-y.y, y.x); var u := 1.35 if b else 1.
	for z in [[2.6, Color(.05, .07, .08)], [0., Color.WHITE]]: var g: float = z[0]; c.draw_colored_polygon(PackedVector2Array([p + y * (11 + g * 1.4) * u, p - y * (7 + g) * u + s * (7 + g) * u, p - y * 3.5 * u, p - y * (7 + g) * u - s * (7 + g) * u]), z[1])

func isaret_ciz() -> void:
	if hedef == null: return
	var kam := get_viewport().get_camera_3d(); var h: Vector3 = hedef + Vector3(0, 2.1, 0); var e := isaret.size; var m := e / 2; var uz := oy_p.distance_to(hedef); if uz < 2.5: return
	var p := kam.unproject_position(h) * (e / Vector2(get_viewport().get_visible_rect().size)); var arka := kam.is_position_behind(h)
	if arka: p = m + (m - p).normalized() * 4000.
	var a := Rect2(60, 150 if p.x < 360 else 60, e.x - 120, e.y - (230 if p.x < 360 else 140))
	if not a.has_point(p):
		var y := (p - m); if arka and absf(y.y) < 1.: y.y = 200.
		var t := minf((a.size.x / 2) / maxf(absf(y.x), .01), (a.size.y / 2) / maxf(absf(y.y), .01)); p = m + y * t; p = p.clamp(a.position, a.end)
	var s := 9.; isaret.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s - 3), p + Vector2(s + 3, 0), p + Vector2(0, s + 3), p + Vector2(-s - 3, 0)]), Color(.05, .07, .08, .85)); isaret.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, 0), p + Vector2(0, s), p + Vector2(-s, 0)]), SARI)
	var y2 := "%s  %d m" % [hedef_ad, roundi(uz)] if hedef_ad else "%d m" % roundi(uz); var w := yazi_k.get_string_size(y2, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x; var q := Vector2(clampf(p.x - w / 2, 12, e.x - w - 12), p.y + 30); isaret.draw_string_outline(yazi_k, q, y2, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 6, Color(.05, .07, .08, .85)); isaret.draw_string(yazi_k, q, y2, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, KREM)

func panel_kur() -> void:
	panel = PanelContainer.new(); panel.add_theme_stylebox_override("panel", kutu(Color(.055, .075, .085, .96), 16, 20)); kok.add_child(panel); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); panel.add_child(v)
	p_bas = yz("", 32, SARI, dar_k); p_kapat = dgm("Kapat  Esc", func(): kapatildi.emit(), true); var ust := yatay([esnek(p_bas), p_kapat]); p_kapat.size_flags_vertical = Control.SIZE_SHRINK_CENTER; v.add_child(ust); p_kay = ScrollContainer.new(); p_kay.size_flags_vertical = Control.SIZE_EXPAND_FILL; p_kay.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; v.add_child(p_kay); var mr := MarginContainer.new(); mr.add_theme_constant_override("margin_right", 10); esnek(mr); p_kay.add_child(mr); p_govde = VBoxContainer.new(); p_govde.add_theme_constant_override("separation", 9); esnek(p_govde); mr.add_child(p_govde); p_ayak = VBoxContainer.new(); p_ayak.add_theme_constant_override("separation", 8); v.add_child(p_ayak); panel.visible = false
# genislik: 0 sag panel, 1 orta genis
func panel_ac(ad: String, bas: String, govde: Array, ayak := [], genis := 0, kapanir := true) -> void:
	var y := p_kay.scroll_vertical if ad == p_ad and panel.visible else 0; p_ad = ad; p_bas.text = bas; p_kapat.visible = kapanir
	for q in [p_govde, p_ayak]: for c in q.get_children(): q.remove_child(c); c.queue_free()
	for c in govde: if c: p_govde.add_child(c)
	for c in ayak: if c: p_ayak.add_child(c)
	p_ayak.visible = ayak.size() > 0; panel.set_anchors_preset(Control.PRESET_RIGHT_WIDE if not genis else Control.PRESET_CENTER)
	if genis: var w := 760. if genis == 1 else 520.; var h := 560. if genis == 1 else 500.; panel.offset_left = -w / 2; panel.offset_right = w / 2; panel.offset_top = -h / 2; panel.offset_bottom = h / 2
	else: panel.offset_left = -470; panel.offset_right = -20; panel.offset_top = 20; panel.offset_bottom = -20
	panel.visible = true; await get_tree().process_frame; p_kay.scroll_vertical = y
func panel_kapat() -> void: panel.visible = false; p_ad = ""; etiket_sil()
func satir(a: String, b: String, c := KREM, alt := "", alt_c := SOLUK) -> Control:
	var l := VBoxContainer.new(); l.add_theme_constant_override("separation", 0); esnek(l); l.add_child(sar(yz(a, 16))); if alt: l.add_child(sar(yz(alt, 14, alt_c)))
	var r := yz(b, 21, c, dar_k); r.size_flags_vertical = Control.SIZE_SHRINK_CENTER; return cizgili(yatay([l, r], 12))
func satir_d(a: String, d: Control, alt := "", alt_c := SOLUK) -> Control:
	var l := VBoxContainer.new(); l.add_theme_constant_override("separation", 0); esnek(l); l.add_child(sar(yz(a, 16))); if alt: l.add_child(sar(yz(alt, 14, alt_c)))
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; d.size_flags_vertical = Control.SIZE_SHRINK_CENTER; return cizgili(yatay([l, d], 12))
func cizgili(c: Control) -> Control: var p := PanelContainer.new(); var s := StyleBoxFlat.new(); s.bg_color = Color(0, 0, 0, 0); s.border_color = Color(1, 1, 1, .1); s.border_width_bottom = 1; s.content_margin_bottom = 7; s.content_margin_top = 1; p.add_theme_stylebox_override("panel", s); p.add_child(c); return p
func par(s: String, c := KREM, b := 16) -> Label: return sar(yz(s, b, c))
func bas2(s: String) -> Label: return yz(s, 23, KREM, dar_k)
func soz(s: String) -> Control: var p := PanelContainer.new(); var k := kutu(Color("efe9dc"), 12, 13, Color(0, 0, 0, 0)); p.add_theme_stylebox_override("panel", k); p.add_child(sar(yz(s, 17, Color(.09, .11, .12), yazi_k))); return p
func sekme(l: Array, secili, f: Callable) -> Control:
	var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation", 7); h.add_theme_constant_override("v_separation", 7); for k in l: h.add_child(dgm(k[1], f.bind(k[0]), k[0] != secili))
	return h
func fiyat(x: int, koy: Callable) -> Control:
	var l := []; for d in [-500, -100]: l.append(dgm("−%d" % -d, func(): koy.call(maxi(0, x + d)), true))
	var y := yz(Mantik.tl(x), 27, SARI, dar_k); y.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.append(esnek(y)); for d in [100, 500]: l.append(dgm("+%d" % d, func(): koy.call(x + d), true))
	return yatay(l, 6)
func kart(l: Array, secili := false) -> Control:
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", kutu(Color(1, 1, 1, .055), 11, 13, SARI if secili else CIZ)); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 3); p.add_child(v); esnek(p); for c in l: v.add_child(c)
	return p

func etiket_sil() -> void:
	for e in etiketler: e[0].queue_free()
	etiketler = []
func etiket(yer: Callable, s: String, f: Callable, renk := KREM) -> void:   # 3B noktaya bagli dugme
	var b := dgm(s, f, true); var n := kutu(Color(.055, .075, .085, .9), 9, 6, renk); n.content_margin_left = 11; n.content_margin_right = 11; n.set_border_width_all(2 if renk != KREM else 1); var h := n.duplicate(); h.bg_color = Color(.16, .2, .22, .96); b.add_theme_stylebox_override("normal", n); b.add_theme_stylebox_override("hover", h); b.add_theme_stylebox_override("pressed", h); b.add_theme_font_size_override("font_size", 15); et_kat.add_child(b); etiketler.append([b, yer])
func haber(s: String, sn := 3.6) -> void: haber_y.text = s; haber_t = sn; haber_k.reset_size()
func ipucu_goster(s: String) -> void: ipucu.visible = s != ""; if s and ipucu_y.text != s: ipucu_y.text = s; ipucu.reset_size()
func _process(dt: float) -> void:
	var e := kok.size; haber_t -= dt; haber_k.modulate.a = move_toward(haber_k.modulate.a, 1. if haber_t > 0 else 0., dt * 5); haber_k.position = Vector2((e.x - haber_k.size.x) / 2 - (225 if panel.visible and panel.anchor_left == 1. else 0), 24 + (1. - haber_k.modulate.a) * -14); ipucu.position = Vector2((e.x - ipucu.size.x) / 2, e.y * .69)
	for c in [nisan, tus, isaret, hk]: c.visible = not panel.visible and not buyuk.visible
	if hud.visible: isaret.queue_redraw(); harita.queue_redraw()
	if buyuk.visible: buyuk.queue_redraw()
	if etiketler:
		var kam := get_viewport().get_camera_3d(); var o := Vector2(get_viewport().get_visible_rect().size); var yy := []
		for t in etiketler:
			var q: Vector2 = kam.unproject_position(t[1].call()) * (e / o); var b: Button = t[0]; var r := Rect2(q - Vector2(14, b.size.y / 2), b.size)
			for z in yy: if z.grow(3).intersects(r): r.position.y = z.end.y + 4
			b.position = r.position.clamp(Vector2(6, 6), e - b.size); yy.append(Rect2(b.position, b.size))
func menu_ac(l: Array, baslik := "İKİNCİ EL PC", alt := "Bilgisayar al, onar, sat. Koca bir şehir seni bekliyor.") -> void:
	menu_kapat(); menu = Control.new(); menu.set_anchors_preset(Control.PRESET_FULL_RECT); kok.add_child(menu); var gr := TextureRect.new(); var gt := GradientTexture2D.new(); var gd := Gradient.new(); gd.colors = PackedColorArray([Color(.03, .05, .06, .92), Color(.03, .05, .06, 0)]); gt.gradient = gd; gr.texture = gt; gr.set_anchors_preset(Control.PRESET_FULL_RECT); gr.anchor_right = .62; gr.stretch_mode = TextureRect.STRETCH_SCALE; gr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; menu.add_child(gr)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); v.set_anchors_preset(Control.PRESET_LEFT_WIDE); v.offset_left = 76; v.offset_right = 470; v.alignment = BoxContainer.ALIGNMENT_CENTER; menu.add_child(v); v.add_child(yz(baslik, 84, SARI, dar_k)); var a := par(alt, KREM, 18); v.add_child(a); var bs := Control.new(); bs.custom_minimum_size.y = 14; v.add_child(bs); for c in l: v.add_child(c)
func menu_kapat() -> void: if menu: menu.queue_free(); menu = null
