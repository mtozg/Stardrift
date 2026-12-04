# Yük Devi + Hayalet cila (deliveries only; models/glb'ye KONMADI)
- ship_yuk_cila_std.glb (0,87 MB), ship_hayalet_cila_std.glb (0,51 MB): STD doku kademesi, sınır kutuları oyundakiyle birebir aynı (silüet/ölçek değişmedi). Kaynak: specs/ship/yuk_cila.json (yuk_fused'den) ve hayalet_cila.json (hayalet_ext'ten); yalnız hi-poly/bake parametreleri güçlendirildi (panel dikişi, kabartma 2×, perçin sıklığı, kenar parlaması, boşluk koyuluğu).
- Kareler: once_sonra_yuk.png, once_sonra_hayalet.png (üst ön 3/4, alt arka 3/4; sol oyundaki, sağ cila; Blender lookdev).
- Görünen fark: Yük'te arka bloğun bozuk/blok dokusu temizlendi, panel dikişleri ve perçin/kenar parlaması belirgin; Hayalet'te gövde panel hatları, havalandırma kapakları ve kenar ışığı okunur. Fark mütevazı; iri ölçek ipuçları (pencere/iniş ayağı/küpeşte) için geometri eklemek yapısal değişiklik sayılır, onay gerekir.
- Hayalet'in oyundaki hali hayalet_ext (eski yapı); hayalet_fused (r007 aday) bilerek kullanılmadı.
- Doğrulama: Khronos 0 hata (2 benign tangent uyarısı) iki GLB için de. Oyun içi kontrol yok.
