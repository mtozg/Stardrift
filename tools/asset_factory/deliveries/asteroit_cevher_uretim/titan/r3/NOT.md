# Titan r3 (QA revize 2/2 notlarına göre) — yalnız deliveries/; models/glb'ye yazılmadı
Önceki yazım: r2 Yönetici'nin (Mehmet onayı) talimatıyla claude/af-cevher-renk-toplu f4b398c'ye yazıldı. r3 bunun üzerine QA sanat notlarını uygular; models/glb'ye BU dosya henüz yazılmadı (onay: Yönetici/QA).
Değişiklikler: (1) damarlar ince, keskin, dallı çizgiler (3 ölçekte kontur; hale çok az, yalnız 45 m'de mor tonun görünmesi için). (2) keskin kırık yüzler: ek kırık düzlem 5, sivri çıkıntı 2 (buruşuk gürültü azaldı). (3) mat taş: ince gren + leke, yüksek sabit roughness, metal 0.
Bütçe aynı: AST 3×1500, PICK/ORE 260, GPU≈12,0 MB; ast_titan.glb boyutu r3/ast_titan.glb.
Önce-sonra aynı kadraj (sol eski main titan, sağ r3): once_sonra_yakin_11m.png, once_sonra_uzak_45m.png. Lookdev simülasyonu; oyun içi kare yok.
Sınırlar: 45 m'de damarlar çizgi olarak okunmaz, mor ton/leke olarak seçilir (piksel altı çizgi kaçınılmaz); kaya hâlâ eski modelin foto-gerçekçi gren detayına tam ulaşmıyor, plaka kenarları sol altta hafif görünür.
