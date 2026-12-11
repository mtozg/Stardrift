# Kızıl Geçit (sistem 1) gezegen KONSEPTİ — onay bekliyor
Durum: oyundaki pmap_1 v1 (koyu kraterli kabuk + turuncu lav çatlakları + parıltı haritası); v2 yok. Bu klasörde YALNIZ konsept; pmap yazılmadı, assets/ ve main'e dokunulmadı. Oyun kimliği: kızıl güneş, korsanlar, lav kayası; gezegenler Zerha/Kavrim/Ember/Pyra, ay Küle.
- A "Lav Çatlakları": koyu bazalt kabuk, ince parlayan magma damar ağı + magma gölleri (emissive), kraterler. v1'e en yakın, ama daha okunur parıltı.
- B "Kül Fırtınası": kızıl-bej kül/toz bantları, aralardan magma ışığı; daha "atmosferli", kabuk görünmez.
Görsel: konsept_kizil_A_B.png (üst küre önizleme, alt düz harita; sağ alt mevcut v1). Blender, oyun içi kare yok. Üretim: gen_kizil_buzul.py + render_globe.py.
Karar: A / B / karışım; ardından pmap_1_hd/std/n/glow hattı.

## Karar ve doku dosyaları (Mehmet onayı, seçim AF önerisi)
Seçim: **A "Lav Çatlakları"**. Gerekçe: Kızıl Geçit korsan/lav kimliği; magma damarları parıltı haritasında okunur, gezegen koyu kabuk üzerinde oyunun kızıl güneşiyle uyumlu; B (kül bantları) Zümrüt B'nin sis/bant diline fazla yakın, sistemler arası ayrım zayıflar.
Dosyalar (A_dokular/): pmap_1_hd.webp 2048×1024, pmap_1_std.webp 1024×512, pmap_1_n.webp 1024×512 (normal), pmap_1_glow.webp 1024×512 (turuncu). Üretim: export_kizil_buzul.py. once_sonra_kizil_buzul.png: v1 / v2 düz harita. assets/img ve main'e yazılmadı; Lead alacak.
