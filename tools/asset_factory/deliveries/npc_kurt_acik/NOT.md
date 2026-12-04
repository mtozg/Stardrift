# Kurt açık sürüm (r010) — claude/af-npc-kurt-acik
- models/glb/npc_kurt.glb değişti (STD, 0,99 MB, Khronos 0 hata / 2 benign uyarı). Yağmacı ve diğer türler, index.json dokunulmadı.
- Vurgu payı (#C8323F, albedo kırmızı-baskın piksel): %10,1 -> %14,9 (hedef 15–20; sert eşikli ölçüm, görsel pay biraz üstü). Burun + yama blokları + ek hash dilimleri (7,8,9).
- Gövde: Kurt'a özel pal_dus_ka/kb (taban +%28, güçlü kenar aşınması wear 2.4, açık çelik kenar rengi); ortak pal_dus_* değişmedi, K72 hâlâ geçerli. Albedo ortalaması 0,258 -> 0,283. Gölge tarafı hâlâ koyu ama siyaha düşmüyor; fark mütevazı, istenirse taban %40'a çıkarılır.
- Kimlik karesi: kimlik_kurt_once_sonra.png (üst ön 3/4, orta arka 3/4, alt uzak ~100 m ölçeği; sol önce, sağ sonra). Kareler Blender lookdev; oyun içi karşılaştırma yapılamadı.
- Kaynak: families/ship/npc_hard.py (params.acc_more), specs/ship/npc_kurt.json, library/materials/pal_dus_ka|kb.json.
