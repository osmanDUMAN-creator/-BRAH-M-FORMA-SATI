class_name Mantik extends RefCounted
# Oyunun ekonomisi: parcalar, bilgisayarlar, ilanlar, pazarlik, musteriler, gun sonu. Ekrandan bagimsizdir.
const TUR := {
	"gpu": {ad = "Ekran kartı", l = [{ad = "Dahili grafik", f = 0, w = 0}, {ad = "Şimşek 50", f = 3500, w = 1}, {ad = "Şimşek 60", f = 7000, w = 1}, {ad = "Şimşek 70", f = 12000, w = 2}, {ad = "Şimşek 80", f = 19000, w = 2}, {ad = "Şimşek 90", f = 30000, w = 3}]},
	"cpu": {ad = "İşlemci", l = [{ad = "Çınar 3", f = 1500}, {ad = "Çınar 5", f = 3000}, {ad = "Çınar 7", f = 5500}, {ad = "Çınar 9", f = 9500}]},
	"ram": {ad = "RAM", l = [{ad = "8 GB", f = 900}, {ad = "16 GB", f = 1900}, {ad = "32 GB", f = 4000}]},
	"disk": {ad = "Disk", l = [{ad = "500 GB HDD", f = 400}, {ad = "500 GB SSD", f = 1400}, {ad = "1 TB SSD", f = 2600}]},
	"psu": {ad = "Güç kaynağı", l = [{ad = "450 W", f = 700}, {ad = "650 W", f = 1400}, {ad = "850 W", f = 2600}]}}
const SIRA := ["gpu", "cpu", "ram", "disk", "psu"]
const KASA := [500, 900, 1300, 1800]
const ARIZA := {"gpu": "Ekran kartı görüntü vermiyor", "cpu": "İşlemci aşırı ısınıyor", "ram": "RAM hata veriyor", "disk": "Diskte bozuk sektör var", "psu": "Güç kaynağı yanık kokuyor"}
const HEDEF := 100000
const KIRA := 600
const BASLANGIC := 12000
const AD := [["Emre", "genc"], ["Hasan Amca", "dede"], ["Zeynep", "ogrenci"], ["Kerem", "bey"], ["Sevgi Hanım", "hanim"], ["Murat", "adam"], ["Burak", "genc"], ["Rıza Dede", "dede"], ["Elif", "kiz"], ["Cem Bey", "bey"], ["Nermin Teyze", "teyze"], ["Volkan", "adam"], ["Salih Usta", "esnaf"], ["Derya", "sporcu"], ["Tarık Bey", "bey"], ["Ayşe", "kiz"], ["Osman Abi", "esnaf"]]
const TIP := {
	"durust": {soz = "Her şeyi açık açık söylerim, gizlim saklım yok.", min = .86, sabir = 4},
	"acele": {soz = "Taşınıyorum, bugün elden çıkarmam lazım.", min = .72, sabir = 3},
	"inatci": {soz = "Fiyatı belli, çok da pazarlık yapmam.", min = .93, sabir = 2},
	"uyanik": {soz = "Tertemiz, hiç sorunu yok, alan kazanır!", min = .8, sabir = 3}}
const IHTIYAC := [
	{ad = "ofis", soz = "Evrak işleri için sessiz sakin bir bilgisayar arıyorum.", but = [6500, 12000], ipucu = "ucuz ve sağlam bir ofis PC'si"},
	{ad = "okul", soz = "Okul için hızlı açılan bir şey lazım, SSD olsun.", but = [7500, 15000], ipucu = "SSD'li bir ev PC'si"},
	{ad = "oyun", soz = "Oyun oynayacağım, ekran kartı iyi olsun, 16 GB RAM şart.", but = [15000, 34000], ipucu = "Şimşek 60 ve üstü, 16 GB RAM'li PC"},
	{ad = "yayin", soz = "Yayın açıyorum, en güçlüsünden istiyorum.", but = [32000, 68000], ipucu = "Şimşek 80 ve üstü, güçlü işlemcili PC"}]
