# Gökyüzü ve sis denetimi (üretim yok) — AF
Koddan ve assets/img'den; oyun içi kare alınamadı (yerel sunucu izni reddedildi, aşılmadı). `mevcut_dokular.png` = kullanılan doku dosyaları.
## Mevcut
- Gökyüzü: tek **env_sky.webp 4096x2128** panorama, SphereGeometry(35000, 64x40) içeriden, MeshBasicMaterial, depthTest kapalı, renk çarpanı sistem tint'iyle. Düşük bellekte (`__lowMem`) canvas ile 2048'e küçültülür. GPU: 4096x2128 RGBA ≈ 46 MB mip dahil (masaüstü), 2048 sürümü ≈ 11,6 MB.
- Yıldızlar: panoramanın parlaklığından örneklenmiş 4 Points katmanı (11000 + 2800 + 500 + 40 nokta, renkli, sizeAttenuation kapalı) + yakın yıldız alanı (1700 nokta, gemi hareketiyle paralaks).
- Sis/nebula: `a3_fog0..2.webp` 512x512 (4 KB'lık çok düşük ayrıntılı) sprite'lar; kuyruklu yıldız sprite (a3_comet), güneş, lens parlaması sprite'ları.
## Değerlendirme
Panorama gökyüzü iyi okunur, tek doku olduğu için ucuz; zayıf yer: 4096 genişlikte 360° harita ≈ 0,09°/piksel (yakınlaştırmada yumuşak), sis sprite'ları 512 px ve düz billboard (hacim hissi zayıf), sistem değişiminde yalnız tint değişiyor (farklı panorama yok).
## Mobil sınırlar
Panorama ≤ 2048x1064 (≈ 11,6 MB) mobil; sis sprite'ları 512 (0,35 MB) sorun değil; saydam sprite sayısı ve dolum maliyeti (büyük additive billboard) asıl risk → sis katmanı sayısı ≤ 6 ve her biri ekranın ≤ %40'ı.
## Önerilen hat (onay bekler)
1. Sistem başına ayrı panorama (renk/nebula kimliği) 2048x1024 mobil, 4096x2048 masaüstü; WebP, ≤ 250 KB.
2. Sis: 3 katmanlı hacimli sis kartları (daha büyük ve gürültülü dokular, 1024²) + yumuşak parçacık; uzaktan yakına solma mevcut mantıkla.
3. Yıldız parlaması ve nebula renkleri sistem paletine bağlı (K72 gibi tek tablo).
4. Doğrulama: oyun içi kare (sunucu izni gerekir) + GPU doku bütçesi.
