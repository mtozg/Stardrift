# hurda r4 — kıvılcım parlatma (QA/Mehmet isteği)
Kaynak: main'deki models/glb/ast_hurda.glb (r3, 397.760 B). Yalnız `sd_ast_emit` dokusu değişti (512×512 WebP q94); geometri, ad, üçgen sayısı, taban/ORM/normal dokuları, index.json anahtarı AYNI (accessor sayıları, düğüm adları ve mesh tanımı birebir doğrulandı).
Yöntem (gen_hurda_r4.py): emit'te koyu zemin (<~8/255) sıfırlandı; kıvılcım piksellerinin parlaklığı doruğa (83 → 255) gamma 0.55 ile genişletildi, renk tonu korundu (turuncu), çekirdek sıcak sarıya kaydı; kıvılcımlar küçük bir hale ile (σ 1.6 px) biraz büyütüldü. Zemin parlatılmadı.
| | r3 (main) | r4 |
|---|---|---|
| emit en parlak | 83/255 | 255/255 |
| emit >20/255 kapsama | %1,1 | %2,4 |
| emit ortalama | ~0,35/255 | ~1,9/255 |
Khronos: 0 hata (5 uyarı, r3 ile aynı türde). Boyut 401.756 B (+4 KB).
Görsel: once_sonra_kivilcim.png (Blender Cycles lookdev; üst uzak, alt yakın; sol önce, sağ sonra; aynı kadraj). OYUN İÇİ kare YOK: oyun içi telefon/masaüstü önce/sonra çekimi QA/Lead tarafında alınmalı (kayaMat emissive istisnası PR #127'de). models/glb'ye YAZILMADI; Mehmet onayı (kontrol listesi madde 2) sonrası Lead kopyalar.
Not: sparks'ı oyunda daha da güçlü istenirse ışıma çarpanı (emissiveFactor / oyun tarafı) veya bir tur daha gain artırılabilir.
