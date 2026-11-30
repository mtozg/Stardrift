# NPC oyun-1: Kurt (brute) ve Yağmacı (reaver) — K72 paleti, oyun için STD GLB
Dal: claude/af-npc-oyun-1 (origin/main 68320c9'dan). PR/merge yok. Oyun kodu (js/) değişmedi.
## Dosyalar
- models/glb/npc_kurt.glb (0,99 MB), models/glb/npc_yagmaci.glb (0,93 MB): STD kademesi (base1024/normal1024/ORM512/emissive256 = 12,3 MB GPU), 1 malzeme, 2 draw call, Khronos 0 hata (2 uyarı: MESH_PRIMITIVE_GENERATED_TANGENT_SPACE), ANCH_ENG/NAV/MUZ var. Üçgen: Kurt 11 603, Yağmacı 12 488.
- models/glb/index.json: "npc_kurt" ve "npc_yagmaci" girdileri eklendi (yalnız url). NOT: js/game.js bu anahtarları henüz kullanmıyor (oyunda NPC GLB yüklemesi yok); yükleme/entegrasyon lead'in işi.
- deliveries/npc_oyun_1/kimlik_onceki_sonraki_kurt_yagmaci.png: üstte Kurt, altta Yağmacı; soldan sağa: önce renk (r5 gri/turuncu), önce siyah silüet, sonra renk (K72), sonra siyah silüet. Silüet değişmedi (yalnız renk).
## K72 uygulaması
Dus (düşman) grubu: gövde #5A4E52 (pal_dus_a), gövde-2 (pal_dus_b), vurgu #C8323F (pal_dus_acc), ışık #FF6B8A (emit_pal_dus: pencere/nav/ışık şeritleri; motor çekirdeği emit_redhot kaldı). Kod: families/ship/npc_hard.py pal_map (spec params.palette = "dus"; ışık eşlemesi ve vurgu payı ayarı bu turda eklendi). Düşmanda açık çelik yama (pir_titan) gövde-2'ye alındı (kamuflaj gibi durmasın).
Ölçülen vurgu payı (albedo dokusunda, kırmızı baskın piksel oranı, boş atlas hariç): Yağmacı %18,2 (hedef %15–20 içinde), Kurt %10,2 (hedefin altında; burun + yama blokları; sert eşikli ölçüm, görsel pay biraz daha yüksek). Yüzey çizgili/aşınmış (ORM AO/rough/metal ≈ 0,91/0,88/0,02; albedo ort. Kurt 0,26, Yağmacı 0,29).
## Gerçekçilik (a–g) kendi puanım (35 üzerinden)
Kurt 27 (silüet/mühendislik iyi; palet koyu), Yağmacı 25,5 (yama çeşitliliği K72 ile tek renk ailesine indi, kimlik biraz azaldı).
## DÜRÜST riskler
- Palet çok koyu (albedo ort. 0,25–0,29): belgenin uyardığı risk; oyun içi 100–170 m'de siyaha yakın okunabilir. Önlem olarak ışık #FF6B8A emissive ve vurgu; doğrulanmadı (oyun içi test yok).
- Yağmacı'nın önceki çok renkli hurda kimliği K72'de kırmızı-kömür tek ailesine indi (yama dokusu kaldı, renk çeşitliliği gitti).
- Kurt vurgu payı hedefin altında.

## Diğer 6 tür (deliveries/npc_oyun_1/diger_6/, models/glb'ye KONMADI)
sd_npc_{raider,corvette,courier,cargo,tanker,mining}.glb (STD, 12,3 MB GPU, Khronos 0 hata) + diger_6_k72_onizleme.png (Blender hızlı önizleme). K72 grupları: düşman (Akbaba=raider) pal_dus_*, dost (korvet) pal_dost_*, ticaret/sivil (kargo, tanker, kurye, madenci) pal_tic_*; ışık emit_pal_{dus,dost,tic}. Albedo ort.: raider 0,31, corvette 0,45, courier 0,38, cargo 0,40, tanker 0,42, mining 0,40.
Kargo/madenci halkası: plain-burun kuşakları gövde dışına taşıyordu (cargo nose_z+0,8 > gövde sonu); kuşak konumları gövde içine alındı (cargo 5,75/6,05; madenci 3,55/3,85); önizlemede halka kayboldu. Kod: families/ship/npc_hard.py.
Riskler: ticaret gemilerinde palet koyu-kum (oyun içi parlaklık doğrulanmadı); oyun içi test yok; ziyaretçi uTint çarpanı (belge §6) ticaret paletini kaydırabilir.
