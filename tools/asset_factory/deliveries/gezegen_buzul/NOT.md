# Buzul Halka (sistem 2) gezegen KONSEPTİ — onay bekliyor
Durum: oyundaki pmap_2 v1 (Dünya benzeri kıtalar, buz/kar kaplı kara + koyu mavi okyanus); v2 yok. Bu klasörde YALNIZ konsept; pmap yazılmadı, assets/ ve main'e dokunulmadı. Oyun kimliği: buz, sessizlik; gezegenler Nivea/Glasya/Hiem/Krios, ay Sedef.
- A "Buz Kabuğu": tamamen buzla kaplı, kırık buz plakaları, mavi çatlak ağı ve koyu açık-su aralıkları, kraterler. Okyanus yok; "Buzul" kimliği güçlü.
- B "Don Okyanusu": koyu mavi okyanus + beyaz buz/kar kıtaları, ince don (kristalleşme) desenleri, beyaz kutup başlığı. v1'in kıta/okyanus düzenine daha yakın ama yeni üretim.
Görsel: konsept_buzul_A_B.png (üst küre önizleme, alt düz harita; sağ alt mevcut v1). Blender, oyun içi kare yok. Üretim: gen_kizil_buzul.py + render_globe.py.
Karar: A / B / karışım; ardından pmap_2_hd/std/n hattı.

## Karar ve doku dosyaları (Mehmet onayı, seçim AF önerisi)
Seçim: **A "Buz Kabuğu"**. Gerekçe: "Buzul" kimliğini en net veren; v1 Dünya benzeri kıta/okyanus görünümünden ayrışır (B v1'e fazla yakın, "buzul" değil "kutuplu Dünya" okunur); parlak mavi-beyaz, koyu Kızıl Geçit ve yeşil Zümrüt'ten renk olarak da ayrık.
Dosyalar (A_dokular/): pmap_2_hd.webp 2048×1024, pmap_2_std.webp 1024×512, pmap_2_n.webp 1024×512 (normal). Parıltı haritası istenmedi, üretilmedi. Üretim: export_kizil_buzul.py. assets/img ve main'e yazılmadı; Lead alacak.
