# Lider B "Kenet" — üretim (r006, STD tier)
Çift gövdeli katamaran; köprü + komuta kapsülü, önde kıskaç kolları + kırmızı pençeler, dış motor kapsülleri, radyatör yüzgeçleri; düşman palet ailesi (koyu gunmetal + kırmızı vurgu). 120 m, Boolean-UNION çekirdek (~9,6k kaynak tri), hi-poly oluk bake'i, 4 nozul + muzzle/nav soketleri.
- `ship_lider_b_std.glb` — 0,67 MB; doku base1024/normal1024/ORM512/emissive256 (~12,3 MB GPU, ≤40 MB bütçe içinde).
- Görünümler: `ust.png`, `yan.png`, `on.png`, `ucceyrek.png`, `siluet_{ust,yan,on}.png`. Konsept karşılaştırma: `../lider_konsept/konsept_B.png`.
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json`, `render_views.py`.

## r005 → r006 (referans gerçekçilik seviyesine çıkarma)
Eklenenler (hepsi gerçek geometri, ~16k kaynak tri): gövde yan pencere sıraları (kaburga boşluklu), bakım kapakları + tutamak, sırt kapakları, korkuluk (direk+bar), köprü havalandırma panjuru + bakım kapağı + çanak/anten, komuta kapsülü kapı + basamaklar, radyatör kaburgaları + soğutucu hatlar, yakıt hattı + kelepçeler, ana nozul kaburgaları, kıskaç hidroliği (silindir+piston), köprü üstü iki savunma tareti, seyir ışıkları. Plakalar (düz levha) kaldırıldı; kapak/korkuluk doğrudan gövde sırtında.
Teknik bulgu: ayrı plaka + üstüne çok parça olduğunda `cull_hidden_exterior` plaka üstünü siliyordu (siyah görünüm, r006–r010 denemeleri); plaka kaldırılınca çözüldü.

## (a–g) gerçekçilik puanı (7 ölçüt × 5 = 35; kendi puanım)
| | r005 | r006 |
|---|---|---|
| a geometrik derinlik | 2 | 3 |
| b hiyerarşi | 3 | 3,5 |
| c ölçek ipuçları | 1 | 3,5 |
| d malzeme rolleri | 2 | 3 |
| e fonksiyonel mühendislik | 3 | 4 |
| f sınırlı palet | 4 | 4 |
| g kamerada okunur detay | 3 | 3 |
| **Toplam** | **18** | **24** |
Karşılaştırma: Kurt 27, Yağmacı 25,5 → lider hâlâ biraz altında.

## Dürüst eksikler
- Pencereler STD dokuda/ölçekte (yaklaşık 0,4 m) uzaktan okunmuyor; yakın planda var.
- Gövde ana yüzeyleri hâlâ sade (panel derinliği yalnız normal haritasında); alt/yan yüzlerde bazı geniş koyu alanlar var.
- Oyun içi kare yok; `models/glb`'ye girmedi.
