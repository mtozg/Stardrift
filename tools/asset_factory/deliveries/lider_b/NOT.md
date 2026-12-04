# Lider B "Kenet" — üretim (r002, STD tier)
Çift gövdeli katamaran; köprü + komuta kapsülü, önde kıskaç kolları + kırmızı pençeler, dış motor kapsülleri, radyatör yüzgeçleri; düşman palet ailesi (koyu gunmetal + kırmızı vurgu). 120 m, Boolean-UNION çekirdek (~9,6k kaynak tri), hi-poly oluk bake'i, 4 nozul + muzzle/nav soketleri.
- `ship_lider_b_std.glb` — 0,67 MB; doku base1024/normal1024/ORM512/emissive256 (~12,3 MB GPU, ≤40 MB bütçe içinde).
- Görünümler: `ust.png`, `yan.png`, `on.png`, `ucceyrek.png`, `siluet_{ust,yan,on}.png`. Konsept karşılaştırma: `../lider_konsept/konsept_B.png`.
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json`, `render_views.py`.

## Bilinen eksikler (dürüst)
1. Gövde üst plakalarında koyu/siyah yamalar var (oluk Boolean'ı plaka üstünde hang malzemesi açıyor) — r003'te düzeltilmeli.
2. Köprü konseptten (4,6) geniş (7,0): iki gövdeyle tek yüzey olması için; silüet hafif değişti.
3. Kanopi/emissive pembe-parlak; palet ayarı gerek.
4. Önce/sonra: "önce" olarak konsept (kütle modeli) var; oyunda mevcut lider modeli karşılaştırması yok. Oyun içi frame yok. `models/glb`'ye girmedi.
