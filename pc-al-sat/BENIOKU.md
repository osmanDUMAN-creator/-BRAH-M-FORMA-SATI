# İkinci El PC

Şehirde geçen 3D bilgisayar alım satım oyunu. `oyun.html` dosyasını Chrome veya Edge ile aç, kurulum ve internet gerekmez.

## Nasıl oynanır

1. **T** ile telefonu aç, bir ilan seç. Sarı ok seni satıcıya götürür.
2. Satıcının yanında **E**'ye bas. Kasadaki parçalara tıkla, bozuk olanı bul. Fiyat düşer, sonra teklif ver.
3. Bilgisayarı dükkânına taşı. Çalışma masasında **E**: test et, tozunu al, bozuk parçayı değiştir.
4. Sağlam parçayı şehrin batısındaki Nuri Usta satar.
5. Fiyat yaz, vitrine koy. Müşteri gelince zil çalar, yanına gidip **E** ile pazarlık et.
6. Her akşam 600 TL kira ödenir. 100.000 TL biriktirince dükkân senin olur.

| Tuş | İş |
|---|---|
| W A S D veya oklar | Yürü |
| E veya boşluk | Konuş, kullan |
| T | Telefon |
| Fareyi basılı tutup sürükle | Etrafa bak |
| Esc | Pencereyi kapat |

Arduino Nano joystick'i de çalışır (`nano-joystick` klasöründeki kodla): menüden "Joystick'i bağla".

Oyun kendini kaydeder. Bilgisayar zorlanırsa grafik kalitesi kendiliğinden düşer; sağ alttaki **Grafik** düğmesiyle elle de seçilir.

## Kaynak

`kaynak/` klasöründe `npm install && npm run build` komutu `oyun.html` dosyasını yeniden üretir.
Modeller ve dokular `kaynak/blender/` içindeki betiklerle hazırlandı (Blender 5, `bpy`).

Modeller ve dokular: Poly Haven (CC0). İnsanlar: MakeHuman / MPFB sistem varlıkları (CC0). Yazı tipi: Barlow (OFL). 3D motoru: three.js (MIT).
Oyundaki bütün marka ve ürün adları uydurmadır.
