# Gezegen ve aylar denetimi (üretim yok) — AF
Bu denetim koddan (js/game.js) ve assets/img dosyalarından yapıldı. **Oyun içi ekran görüntüsü alınamadı:** yerel http sunucusu başlatmak bu oturumda izin denetimince reddedildi, aşmadım. `mevcut_haritalar.png` yalnızca oyunun kullandığı doku dosyalarının dökümüdür (küre üzerine sarılmış hali değil).

## 1. Mevcut durum (kodda)
| Cisim | Yarıçap | Nasıl çiziliyor | Doku |
|---|---|---|---|
| Veyra / sistem gezegeni (PLANET) | 800 | SphereGeometry 64x48 (~6 bin üçgen) + bulut küresi (1,012x) + atmosfer kabuğu (48x32, additive shader) | sistem başına `pmap_0..3.webp` 2048x1024 düz harita; sys1 ve sys3'te ayrıca emissive `*_glow.webp` 1024x512; bulut `alphaMap` |
| Orrin (GIANT) | 2400 | 64x48 küre + atmosfer + halka (RingGeometry, 512x8 canvas dokusu) | `env_giant.webp` 2048x1024 (açılışta kodla üretilen 256x128 gürültü dokusunun yerine geçer) |
| Lira (MOON) | 160 | 40x30 küre, Veyra çevresinde 2300 m yörünge | `env_moon.webp` 1024x512 (yedek: 256x128 gürültü) |
| Marzan (PLANET2) | 520 | 64x48 küre + atmosfer | `pmap_mars.webp` 2048x1024, eğik eksen |
| Buzay (PLANET3) | 380 | 64x48 küre + atmosfer | `pmap_buzay.webp` 1024x512 |
Hepsi MeshStandardMaterial; normal/roughness/ORM haritası yok (roughness 0,95 sabit), gece ışığı yalnız 2 haritada, bulut yalnız Veyra'da, halka düz 2B şerit. Gezegenler tek GPU dokusu + prosedürel atmosfer shader'ıyla çiziliyor; asıl sınır doku çözünürlüğü: Orrin 4800 m çapında ama 2048 genişlikte harita → yakın geçişte ~2,3 m/texel (bulanık); Veyra 1600 m çap, 2048 genişlik ≈ 2,5 m/texel.

## 2. Yöntem (mevcut hat)
Düz (equirectangular) harita çizimi → küreye sarma. Kutuplarda sıkışma/dikiş riski var (2:1 harita, kutup kapakları). Harita çizimleri dışarıdan üretilmiş görsel dosyalar; bu repoda onları üreten bir Asset Factory hattı yok.

## 3. Mobil sınırlar (hesap, ölçüm değil)
- Doku GPU belleği (RGBA8, mip dahil ×1,333): 2048x1024 harita ≈ 11,2 MB; 1024x512 ≈ 2,8 MB. Bir sistemde: Veyra haritası 11,2 + bulut alphaMap (boyut ayrı) + Orrin 11,2 + Lira (1024x512) 2,8 + Marzan 11,2 + Buzay 2,8 ≈ **40 MB** yalnız gezegen/ay; glow haritaları +2,8 MB (sys1/sys3). Sistem başına tembel yükleme var (pmap_N yalnız o sisteme girince), bu bütçeyi sınırlıyor.
- Üçgen: 5 küre x ~6 bin + atmosfer kabukları ≈ 40 bin üçgen; mobil için ağır değil, çizim çağrısı sayısı (küre+atmosfer+bulut+halka ≈ 12) asıl maliyet. Atmosfer ve bulut saydam/additive olduğu için dolum (fill-rate) maliyeti yüksek; pixel ratio üst sınırı mevcut `__qCap()`.
- Önerilen mobil sınır: gezegen başına ≤ 11 MB GPU (2048x1024 → 1024x512'ye düşen mobil kademe ≈ 2,8 MB), toplam gezegen+ay ≤ 25 MB, ≤ 3 çizim çağrısı/gezegen.

## 4. Önerilen hat (onay beklenir, şimdilik üretim yok)
1. Gerçekçi gezegen için **katmanlı doku seti**: albedo + (gerekirse) normal/yükseklik + gece ışığı + bulut ayrı katman; kutup sıkışmasını azaltmak için kübik harita veya kutup düzeltmeli harita.
2. Orrin gibi büyük cisimler için **yakın plan kademesi**: uzakta 1024x512, yaklaşınca 2048x1024 (ya da kutupsuz 4096x2048 yalnız masaüstü).
3. Aylar: yüksek ayrıntı normal haritası + krater dağılımı (Lira'nın gece/gündüz sınırında kabartma okunur).
4. Atmosfer: mevcut Fresnel shader iyi çalışıyor; renk/yoğunluk sisteme göre parametrelendirilir, ek çizim çağrısı yok.
5. Halka: düz şerit yerine yarı saydam doku + gezegen gölgesi için hafif karartma (sahte), ek geometri yok.
6. Doğrulama: Khronos geçerli değil (GLB değil); ölçüt = doku GPU bütçesi + oyun içi kare. Önce oyun içi kare almak için test sunucusuna izin gerekir.

## 5. Eksikler / dürüst notlar
- Oyun içi kare yok (yukarıda). Mevcut görünüm hakkındaki yargılar doku dosyalarına ve koda dayanıyor.
- Çalışma tam bir üretim planı değil, denetim; hat onayından sonra bir pilot gezegen (örn. Veyra) denenebilir.
