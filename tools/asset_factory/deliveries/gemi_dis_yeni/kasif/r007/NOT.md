# Kaşif r007 — yeniden biçimlenmiş keşif gemisi (K73: Mehmet/Lead onayı 2026-11-30)
Dal: claude/af-kasif-oyun (origin/main'den). PR yok. Kokpit (cockpit_kasif) ve js/ dokunulmadı.
## Dosyalar
- models/glb/ship_kasif.glb (STD kademesi: base1024/normal1024/ORM512/emissive256 = 12,3 MB GPU), models/glb/index.json "ship_kasif". Khronos 0 hata (2 uyarı: MESH_PRIMITIVE_GENERATED_TANGENT_SPACE). 1 malzeme, 2 draw call; LOD0 13 613 tri, LOD1 4 083. ANCH_ENG×4 (2×2 kapsül nozulları), NAV×3, MUZ×2. Burun +Z, uzunluk 1.0.
- _m: ayrı 1024 varyantı üretilmedi; STD zaten 1024-sınıfı (12,3 MB; eski 4×1024 _m'den hafif: 21,3 MB). Mobil için aynı dosya.
- Kaynak: families/ship/kasif_loft.py, specs/ship/kasif_r007.json, library/materials/kas_{blue,grey,dark}.json. Görünümler + ingame_kasif_vs_sahin.png bu klasörde.
## Ne yapıldı (pilot_r006 notundaki dört madde)
- Gövde: 16 kenarlı süperelips loft kesitleri (r006 kutumsu kütle gitti), burun sivrilmesi (9 bölümlü, uç 0,06 m), balon yerine gövdeye oturan çok panelli cam kanopi (kasa+cam kasadan düşük, enine kemerler, omurga), süpürmeli ince kanat, 2×2 motor kapsülü (beyaz koni kaportalı), sırtta çanak anten + kapak kubbesi + hizmet bölmesi + 2 silah, camgöbeği ışık şeritleri.
- Şahin r005 gerçekçilik ilkeleri: hi-poly kabartma yeniden pişirildi (panel 1,0 m, relief 1,8–5,5 cm), ölçek ipuçları (pencere sırası, bakım kapakları+tutamak, korkuluk, giriş kapağı+basamak, iniş ayakları), alt ısı kalkanı plakaları, kablo kanalı.
- Ölçülen: UV doluluğu %73,3 (hedef ≥%70 ✓), texel medyan 109 px/m (hedef ≥64 ✓; p05 44,6). ORM ort. ≈0,9/0,87/0,02 (metal 0, pürüzlülük ≥0,72 kuralı).
## Oyun içi (Kaşif üstte, Şahin r005 altta; hangar, 3 açı): ingame_kasif_vs_sahin.png
Not: bu test origin/main'de js/glb.js'te Kaşif için yaw 0 istisnası olduğundan __glbShipYaw=π ile yapıldı (lead dalında istisna kaldırıldı; yeni model burun +Z, diğerleri gibi).
Farklar: Kaşif daha uzun/ince ve gümüş-gri okunuyor, mavi motor alevleri ve 2×2 kapsül ayırt edici; Şahin daha ağır/beyaz seramik, kırmızı kimlik. İkisi aynı ailede ama silüet olarak ayrı (çatal çift motor ↔ jet gövde + 4 motor).
## (a–g) kendi puanım: 3,5 / 3,5 / 3,5 / 3,5 / 3,5 / 4 / 3,5 = 24,5 / 35 (Şahin r005 = 26)
## DÜRÜST kalan zayıf yanlar
1. Gövde panel renk dağılımı "dijital kamuflaj" gibi blok blok (kas_grey/dark hash yamaları): yapısal şerit/bant mantığına çevrilmeli.
2. Kanat düz-ince plaka; kök kaportası ve kanat altı ayrıntısı az (r005 radyatörü kadar zengin değil).
3. Motor kapsülleri baskın uzun silindirler; koni kaporta ve kafes ayrıntısı oyun mesafesinde okunmuyor.
4. Kanopi camı koyu; oyun içinde orijinal Kaşif çizimindeki açık çerçeveli cam hissi yok.
5. Oyundaki eski Kaşif çizimine göre gövde daha keskin/jet gibi; yuvarlaklık (orijinal "yuvarlak gövde") azaldı — beğenilmeyebilir.
