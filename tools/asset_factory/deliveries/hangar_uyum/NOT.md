# Hangar (Ankora) uyum önerileri — YALNIZ ÖNERİ (model/kod değişikliği yok, oyuna alma yok)
Dal: claude/af-hangar-uyum (origin/main'den). Mehmet'in geri bildirimi: r7 daha iyi ama "çok basit, istasyonla uyumlu olmalı".
## Önemli sınırlama (dürüst)
Görüntüler **Blender önizlemesi** (nötr ışık, mevcut canlı hangar_koridor_ankora.glb + hangar_kapi_ankora.glb 3 modül + kapı, üstüne öneri geometrisi eklenmiş taslak). **Oyun içi karşılaştırma yapılamadı**: koridor/kapı yalnızca kenetlenme sinemasında (stationAnim ~4 sn) görünüyor ve test kancası (__sdt.dockAt) sineması atlayıp hangar menüsünü açıyor; sinema karelerini otomatik yakalayamadım. Karar sonrası onaylanan öneriyi gerçek GLB'ye işleyip oyun içi sinema karesiyle (Mehmet/Lead tetiklemesiyle) karşılaştırırım.
Dosyalar: karsilastirma.png (sol üst mevcut, sağ üst A, sol alt B, sağ alt C), before.png/A.png/B.png/C.png, hangar_prop.py (taslak üretici).
## Öneri A — Malzeme/doku kontrastı (kapı/istasyon diliyle uyum)
Duvarda üç kat: koyu alt panel şeridi (zeminle birleşen, uyarı şeridiyle uyumlu), açık gri orta panel, üstte iki ince ışık hattı (amber üst, camgöbeği orta = Ankora'nın "nötr" istasyon rengi + kapıdaki amber lambalarla bağ). Dikey çelik kaburga her ~1 m (segment dikişlerini gizler, ritim verir). Etki: şimdiki düz gri duvar yerine okunur katmanlar; kapının koyu gunmetal tonu duvarın alt şeridiyle devam eder.
Maliyet: dokuya ince şerit + 2 emissive çizgi; ≈+400 üçgen; GPU doku bütçesi aynı.
## Öneri B — Ölçek ipuçları (hatch, pano, korkuluk)
Numaralı bakım kapakları (7 segment stencil: 25, 36, 47…), duvar boyunca korkuluk (direkli, ~1 m yükseklikte), zeminde kablo kanalı şeridi (yürüyüş yolu hissi), tavan altında kalın boru hattı. Etki: insan ölçeği; koridor 9 m genişlik/5,2 m yükseklik olarak "dev bir boşluk" yerine kullanılan bir mekân gibi okunur.
Maliyet: ≈+1 500 üçgen (kapak/korkuluk/boru); küçük parçalar tek atlas.
## Öneri C — Gemi yerleşimi ve ışık
Zeminde iniş pedi: sarı-siyah şerit blokları ve iki yanda sıralı iniş ışıkları (amber); tavan ortasında soğuk (camgöbeği) şerit ışık, yan armatürlerde sıcak ışık: sıcak/soğuk ayrımı gemiyi (özellikle yeni beyaz seramik Şahin ve gümüş Kaşif) merkezde parlatır, kapıyı koyu bırakır. Gemi kenetlenme noktası pedin orta çizgisinde; ışık oyunda 1–2 ek nokta ışık (oyun tarafı, Lead).
Maliyet: zemin şeritleri + 20 küçük ışık geometrisi; ışık değişikliği oyun kodunda (benim kapsamım dışı).
## Önerim
A + B birlikte (en yüksek etki/düşük maliyet), C'nin zemin işaretleri; ışık kısmı Lead ile. Sonra diğer 5 istasyon için aynı şablon (palet ve şerit rengi istasyona göre).
