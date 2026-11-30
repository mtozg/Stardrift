# AF durum notu — dal: claude/asset-factory-npc

> GÜNCEL (2026-11-30): NPC r5 TAMAMLANDI, teslim: deliveries/npc_hard_r3/ (8 tür STD + kimlik testi karesi + (a–g) puanı). Aşağıdaki 'DEVAM EDEN' bölümü tarihsel; tüm 8 tür bake+görünüm tamam.


## Teslim edilmiş ve push'lanmış son durum
- Şahin Çatal (Konsept B): son teslim catal_r005 → deliveries/gemi_dis_yeni/sahin/catal_r005/ (STD 12,3 MB, HD 33,3 MB GPU; gerçekçilik (a–g) 26/35). Oyuna alınmadı.
- NPC sert-yüzey r2 (ışık/ORM düzeltmesi dahil) → deliveries/npc_hard_r2/ (8 tür STD, 12,3 MB GPU). Lead oyun içi: Kurt iyi, Akbaba/Yağmacı okunur; korvet/kargo/tanker/kurye koyu ve küçük; burun/palet tekrarı eleştirildi.
- Akbaba konsept sayfası, referans panosu ve doku standardı artifactları yayında (docs/ altında kopyaları).

## DEVAM EDEN: NPC r5 ("her tür ayrı kimlik", Mehmet/Lead isteği)
Kod commit'lendi: bd3ec02 (families/ship/npc_hard.py, specs/ship/npc_*.json, library/materials/pir_*.json, qc/quick_view.py).
Yapılanlar (kodda): tür başına palet (repaint/PALMAP), farklı motor aileleri (lattice: Akbaba/Yağmacı; duct: Kurt; ring: korvet/kargo/tanker; vane: kurye; shroud: madenci), farklı burun formları (koni yalnız Akbaba), Kurt'ta füze blokları (tank yok), seg7 stencil rakamlar, sarı-siyah uyarı bantları, kenar yumuşatma, yeni pir_* malzemeler (rust, patchg, patchb, rubber, dust, dgray).

Derleme durumu (work/npc_<tür>/r005, GİT'E GİRMEZ, PC'de yeniden üretilmeli):
| tür | model | prepare (bake) | görünüm |
| cargo | ok | ok | ok |
| corvette | ok | ok | ok |
| courier | ok | YARIM (durduruldu) | yok |
| tanker | ok | yok | yok |
| mining | ok | yok | yok |
| akbaba | ok | yok | yok |
| yagmaci | ok | yok | yok |
| kurt | ok | yok | yok |
Neden yarım: toplu nohup derlemesi konteyner yeniden başlamasında ölüyor (arka plan süreci kalıcı değil). Hata mesajı yok.

## PC'de devam
1. `git checkout claude/asset-factory-npc && git pull`
2. Bağımlılık: Blender bpy 5.3 (python modülü), numpy, Pillow, node + gltf-validator (tools/asset_factory/node_modules).
3. Her tür için (k = akbaba kurt yagmaci corvette courier cargo tanker mining):
   `python3 pipeline/model.py npc_$k 5 && python3 pipeline/prepare.py npc_$k 5 && python3 qc/ship_views.py work/npc_$k/r005/prepare work/npc_$k/r005/views`
   (hızlı önizleme: `python3 qc/quick_view.py work/npc_$k/r005/model/model.blend /tmp/qv_$k 20`). Tür başına ~4,5 dk.
4. STD kademesi: `python3 pipeline/mobile_variant.py <prepared.glb> <out.glb> std` (12,3 MB GPU). Khronos: node_modules/gltf-validator.
5. Bitince deliveries/npc_hard_r3/ altına 8 GLB + 8 tür siyah silüet/renk dizilim karesi (kurs: kimlik testi) + (a–g) puanı koy.
Bilinen zayıflıklar r2'den: turuncu burun tekrarı (r5'te çözüldü, doğrulanmadı), nav küpleri havada (r5'te hizalandı, doğrulanmadı), cargo UV doluluğu %15 (r5'te tüpler bölündü, doğrulanmadı).