const GELISTIRME := [
	{id = "araba", ad = "El arabası", f = 3500, ne = "Bir seferde 3 bilgisayar taşırsın."},
	{id = "test", ad = "Test çantası", f = 4500, ne = "Satıcıda 2 parçaya daha bakabilirsin."},
	{id = "vitrin", ad = "Büyük vitrin", f = 6000, ne = "Vitrine 3 yerine 6 bilgisayar sığar."},
	{id = "tabela", ad = "Işıklı tabela", f = 8000, ne = "Müşteriler daha sık gelir."}]
const KAYIT := ["para", "gun", "saat", "itibar", "no", "stok", "vitrin", "envanter", "ilan", "tasinan", "gel", "musteri", "musteri_t", "sikayet", "gunluk", "kazandi", "bitti", "toplam", "dukkan"]
var yer_sayisi := 14
var rnd := RandomNumberGenerator.new()
var para := 0; var gun := 1; var saat := 9.; var itibar := 3.; var no := 1
var stok := []; var vitrin := []; var envanter := []; var ilan := []; var tasinan := []; var gel := {}; var musteri := {}; var musteri_t := 6.; var sikayet := []; var gunluk := {}; var kazandi := false; var bitti := false; var toplam := 0; var dukkan := []

static func yuvar(x: float, b := 50) -> int: return maxi(0, roundi(x / b) * b)
static func tl(x: float) -> String:
	var s := str(absi(roundi(x))); var o := ""
	for i in s.length(): o += s[i]; if (s.length() - i - 1) % 3 == 0 and i < s.length() - 1: o += "."
	return ("-" if x < -.5 else "") + o + " TL"
static func parca_ad(p) -> String: return TUR[p.t].l[p.s].ad if p else "Boş"
static func parca_deger(p) -> int: return 0 if not p else yuvar(TUR[p.t].l[p.s].f * .12) if p.b else TUR[p.t].l[p.s].f
static func eksik_guc(pc: Dictionary) -> bool:
	var g = pc.p.gpu; var u = pc.p.psu; return g and u and not g.b and TUR.gpu.l[g.s].w > [1, 2, 3][u.s]
static func calisir(pc: Dictionary) -> bool:
	return SIRA.all(func(t): return pc.p[t] and not pc.p[t].b) and not eksik_guc(pc)
static func tam(pc: Dictionary) -> bool: return SIRA.all(func(t): return pc.p[t] != null)
# saglam: arizalar yokmus gibi; bilinen: yalnizca ortaya cikmis arizalar sayilir
static func deger(pc: Dictionary, saglam := false, bilinen := false) -> int:
	var t: float = KASA[pc.kasa] + 800 + (pc.p.cpu.s * 500 if pc.p.cpu else 0); var boz := 0
	for k in SIRA:
		var p = pc.p[k]
		if not p: boz += 1; continue
		if p.b and not saglam and (not bilinen or p.g): boz += 1; t += parca_deger(p)
		else: t += TUR[k].l[p.s].f
	if not boz and eksik_guc(pc): boz += 1
	return yuvar(t * (.82 if boz else 1.12) * (.93 if pc.toz else 1.))
static func sinif(pc: Dictionary) -> String:
	var g: int = pc.p.gpu.s if pc.p.gpu else 0; return "Güçlü oyun PC'si" if g >= 4 else "Oyun PC'si" if g >= 2 else "Ev PC'si" if g == 1 else "Ofis PC'si"
static func uyar(i: int, pc: Dictionary) -> bool:
	var p: Dictionary = pc.p
	match i:
		0: return p.gpu.s <= 2
		1: return p.gpu.s <= 2 and p.disk.s >= 1
		2: return p.gpu.s >= 2 and p.ram.s >= 1
		_: return p.gpu.s >= 4 and p.cpu.s >= 2 and p.ram.s >= 1

func _init(tohum := -1) -> void:
	if tohum >= 0: rnd.seed = tohum
	else: rnd.randomize()
	sifirla()
func r(a: float, b: float) -> float: return rnd.randf_range(a, b)
func sec(l: Array): return l[rnd.randi() % l.size()]
func bos_gun() -> Dictionary: return {al = 0, sat = 0, parca = 0, kar = 0, adet = 0}
func sifirla() -> void:
	para = BASLANGIC; gun = 1; saat = 9.; itibar = 3.; no = 1; stok = []; vitrin = []; envanter = []; ilan = []; tasinan = []; gel = {}; musteri = {}; musteri_t = 6.; sikayet = []; gunluk = bos_gun(); kazandi = false; bitti = false; toplam = 0
	ilan_yenile(true); dukkan_yenile()
