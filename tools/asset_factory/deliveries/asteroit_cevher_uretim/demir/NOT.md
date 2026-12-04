# Demir m3 malzeme turu (Mehmet: pas-kahve yumuşak, kil gibi, tek ton)
Şekil DEĞİŞMEDİ (aynı tohum/geometri; 1500/400/260 üçgen). Yalnız doku + normal: kabuk plakaları (Voronoi, 2 ölçek), plaka başına pas / koyu oksit / ham kahve / çıplak çelik (fırçalı) tonu, pas lekeleri, düzensiz çatlak çizgileri + açık dudak, plaka kabartması normal haritaya eklendi. Cevher (PICK/ORE) karosu da aynı yöntemle çeşitlendi.
Üretim: python gen_ast_demir_m3.py demir --tur demir --m3 ; oyun paketi: oyun_paketi.py → ast_demir_oyun.glb (AST_demir_1..3, PICK_demir, ORE_demir_2/3; LOD1 yok).
Önce-sonra: once_sonra_oyun_yakin_11m.png, once_sonra_oyun_uzak_45m.png (sol v2 pas-kahve, sağ m3). Lookdev simülasyonu, oyun içi kare yok.
Sınırlar: oyun kayaMat metalness≈0.02 ve metalnessMap'i atar → "çelik" yalnız renk/normal ile okunur. Alttaki şekil hâlâ yumuşak low-poly; sertlik dokudan gelir. Voronoi plaka deseni yakında hafif belli olabilir. models/glb'ye YAZILMADI.
