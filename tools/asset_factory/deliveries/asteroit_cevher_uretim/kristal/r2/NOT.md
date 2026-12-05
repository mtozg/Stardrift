# ast_kristal r2 — UV kenar payı ≥8 px (QA RED sonrası)
Yalnız TEXCOORD_0 değişti: her üçgen kendi 512 karosunun merkezine göre 0.96 ölçeklendi (fix_tile.py) -> kenar payı 10,2 px (1024 doku), UV aralığı 0.0138–0.99, çeyrek sınırlarında 0.51/0.49. Doku, geometri, düğüm adları, üçgen sayıları aynı. Khronos 0 hata (7 benign uyarı). Boyut 600.476 B. models/glb'ye YAZILMADI (onay bekleniyor).
Ölçüm: TEXCOORD_0 min/max × 1024; karo başına payın en küçüğü = 10,2 px.
