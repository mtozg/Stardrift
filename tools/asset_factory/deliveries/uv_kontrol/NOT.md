# Kaya UV/atlas denetimi (toplu-pr-hazir içeriği)
| Kaya | Tek karo/kenar payı | UV>1 | Pişmiş gölge | Normal map | Bulgu / işlem |
|---|---|---|---|---|---|
| demir m5 | Evet, kendi 512 karosu; pay ≈3.5-4 px | Hayır | Yok (AO≈254; albedoda hafif oyuk koyulaşması, %4-6 koyu çatlak) | Var | Temiz; pay dar (öneri ≥8 px), değişmedi |
| titan r3 | Evet; pay ≈3.5-4 px | Hayır | Yok | Var | Temiz; aynı pay notu, değişmedi |
| kristal | Kaya+kristal karosu tasarım gereği; ORE/PICK/kristal UV karo kenarına/1.0'a değiyordu (pay 0) | Sınırda (1.0) | Yok | Var | DÜZELTİLDİ: karo-başına içe ölçek 0.985 -> pay ≈3.8 px, UV 0.0076-0.9962 (sonra/ast_kristal.glb) |
| buz | Hayır: atlasın yalnız üst %25 şeridi, 4 ada ≈256 px, siyah zemin, pürüzlü kenar saçağı, varyantlar adaları paylaşıyor | Evet (u 1.0033, v -0.0112) | Yok (AO düz) | YOK | Minimal düzeltme: UV [0.004,0.996]'ya çekildi (sonra/ast_buz.glb). Gerçek çözüm (adaları 512 karolara yeniden yerleştirme, normal map) içerik değişir -> onay/yeniden üretim gerekir |
| hurda | Buz ile aynı şerit düzeni, siyah zemin, saçak | Evet (u -0.0052 / 0.9949...) | Yok | YOK | Minimal düzeltme (sonra/ast_hurda.glb); aynı yeniden düzen önerisi, %25 yakın-siyah piksel |
Görseller: uv_<kaya>_once_sonra.png (sol önce, sağ sonra), uv_demir_mevcut.png, uv_titan_mevcut.png. Araçlar: audit.py, fix.py. models/glb'ye YAZILMADI.
