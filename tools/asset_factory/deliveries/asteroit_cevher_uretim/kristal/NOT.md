# ast_kristal v2 (demir v2 ile aynı pipeline: gen_ast_tur.py --tur kristal)
- `ast_kristal_v2.glb`: 3 asteroit (LOD0 1500 / LOD1 400), 3 cevher (260 üçgen, kırmızı kristal), tek atlas (base1024 + normal1024 + ORM512 ≈ 12,7 MB GPU). models/glb'ye KONMADI.
- Görünüm: koyu kömür-mor kaya, kırmızı kristal damarları + sivri kristal çıkıntıları (geometrik), parlak yüzey (roughness ~0,6), ince çatlak ağı, kırık düzlemler.
- `once_sonra.png`: üst = mevcut models/glb/ast_kristal.glb (sprite kaynaklı, çizim-doku), alt = yeni (üst satır LOD0, alt LOD1, sağda cevher). Oyun benzetimi: oyun_yakin_11m.png / oyun_uzak_45m.png (~5 m çap varsayımı).
- Dürüst: eski modelin kristal demetleri çizimden geldiği için daha "kristal gibi" okunuyor; yenisi daha tutarlı geometrili ve LOD'lu ama kristalleri prosedürel çıkıntı + kırmızı renk (parlak/saydam değil). Oyunda metalnessMap silindiği için parlaklık sadece roughness'tan gelir. Oyun içi test yok.
