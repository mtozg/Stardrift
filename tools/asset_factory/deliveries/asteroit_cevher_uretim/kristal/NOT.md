# ast_kristal v2 — revize 2 (QA/Controller reddi sonrası)
Kontrolcü reddi: kristal demetleri kayıptı, 45 m'de dikenli gri top, cevher düz yumru. Revize: gen_ast_kristal.py (--tur kristal).
- Asteroit: koyu kaya gövde (dikenler kaldırıldı) + 4 kristal DEMETİ (her demet 5 altıgen prizma, pahlı sivri uç, farklı boy/eğim; ilk iki demet kameraya dönük); LOD0 1500 (kaya 820 + kristal 680), LOD1 400 (kaya 184 + 4×3 beş-kenarlı kristal). Kristaller düz gölgeli (facet), yüzey dokusu: taban koyu → uç parlak kırmızı, her yüz farklı ton, dikey çizgi dokusu, düşük pürüzlülük (0,3).
- Cevher: 190 üçgen (≤300): kırık kaya tabanı + 5 kristal prizma, aynı kristal dokusu. (Hedef 200–300'ün biraz altında.)
- Tek atlas base1024 + normal1024 + ORM512 ≈ 12,7 MB GPU. models/glb'ye KONMADI (af-kristal-oyun dalı bekletildi; Yönetici: bu revizeden sonra güncellenecek).
- Önce-sonra: once_sonra.png (üst: eski models/glb sürümü, orta: reddedilen r1, alt: revize); once_sonra_oyun_yakin_11m.png / _uzak_45m.png (sol r1, sağ revize). Lookdev benzetimi, oyun içi değil (~5 m çap, 40° FOV varsayımı).
- Öz değerlendirme (a–g, ≈): 26/36 — kristal okunurluğu ve silüet iyi; kaya yüzeyi sade/koyu, kristal diziliş prosedürel (eski çizimdeki iri doğal demetler kadar organik değil), cevher biraz küçük/az üçgenli. Oyun içi kare yok.
- Geçersiz sürümler: r1_reddedilen/ (reddedildi).

## Revize 3 (QA revize 2/2 maddeleri 1–4)
1) Kaya: parlak/plastik görünümün nedeni bir hataydı (ORM kristal-karo parlaklığı yanlış çeyreğe, yani üst-sağdaki kaya karosuna yazılmıştı); düzeltildi, kaya artık mat. Kaya rengi nötr griden sıcak kırmızı-kahve volkanik taşa çevrildi (kristalle uyumlu); kaya için daha derin çatlak ağı (0,07), daha güçlü yüzey gürültüsü, normal harita ×0,9 (kristal ayrı).
2) Kristal: 3 ton ailesi (yakut / karmin-magenta / turuncu-kırmızı), yüz başına ton farkı, yüz ortasında iç parıltı, taban koyu → uç parlak, yüksek parlaklık (roughness 0,24, gem görünümü). Her demetin tabanında koyu kaya yakası (kırık yuva) — yüzeye yapışık görünmesin. 
3) Cevher: 190 → 236 üçgen (hedef 200–300 içinde): kaba kaya tabanı (renkli, düz plaka değil) + yaka + 6 kristal prizma. LOD0 1500 / LOD1 400 aynı; atlas ≈12,7 MB.
4) Kanıt: once_sonra_oyun_yakin_11m.png ve _uzak_45m.png artık SOL = mevcut oyun modeli (origin/main models/glb/ast_kristal.glb, aynı kadraj ve ölçek), SAĞ = yeni. eski_oyun_modeli/ ham kareler. r2_onceki/ = bir önceki (QA'nın reddettiği) sürüm.
Öz puan (a–g, ≈): 27/36. Dürüst: eski çizim-kaynaklı model hâlâ iç parıltı ve doğal demet yoğunluğunda öne geçiyor; yeni olanda demetler kayanın bir yüzünde toplu, kaya yüzeyi sade, kristaller hâlâ biraz "temiz" (bozulma/çatlak yok). Oyun içi kare yok (lookdev benzetimi).
