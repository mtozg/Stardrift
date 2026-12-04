# Lider B "Kenet" — üretim (r007, STD tier)
Çift gövdeli katamaran; köprü + komuta kapsülü, önde kıskaç kolları + kırmızı pençeler, dış motor kapsülleri, radyatör yüzgeçleri; düşman palet ailesi (koyu gunmetal + kırmızı vurgu). 120 m, Boolean-UNION çekirdek (~9,6k kaynak tri), hi-poly oluk bake'i, 4 nozul + muzzle/nav soketleri.
- `ship_lider_b_std.glb` — 0,67 MB; doku base1024/normal1024/ORM512/emissive256 (~12,3 MB GPU, ≤40 MB bütçe içinde).
- Görünümler: `ust.png`, `yan.png`, `on.png`, `ucceyrek.png`, `siluet_{ust,yan,on}.png`. Konsept karşılaştırma: `../lider_konsept/konsept_B.png`.
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json`, `render_views.py`.

## r006 → r007 (aşınma/malzeme rolü, okunur pencere, koyu alan kırma)
- **Malzeme rolleri / eskitme (renk bölgeleri):** mat boya (pal_dus_a/b), motor çevresinde is/kurum, alt yüzde yağ-kir şeritleri (yuk_soot), alt-orta gövdede oksidasyon lekeleri (pir_rust), seyrek boya kırığı (çıplak çelik pir_titan). Kenar parlaması/aşınma: hi-poly bake'te kenar ışığı 1,1, kenar metali 0,6, boşluk (kir) koyulaştırma 0,4; metal üst sınırı 0,30, pürüz alt sınırı 0,55 (boyalı yüz mat, kenarlar parlak).
- **Pencereler:** 0,3×0,75×1,35 m, koyu çerçeveli emissive; radyatörün kapattığı bölge yerine önünde/arkasında konumlandı → yan görünüşte pembe ışık sıraları uzaktan okunuyor.
- **Radyatör:** düz parlak kırmızı levha kaldırıldı; çelik panel + ince kırmızı şeritler.
- **Koyu alanlar:** gövde yanlarında hi-poly panel dikişleri (dikey + boyuna), köprü yüzlerinde dikişler; AO kaldırma 0,85. Köprü altı hâlâ koyu (AO gölgesi).
- **Silüet (konsept B):** değişmedi (H katamaran, kıskaç, dış motorlar).
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json` (dahili rev 13; teslim adı r007). GLB 0,96 MB STD.

## (a–g) puanı (kendi puanım, 35 üzerinden)
| | r005 | r006 | r007 |
|---|---|---|---|
| a geometrik derinlik | 2 | 3 | 3,5 |
| b hiyerarşi | 3 | 3,5 | 3,5 |
| c ölçek ipuçları | 1 | 3,5 | 4 |
| d malzeme rolleri | 2 | 3 | 4 |
| e fonksiyonel mühendislik | 3 | 4 | 4 |
| f sınırlı palet | 4 | 4 | 4 |
| g kamerada okunur detay | 3 | 3 | 3,5 |
| **Toplam** | 18 | 24 | **26,5** |
Kurt 27, Yağmacı 25,5.

## Dürüst eksikler
- "Oyuncak" izlenimi azaldı ama tamamen gitmedi: gövde ana yüzeyleri hâlâ büyük ve sade; eskitme doku/renk seviyesinde, geometrik hasar (çukur, kopuk plaka) yok.
- Köprü altı ve gövde arası geniş koyu alan duruyor.
- Plaka/levha kalıbı yok; ayrıca ayrı büyük parça + üstüne ayrıntı yığınca temizlik adımı yüzleri siliyor (bkz. r006 notu).
- Oyun içi kare yok; `models/glb`'ye girmedi.
