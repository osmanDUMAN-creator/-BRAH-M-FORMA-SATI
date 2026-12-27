# İkinci El PC

Bilgisayar al, onar, sat. Koca bir şehirde geçen 3B masaüstü oyunu (Windows, Godot 4.6).

## Oynamak için
1. `IkinciElPC.zip` dosyasını indir, sağ tıkla, **Tümünü ayıkla** de.
2. `IkinciElPC.exe` dosyasına çift tıkla. Kurulum yok.
3. Windows mavi bir uyarı gösterirse **Ek bilgi**, sonra **Yine de çalıştır** de. Uyarının sebebi dosyanın imzasız olması.

| Tuş | İş |
|---|---|
| W A S D | Yürü |
| Fare | Etrafa bak |
| Shift | Koş |
| Boşluk | Zıpla |
| E ya da sol tık | Konuş, kullan |
| T | Telefon (ilanlar, taksi) |
| M | Büyük harita |
| V | Arkadan görünüm |
| Esc | Menü, ayarlar |
| F11 | Tam ekran / pencere |

Kasarsa: Esc, Ayarlar, Grafik: Düşük. Oyun kasmayı fark ederse kaliteyi kendisi de düşürür.

## Klasörler
- `oyun/`: Godot projesi. Godot 4.6 ile `project.godot` dosyasını aç.
- `oyun/kod/`: oyun kodları (`mantik.gd` ekonomi, `sehir.gd` şehir, `trafik.gd` arabalar ve yayalar, `oyun.gd` hepsini bağlar).
- `oyun/golge/`: gölgelendiriciler (PBR, kabartma, su, gökyüzü).
- Yeni .exe üretmek için: Godot'ta Proje, Dışa Aktar, Windows. Hazır .exe 100 MB sınırını aştığı için depoda yok.
- `blender/`: şehri, modelleri, dokuları ve sesleri üreten Python betikleri. `sehir.py` şehri baştan kurar.
- `oyun/arac/`: deneme araçları, oyuna girmez.

## Kaynaklar
Model ve dokuların bir kısmı [Poly Haven](https://polyhaven.com) (CC0), insanlar [MakeHuman](https://www.makehumancommunity.org) (CC0) kökenli. Yazı tipi Barlow (SIL OFL). Gerisi betiklerle üretildi.