func kaydet() -> String:
	var d := {}
	for k in KAYIT: d[k] = get(k)
	return var_to_str(d)
func yukle(s: String) -> bool:
	var d = str_to_var(s)
	if not d is Dictionary or not d.has("gun"): return false
	for k in KAYIT: if d.has(k): set(k, d[k])
	return true
func yeni_no() -> int: no += 1; return no - 1
func parca(t: String, s: int, g := false) -> Dictionary: return {t = t, s = s, b = false, g = g}
func pc_yap(kademe: float) -> Dictionary:
	var g := clampi(roundi(kademe + r(-.6, .6)), 0, 5); var c := clampi(roundi(g * .62 + r(-.5, .7)), 0, 3); var w: int = TUR.gpu.l[g].w
	return {id = yeni_no(), kasa = clampi(roundi(g * .6 + r(-.6, .8)), 0, 3), renk = rnd.randi() % 4, toz = rnd.randf() < .55, odenen = 0, fiyat = 0,
		p = {"gpu": parca("gpu", g), "cpu": parca("cpu", c), "ram": parca("ram", clampi(roundi(g * .42 + r(-.5, .6)), 0, 2)), "disk": parca("disk", clampi(roundi(g * .4 + r(-.4, .8)), 0, 2)), "psu": parca("psu", clampi(roundi(g * .4 + r(-.3, .4)), maxi(w - 1, 0), 2))}}
# ilanlar oyuncunun butcesine gore: hep alabilecegi birkac tane olur
func ilan_yenile(ilk := false) -> void:
	var but := float(para); for p in stok + vitrin: but += p.odenen * .4
	but = maxf(6000, but); var ust := 1.6 if but < 14000 else 2.6 if but < 26000 else 3.6 if but < 45000 else 5.
	ilan = ilan.filter(func(i): return i.alindi == 0 and rnd.randf() < .25 and not ilk)
	var yerler := range(yer_sayisi).filter(func(q): return not ilan.any(func(x): return x.yer == q)); var adlar := range(AD.size()).filter(func(q): return not ilan.any(func(x): return x.kim == AD[q][0]))
	while ilan.size() < 6:
		var n := ilan.size(); var k := r(.1, minf(1.2, ust)) if n < 2 else r(.4, ust); var pc := pc_yap(k); var tip: String = sec(["durust", "durust", "acele", "inatci", "uyanik", "uyanik"])
		var o := 0. if ilk and n == 0 else .85 if tip == "uyanik" else .3 if tip == "inatci" else .45; var a := (2 if rnd.randf() < .25 else 1) if rnd.randf() < o else 0
		var l := SIRA.filter(func(t): return t != "gpu" or pc.p.gpu.s > 0)
		for i in a: var t: String = l.pop_at(rnd.randi() % l.size()); pc.p[t].b = true; if tip == "durust": pc.p[t].g = true
		if pc.p.gpu.s == 0: pc.p.gpu.g = true
		var ist := yuvar(deger(pc, false, true) * r(.74, .9) * (.94 if tip == "acele" else 1.), 100); var kim: Array = AD[adlar.pop_at(rnd.randi() % adlar.size())]
		ilan.append({id = yeni_no(), pc = pc, tip = tip, kim = kim[0], govde = kim[1], yer = yerler.pop_at(rnd.randi() % yerler.size()), istenen = ist, taban = ist * (TIP[tip].min + r(-.03, .03)), sabir = TIP[tip].sabir, hak = 3, alindi = 0})
func bak_hak(i: Dictionary) -> int: return i.hak + (2 if gel.has("test") else 0)
# saticida bir parcaya bak: ariza cikarsa fiyat duser. Donen: "" bakilamadi, "iyi", "bozuk"
func bak(i: Dictionary, t: String) -> String:
	var p: Dictionary = i.pc.p[t]
	if p.g or bak_hak(i) <= 0: return ""
	i.hak -= 1; p.g = true
	if p.b: var ind: float = TUR[t].l[p.s].f * 1.05 + 300; i.istenen = maxi(300, yuvar(i.istenen - ind * .8, 100)); i.taban = maxf(200, minf(i.istenen * .95, i.taban - ind * .8))
	return "bozuk" if p.b else "iyi"
