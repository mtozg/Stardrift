# Cevher denetimi (üretim yok) — AF
Koddan ve assets/img'den; oyun içi kare alınamadı. `mevcut_cevher_cizimleri.png` = orep_*, orei_*, fx2_ore* çizimleri.
## Mevcut
- Düşen/toplanan cevher parçası: `oreVis(type)` → önce `ORP[type]` (orep_<tür>.webp 160x160 çizimli sprite, boyut 4,2–6,5 birim), yoksa `oreTex[...]` (fx2_ore0-2.webp 128x170 / orei_*.webp 128x128), yoksa kodla üretilmiş Icosahedron(1,1) kaya şablonu (`tmpl`, oreChunkMat). Üstüne parlama sprite'ı (glow, ORE[type].hex). Ömür 90 sn, hız 8–22.
- `?glb=1` ile `window.__glb.pick(m, type, 3.4)` GLB cevher parçası (3,4 birim boyutlu) — ast_* modelleri kullanılıyor, cevhere özel GLB yok.
## Değerlendirme
Cevher parçaları küçük (4–6 m) ve kısa ömürlü; sprite yaklaşımı mantıklı. Zayıf: 160 px çizimler yakında yumuşak; tür kimliği (kristal kırmızı sivri, buz sarkıtlı, demir köşeli) çoğunlukla renk/parlama ile ayrılıyor; GLB karşılığı yok.
## Mobil sınırlar
Ekranda eşzamanlı ≤ 40 cevher; sprite 256² ≤ 0,35 MB/tür; GLB varsa ≤ 300 üçgen/parça, 128² doku, tek InstancedMesh.
## Önerilen hat (onay bekler)
1. Tür başına tek **küçük GLB cevher parçası** (≤ 300 üçgen, 128–256² albedo+emissive atlas): demir = köşeli külçe, kristal = sivri küme, buz = sarkıtlı top, titan = metal çubuk/külçe, hurda = kıvrık plaka; hepsi aynı boyutta (3,4 birim) ve ortak glow sprite'la.
2. Kaya (asteroit) ile aynı malzeme dili (renk tablosu) ki "bu kayadan bu cevher çıktı" okunsun.
3. Toplama animasyonu için mevcut mantık; ek geometri yok.
4. Doğrulama: Khronos + oyun içi kare.
