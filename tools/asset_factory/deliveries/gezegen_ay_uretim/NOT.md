# Gezegen ve ay üretimi (STD tier) — dürüst bulgu

**Sadece Lira (ay) tamamen yeni üretildi.** Veyra, Orrin, Marzan, Buzay için denediğim prosedürel albedolar mevcut ressam haritalarından kötüydü (`tex_denenen_elenen/`); bu yüzden onlarda mevcut albedo korundu, üstüne türetilmiş normal (kabartma) katmanı eklendi.

| Gövde | Albedo | Normal | Not |
|---|---|---|---|
| Lira (ay) | yeni prosedürel (std 1024x512, hd 2048x1024) | yeni, krater alanı | belirgin iyileşme |
| Veyra | mevcut | 1024x512 türetilmiş | ince kabartma, buz/kıta kenarları |
| Marzan | mevcut | 512x256 türetilmiş | kanyon/vadi kabartması, terminatörde okunuyor |
| Buzay | mevcut | 512x256 türetilmiş | hafif |
| Orrin (gaz devi) | mevcut | yok | bant yapısı zaten iyi |

Normal şiddeti, ilk denemede gürültülü/siyah-beyaz benek verdiği için düşürüldü (0.10–0.14).

## Mobil bütçe (GPU RGBA8 + mip)
Hedef ≤25 MB, tahmini ≈21 MB toplam (şu anki ≈40 MB). Masaüstü: Lira HD 2048x1024 ≈11 MB; diğerlerinin HD katmanı üretilmedi.

## Sınırlar
Oyun içi ekran görüntüsü yok (yerel sunucu başlatma reddedildi); karşılaştırmalar Blender/Cycles önizlemesi, atmosfer kabuğu kapalı. `models/glb` ve oyun koduna dokunulmadı; entegrasyon onay bekliyor. Dosyalar: `once_sonra_<ad>.png`, `tex/`, `gen_*.py`, `render_body.py`.
