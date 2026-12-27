extends SceneTree
func _init() -> void:
	var kaz := 0; var bat := 0; var gt := 0; var hata := 0
	for t in 200:
		var o := Mantik.new(t)
		while o.gun < 40 and not o.bitti and not o.kazandi:
			for i in o.ilan.duplicate():
				if i.alindi or o.tasinan.size() >= o.kapasite(): continue
				for p in Mantik.SIRA: o.bak(i, p)
				if i.istenen > o.para * .8 or i.istenen > Mantik.deger(i.pc, false, true) * .95: continue
				var c := o.teklif(i, Mantik.yuvar(i.istenen * .88, 100)); if c.s == "karsi": c = o.teklif(i, i.istenen)
				o.birak()
			for pc in o.stok.duplicate():
				pc.toz = false; o.test_et(pc)
				for k in Mantik.SIRA:
					if pc.p[k] and pc.p[k].b:
						for d in o.dukkan: if d.t == k and d.s == pc.p[k].s and d.f < o.para: o.parca_al(d); o.tak(pc, o.envanter.size() - 1); o.parca_sat(o.envanter.size() - 1); break
				if Mantik.calisir(pc): o.vitrine_koy(pc, Mantik.yuvar(Mantik.deger(pc) * 1.02, 100))
			var gun := o.gun
			while o.saat < 21.:
				if o.ilerle(1.) == "musteri":
					if o.musteri.hal == "pazar": var s := o.musteriye_sat(o.vitrindeki(o.musteri.pc).fiyat); if s.s == "karsi": o.musteriye_sat(o.musteri.teklif)
					o.musteri_gonder()
			o.hedef_tuttu(); var k = Mantik.new(1); if not k.yukle(o.kaydet()) or k.para != o.para or k.stok.size() != o.stok.size(): hata += 1
			o.gun_bitir()
		if o.kazandi: kaz += 1; gt += o.gun
		if o.bitti: bat += 1
	print("kazanan ", kaz, " batan ", bat, " ort gun ", gt / maxf(kaz, 1), " kayit hatasi ", hata, " ", Mantik.tl(1234567)); quit()
