# ast_buz r2 — atlas yeniden kurulumu (Mehmet kararı)
Geometri ve üçgen bütçesi AYNI (AST_buz_1..3 = 480, PICK_buz = 110; düğüm adları aynı). Yalnız UV + dokular yeniden üretildi (gen_buz_hurda_r2.py).
- Düzen: 1024 atlas, 512 karolar (AST1/2/3 + PICK 4. karo); her mesh kendi karosunda, kenar payı = 10 px (≥8), UV 0.0098–0.9902 (0–1 içinde).
- Siyah zemin yok: kullanılmayan alan kaya rengi (karo ortalaması); eski "saçak/uzatma" bantları kalktı.
- Doku: 3B konuma göre (üç-düzlemli) üretildi, UV kesikleri görünmez; buz beyaz/mavi + ince çatlaklar, PICK daha mavi. Gölge/AO pişirilmedi (AO=255).
- Normal harita eklendi (1024, albedo yüksekliğinden türetilmiş; kaba yüzey ayrıntısı). ORM 512, emissive 512 (buzda ihmal edilebilir).
- GLB: 482.832 B (öncesi 110.864 B; fark normal harita + 1024² doku). GPU doku ≈ 5.3 MB (base+normal 1024² + ORM/emit 512²) mip'li.
Sınır: ayrıntı eski fotogerçekçi dokudan daha yumuşak (eski doku dairesel diskti ve kenar uçları uzamış çizgiliydi; ortadan örnek alınıp yeniden döşendi). Normal harita türetilmiş, yüksek poligon bake DEĞİL.
Önce-sonra: once_sonra_buz.png (üst yakın 11 m, alt uzak 45 m; sol önce sağ sonra), uv_buz_once_sonra.png. Lookdev simülasyonu; oyun içi kare yok. models/glb'ye YAZILMADI.
