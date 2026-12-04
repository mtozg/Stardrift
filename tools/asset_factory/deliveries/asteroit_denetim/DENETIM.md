# Asteroit (kaya) denetimi (üretim yok) — AF
Koddan ve assets/img/models/glb'den; oyun içi kare alınamadı (sunucu izni reddedildi). `mevcut_kaya_cizimleri.png` = ore3_* çizimleri (türlerin ilk varyantı).
## Mevcut
- Hedef sayı AST_TARGET = 230 kaya; 5 tür: demir, kristal, buz, titan, hurda. Her tür için varsayılan görünüm **ore3_<tür>_<1-3>.webp (640x640, 53–82 KB) billboard Sprite** (alphaTest 0,35, depthWrite açık); çizim yüklenmeden/listede yoksa kodla üretilmiş mesh: Icosahedron(1,2) gürültülü kaya (8 şablon), facet/ice şablonları, kristal kümesi (Octahedron/Lathe, 16–22 parça), buz sarkıtları, hurda kutu/boru.
- GLB kayalar: models/glb/ast_{demir,kristal,buz,titan,hurda}.glb (94–141 KB) ve index.json'da 10 ast_* satırı; yalnız `?glb=1` modunda (G.pick) kullanılıyor; `G.kapali` ile kapatılabilir.
- Kayanın canı r²·0,16; birim = r/6.
## Değerlendirme
Sprite billboard 230 adet için çok ucuz ama dönen kayada hacim/ışık tutarlılığı yok (her açıdan aynı resim), yakında "kağıt" gibi okunur; GLB kayalar doğru yön ama düşük üçgenli ve tek tür başına tek model (çeşit az).
## Mobil sınırlar
Kaya başına ≤ 2 bin üçgen (yakın), uzakta sprite; aktif ≤ 230 kaya → ≤ 40 bin üçgen; doku: tür başına tek atlas 512² (0,35 MB) ×5; GLB başına ≤ 150 KB; instancing ile tür başına tek drawcall hedefi.
## Önerilen hat (onay bekler)
1. Tür başına 3 farklı kaya modeli (Asset Factory: sert yüzey değil, organik: Blender displace + bake) → STD GLB ≤ 120 KB, ORM+albedo 512².
2. LOD: yakın GLB (≤ 2 bin üçgen), orta düşük poligon (500), uzak sprite (mevcut ore3 çizimi).
3. Instancing (InstancedMesh) tür/varyant başına; hasar/parçalanma için mevcut mantık korunur.
4. Kristal ve buz için emissive/yarı saydam ayrı materyal; hurda için "enkaz" hard-surface (mevcut Kaşif/NPC dili).
5. Test: Khronos + oyun içi kare + FPS (swiftshader değil, gerçek cihaz).