func teklif(i: Dictionary, x: int) -> Dictionary:
	if x > para: return {s = "para", soz = "O kadar paran yok."}
	if x >= i.taban: return satin_al(i, mini(x, i.istenen))
	var o: float = x / i.taban; i.sabir -= 2 if o < .7 else 1
	if i.sabir <= 0: i.alindi = 2; return {s = "kustu", soz = "Bu fiyata olmaz, vazgeçtim. Başkasına satarım."}
	i.istenen = maxi(yuvar(i.taban * 1.01, 100), yuvar(i.istenen - (i.istenen - i.taban) * r(.25, .5), 100))
	return {s = "karsi", soz = ("Dalga mı geçiyorsun? En az %s isterim." if o < .7 else "Yok, o çok düşük. %s olur." if o < .9 else "Yaklaştın. %s ver, el sıkışalım.") % tl(i.istenen)}
func satin_al(i: Dictionary, x: int) -> Dictionary:
	para -= x; i.alindi = 1; i.pc.odenen = x; tasinan.append(i.pc); gunluk.al += x; return {s = "aldi", x = x, soz = "Anlaştık, %s. Hayırlı olsun!" % tl(x)}
func kapasite() -> int: return 3 if gel.has("araba") else 1
func vitrin_boy() -> int: return 6 if gel.has("vitrin") else 3
func birak() -> int: var n := tasinan.size(); stok.append_array(tasinan); tasinan = []; return n
# --- atolye
func test_et(pc: Dictionary) -> int:
	var n := 0
	for t in SIRA: var p = pc.p[t]; if p: n += int(p.b and not p.g); p.g = true
	return n
func sok(pc: Dictionary, t: String) -> bool:
	var p = pc.p[t]
	if not p or (t == "gpu" and p.s == 0): return false
	pc.odenen -= mini(pc.odenen, 0 if p.b else roundi(parca_deger(p) * .8)); envanter.append(p); pc.p[t] = parca("gpu", 0, true) if t == "gpu" else null; return true
func tak(pc: Dictionary, k: int) -> bool:
	if k < 0 or k >= envanter.size(): return false
	var p: Dictionary = envanter.pop_at(k); var e = pc.p[p.t]
	if e and not (p.t == "gpu" and e.s == 0): envanter.append(e)
	pc.p[p.t] = p; pc.odenen += 0 if p.b else int(p.get("odenen", parca_deger(p) * .8)); return true
func vitrine_koy(pc: Dictionary, fiyat: int) -> bool:
	if vitrin.size() >= vitrin_boy() or not tam(pc): return false
	stok.erase(pc); pc.fiyat = fiyat; vitrin.append(pc); if musteri_t > 14: musteri_t = r(6, 14)
	return true
func vitrinden_al(pc: Dictionary) -> void: vitrin.erase(pc); stok.append(pc)
# --- parcaci
func dukkan_yenile() -> void:
	dukkan = []
	for t in SIRA: for s in range(1 if t == "gpu" else 0, TUR[t].l.size()): if rnd.randf() < .85 or s < 2: dukkan.append({t = t, s = s, f = yuvar(TUR[t].l[s].f * r(.78, .96))})
func parca_al(d: Dictionary) -> bool:
	if d.f > para: return false
	para -= d.f; gunluk.parca += d.f; var p := parca(d.t, d.s, true); p.odenen = d.f; envanter.append(p); return true
func parca_fiyat(p: Dictionary) -> int: return parca_deger(p) if p.b else yuvar(parca_deger(p) * .6)
func parca_sat(k: int) -> int: var f := parca_fiyat(envanter[k]); envanter.remove_at(k); para += f; gunluk.parca -= f; return f
func gelistir(id: String) -> bool:
	for g in GELISTIRME: if g.id == id and not gel.has(id) and g.f <= para: para -= g.f; gunluk.parca += g.f; gel[id] = 1; return true
	return false
# --- musteri
func fark_eder(pc: Dictionary) -> bool: return pc.toz or pc.p.gpu.b or eksik_guc(pc)
func vitrindeki(id: int) -> Dictionary:
	for p in vitrin: if p.id == id: return p
	return {}
