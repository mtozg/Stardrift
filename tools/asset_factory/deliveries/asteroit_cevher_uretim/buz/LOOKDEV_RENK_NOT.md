# Buz cevheri: onaylı lookdev renk/parlaklık referansı ve oyun-içi fark testi
Kaynak dosya: buz/ast_buz.glb (= claude/af-cevher-renk-toplu f63e39c = toplu-pr-hazir). Hiçbir dosya değiştirilmedi; models'e yazılmadı.

## 1) Onaylı lookdev değerleri (ölçüm)
Malzeme: tek MAT_ast_buz; emissiveFactor [1,1,1] + emissiveTexture (sd_ast_emit 256², ort. 0,1/255, maks 90 → pratikte sıfıra yakın), occlusionTexture+metallicRoughnessTexture = sd_ast_orm (256²), baseColorTexture = sd_ast_base (1024², sRGB). Normal haritası YOK. metallic/roughnessFactor yok (=1; doku kanalları belirler).
PICK_buz karosu (UV 0,753–1,003 × 0,003–0,251), base sRGB (0-255): ort. [38, 69, 97]; medyan [32, 59, 85]; p10 [0,0,0]; p90 [88, 153, 214]. (main'deki eski: ort. [74, 86, 97]; yani cevher artık daha doygun mavi, daha az beyaz.)
Tüm atlas base ort. [70, 83, 95] (asteroit karoları dahil; main'de [72, 84, 96] → bu yüzden "atlas ortalaması neredeyse aynı" doğru: fark yalnız PICK karosunda).
ORM (R=AO, G=roughness, B=metal): PICK ve atlas ort. [254, 203, 12] → roughness ≈ 0,80, metalik ≈ 0,05, AO ≈ 1.
Lookdev render (aynı kadraj, 11 m, Standard görünüm): PICK piksel ort. [43, 70, 102]; asteroit gövdesi ort. [91, 105, 119]. Görüntüler: deliveries/asteroit_cevher_uretim/buz/once_sonra_yakin_11m.png (sağ).

## 2) Oyun-içi farkın olası nedeni (js/glb.js kayaMat, main)
Her ast_* modelinde şu ezme uygulanıyor: metalness=0,02; metalnessMap=null; roughness=1 (ORM'in 0,80'i yerine); envMapIntensity=1,2; emissiveMap=null ve emissive.setHex(0x0d0f14), emissiveIntensity=1.
- r128'de setHex renk uzayı dönüşümü yapmaz: emissive ≈ (0,05; 0,06; 0,08) LİNEER eklenir ≈ sRGB ~(63-79)/255 düzeyinde sabit bir ışıma. Buz PICK'in doku değerleri bunun altında/yakınında (ort. [38,69,97]) olduğundan koyu mavi ton ışımayla yıkanır, kontrast ve doygunluk düşer: lookdev'deki koyu doygun mavi yerine soluk gri-mavi görünmesi beklenir.
- roughness 1 (lookdev 0,80) hafif daha mat/düz.
Bunlar oyun tarafı (kayaMat) ayarı; atlas değil. (Kesin teşhis oyun içi ölçümle doğrulanmalı; benim tarafımda oyun kareleri yok.)

## 3) Atlas mı render mı — ayırt eden test önerisi
T1 (oyunda, hızlı): konsolda PICK buz örneğinin malzemesine m.emissive.setHex(0x000000); m.roughness=0.8 yap; ekran görüntüsünü al. Renk lookdev'e (≈[43,70,102]) yaklaşırsa neden kayaMat; değişmezse atlas/ışık.
T2 (kontrollü): düz renkli test GLB (aynı UV, tüm PICK karosu base sRGB [38,69,97], ORM [255,204,13]) → oyunda 11 m'de piksel oku. Beklenen: lookdev ≈[43,70,102]. Fark = oyun ışığı+kayaMat'ın toplamı; T1 ile ayrıştırılır.
T3 (aynı sahne, iki malzeme): Three r128'de aynı GLB'yi, aynı ışıkla iki küp/örnek olarak (orijinal glTF malzemesi vs kayaMat uygulanmış) yan yana render et; piksel farkı kayaMat etkisini izole eder. Gerekirse atlas tarafı için emissive'siz, roughness 0,8 düzeyli bir kayaMat varyantını Lead denesin.
Not: tek bu test setiyle "atlas mı render mı" ayrımı yapılabilir: T1/T3 farkı kapatıyorsa render (kayaMat); kapatmıyorsa atlas (PICK karosu/UV).
