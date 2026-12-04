# Lider B "Kenet" — üretim (r005, STD tier)
Çift gövdeli katamaran; köprü + komuta kapsülü, önde kıskaç kolları + kırmızı pençeler, dış motor kapsülleri, radyatör yüzgeçleri; düşman palet ailesi (koyu gunmetal + kırmızı vurgu). 120 m, Boolean-UNION çekirdek (~9,6k kaynak tri), hi-poly oluk bake'i, 4 nozul + muzzle/nav soketleri.
- `ship_lider_b_std.glb` — 0,67 MB; doku base1024/normal1024/ORM512/emissive256 (~12,3 MB GPU, ≤40 MB bütçe içinde).
- Görünümler: `ust.png`, `yan.png`, `on.png`, `ucceyrek.png`, `siluet_{ust,yan,on}.png`. Konsept karşılaştırma: `../lider_konsept/konsept_B.png`.
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json`, `render_views.py`.

## r002 → r005 düzeltmeleri
- Üst plakalardaki koyu yamalar giderildi: neden plakaların Boolean UNION'ıydı; artık ayrı parça (hi-poly'de de aynı).
- Köprü konseptteki 4,6 genişliğe döndü; gövdelere 1,3 genişlikte bağlantı kirişleriyle bağlanıyor.
- Kanopi gri çelik, parlak emissive yalnız ince köprü cam şeridinde.
- Önce/sonra: `once_sonra_<görünüm>.png` (r002 | r005); r002 dosyaları `r002/` altında.

## Kalan
Oyundaki mevcut liderle karşılaştırma ve oyun içi kare yok. `models/glb`'ye girmedi.