func musteri_getir() -> void:
	var uygun := []; var kim: Array = sec(AD)
	for pc in vitrin: for n in 4: if uyar(n, pc): uygun.append([pc, n])
	var s: Array = sec(uygun) if uygun and rnd.randf() < .86 else [null, rnd.randi() % 4]; var pc = s[0]; var but: Array = IHTIYAC[s[1]].but; var od := 0.
	if pc: od = minf(deger(pc, not fark_eder(pc)) * r(.95, 1.2) * (1. + (itibar - 3.) * .035), r(but[0], but[1]) * 1.1)
	musteri = {kim = kim[0], govde = kim[1], ih = s[1], pc = pc.id if pc else 0, odeyen = yuvar(od), sabir = 3, teklif = 0, sure = 75., hal = "yok"}
	if pc:
		if pc.fiyat > od * 1.35: musteri.hal = "pahali"
		else: musteri.hal = "pazar"; musteri.teklif = pc.fiyat if pc.fiyat <= od * .92 else yuvar(minf(pc.fiyat, od) * r(.84, .92), 100)
func musteri_soz() -> String:
	var m := musteri; var pc := vitrindeki(m.pc); var n: String = IHTIYAC[m.ih].soz
	if m.hal == "yok" or pc.is_empty(): return n + " Vitrinde bana göre bir şey göremedim."
	if m.hal == "pahali": return "%s Şu güzelmiş ama %s bana çok pahalı." % [n, tl(pc.fiyat)]
	return "%s Bunu beğendim, %s tamam, alıyorum." % [n, tl(pc.fiyat)] if m.teklif >= pc.fiyat else "%s Şuna %s versem olur mu?" % [n, tl(m.teklif)]
func musteriye_sat(x: int) -> Dictionary:
	var m := musteri; var pc := vitrindeki(m.pc)
	if pc.is_empty(): return {s = "gitti", soz = ""}
	if x <= maxi(m.teklif, m.odeyen):
		var kar: int = x - pc.odenen; para += x; vitrin.erase(pc); gunluk.sat += x; gunluk.kar += kar; gunluk.adet += 1; toplam += 1
		if calisir(pc): itibar = minf(5., itibar + .15)
		else: sikayet.append({x = yuvar(x * .5), ad = m.kim})
		m.hal = "aldi"; return {s = "satti", x = x, kar = kar, soz = "Teşekkürler, hayırlı işler!"}
	m.sabir -= 1
	if m.sabir <= 0 or x > m.odeyen * 1.4: m.hal = "gitti"; return {s = "gitti", soz = "Kusura bakma, bütçemi aşıyor. Kolay gelsin."}
	m.teklif = mini(m.odeyen, yuvar(m.teklif + (m.odeyen - m.teklif) * r(.45, .8), 100)); return {s = "karsi", soz = "O fazla. %s son teklifim olsun." % tl(m.teklif)}
func musteri_gonder() -> void: musteri = {}; musteri_t = r(16, 32) * (.62 if gel.has("tabela") else 1.) * (1.35 - itibar * .1)
# sn: gercek saniye (30 sn = 1 saat, gun 6 dakika). Donen olay: musteri | kacti | aksam | ""
func ilerle(sn: float) -> String:
	var e := saat; saat = minf(saat + sn / 30., 23.5); var o := ""
	if musteri:
		if musteri.hal != "aldi" and musteri.hal != "gitti": musteri.sure -= sn; if musteri.sure <= 0: musteri_gonder(); o = "kacti"
	elif vitrin and saat < 20.5: musteri_t -= sn; if musteri_t <= 0: musteri_getir(); o = "musteri"
	if e < 21. and saat >= 21.: o = "aksam"
	return o
func gun_bitir() -> Dictionary:
	var oz := gunluk.duplicate(); oz.gun = gun; oz.kira = KIRA; oz.sikayet = sikayet; para -= KIRA
	for s in sikayet: para -= s.x; itibar = maxf(1., itibar - .7)
	sikayet = []; birak(); oz.para = para; gunluk = bos_gun(); musteri = {}; musteri_t = 8.; gun += 1; saat = 9.; ilan_yenile(); dukkan_yenile()
	bitti = para < 0 and not stok and not vitrin or para < -6000; oz.bitti = bitti; return oz
func hedef_tuttu() -> bool:
	if not kazandi and para >= HEDEF: kazandi = true; return true
	return false
