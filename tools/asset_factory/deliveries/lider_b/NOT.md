# Lider B "Kenet" — üretim (r008, STD tier)
Çift gövdeli katamaran; köprü + komuta kapsülü, önde kıskaç kolları + kırmızı pençeler, dış motor kapsülleri, radyatör yüzgeçleri; düşman palet ailesi (koyu gunmetal + kırmızı vurgu). 120 m, Boolean-UNION çekirdek (~9,6k kaynak tri), hi-poly oluk bake'i, 4 nozul + muzzle/nav soketleri.
- `ship_lider_b_std.glb` — 0,67 MB; doku base1024/normal1024/ORM512/emissive256 (~12,3 MB GPU, ≤40 MB bütçe içinde).
- Görünümler: `ust.png`, `yan.png`, `on.png`, `ucceyrek.png`, `siluet_{ust,yan,on}.png`. Konsept karşılaştırma: `../lider_konsept/konsept_B.png`.
- Kaynak: `families/ship/lider_b.py`, `specs/ship/lider_b.json`, `render_views.py`.

## r007 → r008 (geometrik eskitme, panel/kaplama ayrımı, aydınlatma)
- **Kaplama panelleri:** gövde sırtında ve yan yüzlerde ~100 hafif kabarık levha (0,15–0,4 m yükseklik farkı, ±1,7° eğim, 4 malzeme tonu) → büyük sade yüzey panellere bölündü.
- **Geometrik hasar:** gövde üst-dış kenarında 32, köprü kenarında 8 çentik (Boolean ile oyuldu).
- **Aydınlatma:** köprü altı kirli ama açık renk malzeme (siyah soot yerine pal_dus_b), köprü altına 4 emissive lamba, AO kaldırma 0,92.
- Önceki eskitme (renk bölgeleri, kenar parlaması, pencereler) korundu; konsept B silüeti aynı. Çıktı 23,6 bin kaynak tri; STD GLB ~1,0 MB.

## (a–g) puanı (kendi puanım / 35)
| | r005 | r006 | r007 | r008 |
|---|---|---|---|---|
| a geometrik derinlik | 2 | 3 | 3,5 | 4,5 |
| b hiyerarşi | 3 | 3,5 | 3,5 | 4 |
| c ölçek ipuçları | 1 | 3,5 | 4 | 4 |
| d malzeme rolleri | 2 | 3 | 4 | 4,5 |
| e fonksiyonel mühendislik | 3 | 4 | 4 | 4 |
| f sınırlı palet | 4 | 4 | 4 | 4 |
| g kamerada okunur detay | 3 | 3 | 3,5 | 4 |
| **Toplam** | 18 | 24 | 26,5 | **29** |
Kurt 27, Yağmacı 25,5 (onlarla aynı kriterle; öz-puan).

## Dürüst eksikler
- Köprü altı ışıkla açıldı ama altı hâlâ koyu okunuyor (gölge/AO); oyun içi ışıkla farklı olabilir.
- Kaplama levhaları ayrı parça (hi-poly bake'e alınmadı, kenarda normal haritası etkisi yok); köprü sol dış kenarında siyah dikdörtgen yama (hatch çerçevesi) görünüyor.
- Oyun içi kare yok; `models/glb`'ye girmedi.

## r009 (son tur) — dürüst durum
Değişenler: levhalar (skin/sskin) artık yüksek poligon kopyasıyla bake'e dahil; sol dış kenardaki siyah dikdörtgen = radyatör çerçevesi metalik (steel_dark) olduğu için siyah çıkıyordu → plaka malzemesine çevrildi, artık koyu gri dokulu levha; köprü altına 9 sıcak emissive yüzey ışığı eklendi (gri-kirli altyüz korunarak), AO kaldırma 0.97.
Önce/sonra: once_sonra_r008_r009.png (üç-çeyrek, sol r008 sağ r009), once_sonra_alt_r008_r009.png (alttan; üst r008, alt r009). GLB: ship_lider_b_std.glb (r009, 1,11 MB, STD ≈12,3 MB GPU); r009/ klasöründe ayrıca.
Kalan: köprü altının albedo'su hâlâ koyu (lookdev'de alttan ışık yok; oyunda güneş/ortam ışığına bağlı), ışıklar yüzeyi okutuyor ama tam "aydınlık" değil. Radyatörün iç (köprü) tarafı çıplak levha. Önerilen puan: ≈30/36 (r008: 29).

## r010 — dürüst durum
Köprü altı artık açık gri (pir_dgray, her 5. şeritte pir_white) — albedo'da ayırt edilir; lookdev'e alttan soğuk dolgu ışığı eklendi (render_views.py; yalnız önizleme, GLB'ye ışık girmez). Levhalar daha kabarık (0.07–0.13) ve bir kısmı açık gri malzemeli; bake'de net okunuyor. Kareler: once_sonra_r009_r010.png (üç-çeyrek), once_sonra_alt_r009_r010.png (alttan; üst r009 alt r010). GLB: ship_lider_b_std.glb (r010, STD ≈12,3 MB GPU).
Kalan: köprü ile gövde arasındaki iç yan duvar üstten bakışta hâlâ siyah (ışık almıyor, albedo koyu); sol dış levha koyu gri düz. Önerilen puan ≈32/36 (r009: 30).

## r011 (Mehmet: oyunda siyah kare gibi görünüyor)
Kök neden: Boolean sonrası bazı büyük üçgenlerin sarımı ters (köprü güvertesinin yarısı ve iç yan duvar arka yüz → siyah). Düzeltme: recalc_face_normals (lider_b.py). İkinci neden: gövde tabanı çok koyu (lineer ~0.1). Yeni malzemeler: pal_dus_la/lb/ld (açık gri-bordo, ~0.34/0.46/0.22); is/kurum şeritleri de açıldı. Kırmızı vurgular korunur.
Önce-sonra: once_sonra_r010_r011_ucceyrek.png, once_sonra_r010_r011_ust.png. Görseller Blender lookdev simülasyonu; oyun içi kare yok. models/glb'ye YAZILMADI.
Yan görünüm önce-sonra (QA madde 8): once_sonra_r010_r011_yan.png, once_sonra_r010_r011_yan_uzak.png (küçük ölçek, uzak bakış simülasyonu).

## r012 (Mehmet: plakalar parça parça; gövde tek parça, açık, birleşik — ship_sahin/kasif/yuk referansı)
Referans bakışı: gemi_dis_yeni/karsilastirma (sahin: açık gri tek gövde, büyük sürekli yüzeyler, az vurgu rengi).
Değişiklik: (1) rastgele kaplama panelleri (skin) ve yan kaplamalar tamamen kaldırıldı; rastgele boya kırığı/pas/çelik yama malzemeleri kaldırıldı; köprü altı şeritleri tek tona indi. (2) Gövde malzemesi sahin_hull tabanlı açık sıcak gri: pal_dus_ha [0.55,0.52,0.52], ikinci ton pal_dus_hb [0.40,0.37,0.38] (yalnız hafif ton farkı); kırmızı vurgular, pencereler, motorlar korundu. (3) Plaka çizgileri yalnız malzemenin ince panel dokusundan.
Önce-sonra (sol r011, sağ r012): once_sonra_r011_r012_ucceyrek.png, _ust.png, _yan.png. Lookdev simülasyonu; oyun içi kare yok. models/glb'ye YAZILMADI.
Sınırlar: köprü güvertesi ve iç yüzeyler gövdeden bir ton koyu; küçük donanım parçaları (korkuluk, halka, hatlar) hâlâ ayrı parça olarak okunur (işlevsel detay olarak bırakıldı); sahin kadar sade değil.
