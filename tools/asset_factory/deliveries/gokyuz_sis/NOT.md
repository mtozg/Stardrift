# Gökyüzü + sis üretimi (AF) — oyun koduna / models'a dokunulmadı

Üretici: `gen_sky_fog.py` (+`noise_lib.py`), karşılaştırma: `compare.py`. Çıktılar `out/`.

## Panorama (seamless eşdikdörtgen)
- `sky_hd_4096.webp` (4096x2048, 233 KB, masaüstü) ve `sky_std_2048.webp` (2048x1024, ≈63 KB, mobil). Önceki: env_sky 4096x2128.
- Yeni: belirgin toz şeritli galaktik bant, kırmızı/mavi emisyon bölgeleri, yıldızlar küre-düzgün dağılımlı (kutuplarda sıkışma yok) ve 4096'da ≈0,09°/px aynı çözünürlük ama bant içinde keskin yapı var (eskisi yumuşaktı). Yıldız Points katmanları panoramadan örneklendiği için yıldız sayısı eskisine yakın tutuldu.
- Renk: oyunun mevcut `sky` çarpanıyla (sistem tint) çalışsın diye nötr-mavi; sistem başına ayrı panorama üretilmedi (kod değişikliği gerekir) — öneri olarak duruyor.

## Sis sprite'ları (512x512, siyah zemin, additive)
6 palet: `sis_00_mavi_gri`, `01_kehribar`, `02_gul_mor`, `03_zumrut` (Zümrüt Sis), `04_kizil` (Kızıl Geçit), `05_buz_cam` (Buzul Halka). Her biri 4–6 KB WebP, kenarları sıfıra iner. Mevcut a3_fog0..2 (mavi-gri, kehribar, gül) yerine/yanına konur. Eski üç sprite eski haliyle daha yoğun/dumanlı; yenisi daha ince, telli (lifli) — ikisi yan yana `once_sonra_sis.png` (üst sıra eski, altı yeni).

## Hacimli sis önerisi (üretilmedi)
Her sis kümesi için 3 kart katmanı (farklı sprite, z aralığı ±%15, yavaş ters dönüş) + kameraya yaklaşınca fade; ≤6 saydam katman ve her biri ekranın ≤%40'ı. Kod değişikliği gerektirir, onay bekler.

## GPU bütçesi (RGBA8 + mip ×1,333)
| Parça | MB |
|---|---|
| Panorama mobil 2048x1024 | 11,2 |
| Panorama masaüstü 4096x2048 | 44,7 (eski 4096x2128: 46) |
| Sis sprite 512² (adet başı) | 1,4 |
| Mobil toplam (panorama + 3 sis) | ≈15,4 (6 sis: ≈19,6) |

## Sınırlar
Oyun içi kare yok (yerel sunucu izni verilmedi); `once_sonra_gokyuzu_{a,b,c}.png` panoramadan 80° pencere kesitidir (oyun kamerasına yakın), `once_sonra_panorama_tam.png` tüm harita. Yeni panorama eskiden biraz daha parlak/gri; oyundaki çarpanlarla ince ayar gerekebilir.
