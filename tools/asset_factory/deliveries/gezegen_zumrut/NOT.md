# Zümrüt Sis (sistem 3) gezegen KONSEPTİ — onay bekliyor
Durum: oyundaki pmap_3 hâlâ v1 (düz yeşil kıta haritası + cyan parıltı; mevcut_pmap_3_v1.png). v2 dokusu yalnız sistem 0'da var; 1–5 için yok. Bu klasörde YALNIZ konsept var; pmap dosyası yazılmadı, assets/ ve models/'a dokunulmadı.
Oyun içi kimlik (js/game.js sistem 3): kristalin yurdu, yeşil sis, kristaller parlıyor; gezegen adları Verdan/Silva/Miren/Orbis, ay Pınar; sis tint [0.8,1.35,0.95].
## Varyant A — "Zümrüt Okyanus" (konsept_A_B.png sol)
Derin turkuaz okyanus, zümrüt-yeşil kıtalar, kıtalarda parlayan cyan KRİSTAL DAMARLARI (emissive harita), kutuplarda soluk nane-yeşil kristal başlık, üstte seyrek yeşil-beyaz sis bulutu. Okunur kıta/okyanus ayrımı; Veyra'ya (sistem 0) benzer okunurluk, ama yeşil/kristal kimliği.
## Varyant B — "Sis Örtüsü" (sağ)
Kıtasız, yoğun yeşil sis/bulut bantları (gaz-dev benzeri ama hafif), bulut aralarında parlayan cyan kristal sırtlar, kutuplarda beyaz-nane başlık. Sis kimliği güçlü, daha gizemli; kara/okyanus okunmaz.
Üretim: gen_zumrut.py (3B gürültü, dikişsiz), önizleme render_globe.py (Blender Cycles, atmosfer kabuğu + parıltı). Oyun içi kare yok.
## Kararlar (Mehmet)
1) A mı B mi (veya karışım)? 2) Bu gezegen hangisi: Verdan mı (ana görünen)? 3) Onaydan sonra: pmap_3 HD 2048×1024 + STD 1024×512 + normal + glow (v2 hattı), sonra sırayla 1 Kızıl Geçit, 2 Buzul Halka.

## B onaylandı (Mehmet) — doku dosyaları hazır
B_dokular/: pmap_3_hd.webp (2048×1024, masaüstü), pmap_3_std.webp (1024×512, telefon), pmap_3_n.webp (1024×512 kabartma; sis yoğunluğu + kristal sırtlar), pmap_3_glow.webp (1024×512; kristal parıltı, eski v1 parıltı ortalamasına yakın tutuldu). Oyundaki adlarla aynı (assets/img/pmap_3_*); assets/img'ye ve main'e YAZILMADI. Üretim: export_zumrut_B.py. Önce-sonra: once_sonra_zumrut_B.png (sol mevcut v1, sağ B; Blender, oyun içi kare yok).
Dikkat (Lead): B albedo'su v1'den belirgin açık (sis bantları nane-beyaza varıyor). Oyunda küre rengi çarpanı (game.js plApply / color scalar) ve sis tint'i ile birlikte bakılmalı; gerekirse çarpan ~0.6–0.7'ye çekilmeli. Kıta/okyanus kalktı: yüzey etkileşimi (ör. Zümrüt'te kara/okyanus varsayan kod) yok sayıldı, doğrulanmadı.
