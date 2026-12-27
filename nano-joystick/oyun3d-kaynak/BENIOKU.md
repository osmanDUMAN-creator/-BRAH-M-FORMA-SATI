# Fener Adası kaynak kodu
`npm install && npm run build` komutu `../oyun3d.html` dosyasını üretir (tek dosya, internetsiz çalışır).

- `dunya.js`: arazi (PBR katmanlar + displacement), deniz, bitkiler
- `atmosfer.js`: atmosferik saçılma, gökyüzü, sis, ortam ışığı
- `malzeme.js`: PBR malzemeler, normal map, yaprak ışık geçirgenliği
- `isleme.js`: ambient occlusion (GTAO), bloom, ışık huzmeleri, ACES
- `main.js`: oynanış, gölge haritası, gün döngüsü, kalite ayarı
- `kontrol.js`: joystick (Web Serial), klavye, dokunmatik
- `blender/`: `indir.py` taramaları indirir, `kaya.py` yüksek detaylı modeli sadeleştirip normal/AO map pişirir, `kart.py` dal ve yaprak kartlarını üretir, `paket.py` hepsini `varlik/` klasörüne sıkıştırır

Taranmış modeller ve dokular: Poly Haven (polyhaven.com), CC0 lisanslı. Yazı tipi: Baloo 2, OFL.
