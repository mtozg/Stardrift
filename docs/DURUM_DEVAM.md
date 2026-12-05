# Durum ve devam notu (öncelik: gemi/NPC çizimleri ve entegrasyon)

## Buluta devir (2026-11-29)

Mehmet bilgisayardan buluta geçiyor. Bu bölüm, bilgisayarın (yerel makine) 2026-11-29 anlık görüntüsüdür. Aşağıdaki eski bölümlerde (1-9) sürüm ve durumlar geride kalmış olabilir; çelişkide bu bölüm geçerlidir.

**Son durum:** `origin/main` = f26aee3, oyun sürümü **1.69.5** (güdümlü roket 3B v2 birleşti: #76, #89, #91). Ana klasörde yerel `main` 702df7a'da, origin'den 2 birleşim geride (`git pull` gerekir). Ana klasörde izlenen dosyada commit'lenmemiş değişiklik **yok**; yalnız izlenmeyen `.claude/` ve `work/` var (yerel araç/önizleme çıktısı, önemsiz).

### Commit'lenmemiş işler (yalnız bilgisayarda, GitHub'da YOK)
Bilgisayarda `C:\Users\mehmt\projeler\Stardrift-*` altında ayrı çalışma klasörleri (git worktree) var. Aşağıdakilerde commit'lenmemiş iş görüldü. Bulut bunlara ulaşamaz; commit edilip gönderilmezse buluta geçmez.
| Yerel klasör (dal) | İçerik | Not |
|---|---|---|
| `Stardrift-motor-isik` (`claude/motor-isik-duzelt`) | `index.html` (1.69.5 -> **1.69.6**), `js/game.js`, `js/glb.js`; +7/-5 | Motor ışığı düzeltmesi, yarım. Arka plan ajanı çalışıyor olabilir. |
| `Stardrift-gorsel` (`claude/gorsel-duzeltme-1`) | `js/game.js`, `js/glb.js` (+15/-7) | Görsel düzeltme 1. |
| `.claude/wt_g` (`wt-guided`) | `index.html` (1.69.2 -> 1.69.4), `js/game.js`, `js/glb.js`, `offline.json` | Eski roket denemesi; içeriği büyük olasılıkla #76 ile main'e girdi. Atılabilir (doğrulanmadı). |
| `Stardrift-hayalet-kasif` (`claude/stardrift-hayalet-kasif`) | 204 dosya hazırda (staged), +14257 satır: `tools/asset_factory/core/*` (bake, cleanup, export, hipoly, materials, shipkit) | Asset Factory alanı; Hayalet/Kaşif modeli. |
| `Stardrift-npc-palet` (`claude/npc-palet-r3`) | 94 dosya staged (+8653) + 16 izlenmeyen | NPC renk paleti r3. |
| `Stardrift-npc-kapi` (`claude/npc-kurt-yagmaci-kapi`) ve `Stardrift-npc-revize` (`claude/asset-npc-revize-2026-11-29`) | 51 dosya staged: `deliveries/npc_hard_r2/*` (görseller, NOT.md) | Aynı içerik iki klasörde. |
| `Stardrift-hangar-cesit` (`claude/stardrift-hangar-cesit`) | `hangar_build.py` (+428, staged), `work_tmp_hg/` | Hangar çeşitliliği. |
| `Stardrift-model` (`claude/model-revize-1`) | `deliveries/model_revize_1/` | Model revize teslimi. |
| `Stardrift-model-af` (detached HEAD, eski taban 1.63.0) | `families/ship/hayalet_fused.py`, `specs/ship/hayalet_fused.json` | HEAD hiçbir dalda değil; commit'lenmezse kaybolur. |
| `Stardrift-npc-r5` (`claude/af-npc-r5-pc`) | `qc/glb_view.py` | NPC r5; eski taban (1.63.0). |
| `Stardrift-npc-renk` (`claude/npc-renk-r3`) | `pipeline/npc_palette.py` | NPC renk r3. |
| `Stardrift-qa-boot` (`claude/qa-boot-yaris`) | `tools/qa/_rep_tmp.js` | QA açılış yarışı; geçici betik. |
| `Stardrift-npc-kontrol` | `_tmp/` | Geçici, önemsiz. |

`tools/asset_factory/` ve `models/` Asset Factory'nin alanıdır; lead bu işlere dokunmaz, Asset Factory oturumu sahiplenmeli.

**GitHub'da olmayan yerel dallar** (git `origin`'de karşılığı yok; çoğu main ile aynı commit, yalnız commit'siz dosyaları var): `af-npc-kontrol-2911`, `af-npc-oyun-kontrol`, `af-oyunici-deneme`, `af-npc-r5-pc` (yanlışlıkla `origin/claude/asset-factory-npc`'yi izliyor), `asset-npc-revize-2026-11-29`, `gorsel-duzeltme-1`, `lead-webgl-baglam`, `model-revize-1`, `motor-isik-duzelt`, `npc-kurt-yagmaci-kapi`, `npc-palet-r3`, `npc-renk-r3`, `qa-boot-yaris`, `stardrift-hangar-cesit`, `stardrift-hayalet-kasif`, `stardrift-kod-duzelt`, `pr76-birlestirme`, `wt-guided` (hepsi `claude/` önekli, son ikisi hariç). Kesinleştirmek için `git branch -vv` ile `git branch -r` karşılaştır.

### Açık işler
| İş | Dal / PR | Sürüm | Durum | Mehmet'ten beklenen |
|---|---|---|---|---|
| Toplu PR: buz + titan r3, Lider r012, demir m5, kristal r2, 8 NPC yüzeyi, hurda r3 | `claude/toplu-pr-hazir` (AF 0600973 + d2cba4c + a57b476 + Lead) | 1.69.31 | 2026-12-05: AF modelleri (ast_buz, ast_titan, ast_demir, npc_leader + index.json anahtarı) üzerine Lead: sürüm 1.69.29, offline.json yenilendi. Kodda değişiklik gerekmedi: yükleyici 'npc_'+tür ile npc_leader'ı, 'AST_'+tür ile kayaları zaten buluyor (lider modeli yüklendi, doğrulandı). Lider r011 (`lead-lider-demir-m4`) bu PR'a girmedi. Kanıt (solda main, sağda yeni; telefon + masaüstü): `docs/kanit/toplu_pr/` — lider 200 m yan; demir, buz, titan yakın (28 m) ve uzak (140 m). Kanıt koşulları (QA isteğiyle yeniden çekildi): önce = main 1.69.26, sonra = 1.69.29; iki tarafta da GLB yüklü (__glb.durum: başarısız 0), kaya biçimi sabit (aynı örnek seçildi), kalite elle sabit (masaüstü Yüksek, telefon Dengeli; otomatik düşürme kapalı). Buz cevher parçası 9 m yakın: `cevher_buz_*_once_sonra.jpg` (önce koyu gri, sonra koyu mavi; parça spawnOre ile oluşturulup toplanmasın diye kopyası sabit konuma kondu). İlk çekimdeki 'bembeyaz buz' farklı rastgele kaya biçiminden çıkmıştı, model farkı değil. 2026-12-05 AF a57b476 (8 NPC gövde yüzeyi + ast_hurda r3 koyu çelik): sürüm 1.69.31, offline.json yenilendi (offline_kontrol TEMİZ 429/429/429); oyunda 9 NPC türünün hepsi GLB ile yüklendi (n._glb true), başarısız 0; kanıt `npc_korvet_*_60m_once_sonra.jpg`, `hurda_r3_*_once_sonra.jpg` (önce main 1.69.26, sonra 1.69.31). Not: hurda emit (kıvılcım) kayaMat yüzünden oyunda görünmez. Lider tonu: Mehmet kabul etti, ayar yok. 2026-12-05 kristal r2 (AF d2cba4c, sha256 16c3bc59…) dala girdi: sürüm 1.69.30, offline.json yenilendi (offline_kontrol TEMİZ 429/429/429), oyunda yükleme başarısız 0; kanıt `kristal_r2_{masaustu,telefon}_once_sonra.jpg` (önce main 1.69.26, sonra 1.69.30; görünüş aynı, yalnız UV payı). 5/5 test PASS. 2026-12-05 r2 önizleme (models/glb'ye YAZILMADI; oyunda istek yönlendirmesiyle AF deliveries/asteroit_cevher_uretim/{buz,hurda,kristal}/r2 GLB'leri yüklendi, 1.69.29, aynı poz ve kalite): `r2_onizleme_{buz,hurda,kristal}_*_once_sonra.jpg` (üst yakın 26 m kayalar + 13 m cevher parçası, alt uzak 140 m). Buz r2'de siyah yüz ve şerit kalktı; hurda r2 pas-kırmızı ve yer yer beyaz parlama; kristal r2 görünüşte aynı (yalnız UV payı). Teşhis: eski buz dokusu yalnız Z ekseninden düz yansıtılmış (yan yüzler siyah/şeritli); malzeme ayarı (T1–T3) farkı kapatmıyor. Lider 'önce' karesinde main'de npc_leader olmadığı için eski yerleşik gemi görünür; açı ve kod aynı, burun ekseni modele göre farklı. Testler 5/5 PASS. Gerçek cihazda denenmedi. | PR'ı Yönetici açacak; birleşme kararı Mehmet'te. |
| Güdümlü roket 3B v2 | `lead-roket-guided-v2`, #76 | 1.69.5 | Bitti, main'de. Gerçek cihazda denenmedi | PR #78'i (`lead-roket-model`) kapat (ben kapatmadım) |
| Motor ışığı düzeltmesi | `claude/lead-motor-gorsel-2` (origin, commit e8274bc) | 1.69.6 | 2026-11-30 bitti: modelde kabuktan fazla motor çapası varsa eksik motorlara alev eklenir (Şahin artık 2 alev). 5 test PASS (swiftshader), gerçek cihazda denenmedi. PR yok | Alınsın mı (PR açılsın mı) |
| Şahin görünmüyor (teşhis+düzeltme) | `claude/lead-sahin-gorunur` (origin) | 1.69.8 | 2026-11-30: Şahin GLB masaüstü ve telefonda yükleniyor; iPad'de GLB kapalı, eski Şahin görünüyor. Bulunan hata: Gemiler sekmesinde model henüz inmemişse (yavaş bağlantı) gemi 6 sn görünmez kalıyordu (#94'teki titreme önlemi). Düzeltme: oyuncu gemi modelleri açılıştan 4 sn sonra önyüklenir; model yoksa eski gövde 1,2 sn sonra görünür. Yavaş ağ (1,6 Mbps) iPhone benzetiminde önce 6 sn boş, sonra 1. sn'de yeni Şahin. Gerçek cihazda denenmedi | PR'ı Yönetici açacak |
| Canlı sürüm 3 sorun (iPad Safari bildirimi) | `claude/lead-canli-duzeltme` (origin; `lead-sahin-gorunur` üstüne) | 1.69.9 | 2026-11-30: (1) Gemi menüsünde ilk tıklamada boş gemi: `lead-sahin-gorunur` düzeltmesi bu dalda (önyükleme + 1,2 sn sonra eski gövde). (2) Menü/hangar açıkken 'Nişanda hedef yok' uyarısı: menü açıkken ya da rıhtımdayken lazer ateşi ve uyarı kapatıldı (dokunmatik ateş düğmesi basılı kalıyordu). (3) Cevher bulanık: GLB cevherin üstündeki renk halesi modeli örtüyordu; model varken hale soluk/küçük (opaklık en çok 0,35, boyut x0,8). Cevher modelleri koyu kalıyor (AF dokusu). Şahin seçili gemi olarak hangarda doğrulandı (2 alev). iPad'de GLB varsayılan kapalı. Gerçek cihazda denenmedi | PR'ı Yönetici açacak |
| Netlik B: göstergeler/yazılar tam çözünürlük | `claude/lead-gorus-netlik` (origin) | 1.69.11 | 2026-11-30: 2B tuvaller (HUD, kokpit ekranları, kokpit katmanı, kaplamalar) cihazın gerçek piksel oranında (en çok 2,5x) çiziliyor (`HDPR`); 3B sahne eski çözünürlükte (DPR) kalır, performans koruyucusu (38 fps altında kalite düşürme) değişmedi. Sahne için ek keskinleştirme yapılmadı (ek tam ekran geçişi = ek maliyet). iPhone benzetiminde yazılar belirgin keskin. Gerçek cihazda kare hızı ÖLÇÜLMEDİ | Telefonda akıcılık kontrolü |
| Diğer 6 NPC türü GLB eşlemesi | `claude/lead-npc-tum` (origin) | 1.69.12 | 2026-12-04: glb.js NPC_AD eşlemesine raider→npc_akbaba, corvette→npc_korvet, courier→npc_kurye, cargo→npc_kargo, tanker→npc_tanker, mining→npc_madenci eklendi; model yoksa eski görünüm. Mehmet (2026-12-04): "Hangar GLB'lerini, 6 NPC türünü ve Kurt düzeltmesini models/glb'ye al." claude/af-npc-tum (6 NPC) ve claude/af-hangar-oyun (Öneri D, 6 koridor) bu dala birleştirildi. Kurt düzeltme dalı (claude/af-npc-kurt-acik) origin'de YOK, alınmadı. Oyun içi: 6 NPC yükleniyor (sayaç 9 = 6 + Kurt/Yağmacı + sonradan doğanlar), hangar Ankora/Demirhan/Buzul yeni koridorla. Gözlem: yeni NPC'ler uzakta mevcutlardan koyu; korvet ve madenci 100+ m'de zor seçiliyor. Gerçek cihazda denenmedi | AF teslimi |
| Hata: gemi hangara yamuk + menüde uçuş uyarıları | `claude/lead-hata-duzelt` (origin) | 1.69.16 | 2026-12-04: (1) Yamuk yanaşma: tüm 3B oyuncu gemileri (Kaşif, Şahin, Yük, Hayalet) kenetlenme sinemasında koridora dik (yan) duruyordu; neden glb.js G.ship yaw π (AF burnu +Z), oyun gövdesinin burnu +X. Yaw π/2 yapıldı; hangar koridorlarının ekseni değişmemişti. Önce/sonra görüntü gönderildi. (2) İstasyonda/menüde/hiper atlamada uçuş uyarıları (hızlan-kaya/gezegen, yaklaşma sınırı, lazer ısınma, kargo dolu, hedef/menzil, roket) toast() içinde bastırılıyor. Gerçek cihazda denenmedi | PR'ı Yönetici açacak |
| Oyun geri bildirimi (motor izi, fare, yetenek puanı, evren hissi) | `claude/lead-oyun-geri-bildirim` (origin) | 1.69.17 | 2026-12-04: (1) 3B NPC'lerde motor izi yoktu: eski kabuğun alevi kabukla gizleniyordu; artık her ANCH_ENG çapasına çekirdek+hale+2 iz (uzakta en az ~2,5 birim). (2) Fareyle yönlendirme: Ayarlar > Kontroller (yalnız bilgisayarda), varsayılan kapalı; imleç ortadan uzaklaştıkça gemi döner, %7 ölü bölge, klavye öncelikli; eski 'fare sürükle = sanal çubuk' aynen. (3) Yetenek puanı 0 / seviye 26: hata değil, test kaydı açılışta XP'yi doğrudan 18620'ye çektiği için seviye atlama anı yaşanmıyordu; yalnız test kaydında eksik puan tamamlanıyor (gerçek oyuncu etkilenmez, XP/kredi değişmedi). (4) Evren hissi: geminin çevresinde 420 soluk toz zerresi (yakın parallax); diğer nedenler (boş orta mesafe, sis/derinlik yok, gökyüzü tek katman) Asset Factory/sonraki iş. Gerçek cihazda denenmedi | Mehmet: fare ayarını dene |
| Netlik 2: titreşim/pürüz (yıldız, kenar) | `claude/lead-netlik-2` (origin) | 1.69.18 (1.69.13'ten, main ile birleştirildi) | 2026-12-04: Teşhis: kenar yumuşatma (MSAA) zaten açık (ana tuval antialias:true; Yüksek kalitede bloom hedefi 4x MSAA); 38 fps koruyucusu aynı. Titreşimin olası kaynağı: telefonda düşük çözünürlükte (1,25–1,6x) en küçük yıldız noktaları 1,6–2 cihaz pikseli; hareket ederken piksel sınırında yanıp söner (MSAA noktalara etki etmez). Düzeltme: yıldız noktaları en az 2,4 cihaz pikseli, parlaklık alan oranında sönükleştirilir. Durağan karede fark çok az (beklenen); titreşim swiftshader'da ölçülemedi. Gerçek cihazda denenmedi | Telefonda akıcılık kontrolü |
| Görünüm 2: gezegen dokuları, atmosfer, hacimli sis (K74) | `claude/lead-gorunum-2` (origin, main 2ea3ce0'dan) | 1.69.26 | 2026-12-04: (1) AF gezegen dokuları v2 (`claude/af-gezegen-uretim` 486a45f) bağlandı: Veyra `pmap_0_{std,hd}` + `pmap_0_n`, Marzan `pmap_mars_*`, Buzay `pmap_buzay_*`, Orrin `env_giant_{std,hd}`, Lira `env_moon_{std,hd}` + `env_moon_n`; telefon/tablet `_std` 1024x512, masaüstü `_hd` 2048x1024 (`PSUF`), kabartma dokusu her ikisinde 1024 ve altı. Eski dosyalar yerinde (yedek; diğer sistemler pmap_1..5 değişmedi). (2) Atmosfer kabuğu yeniden yazıldı: eski kenar ışığı kabuğun dış kenarında en parlak olup birden kesiliyor ve gece yüzünde de yanıyordu (sert yapay halka); yeni hesap gezegen kenarında en parlak, dışa doğru yumuşak sönüyor, yalnız güneşli tarafta; kabuk ince (Veyra 1,06 / Orrin 1,045 / Marzan-Buzay 1,05). (3) Sahte parlama: masaüstü Yüksek profildeki parlama efekti (bloom) eşiği 0,9 → 0,98 (güneşli gezegen yüzü beyaza patlıyordu; lazer/alev yine parlıyor, karede doğrulandı); Orrin rengi 0,74, Buzay 0,52 kat (açık dokular). (4) Hacimli sis (AF önerisi): her sis bulutuna 2 ek katman, derinlikte ±%15 kaydırılmış, ters yönde yavaş döner; kameraya yaklaşınca (ekran boyunun %63'ünü / alanın ~%40'ını aşınca) söner; ekranda büyük görünen en çok 6 katman. Katman sayısı grafik profiline bağlı (yeni ayar yok): Düşük 1 (eskisi gibi), Orta 2, Yüksek 3; Özel: parlama açıksa 3, toz açıksa 2. Sis renk/konumu her açılışta rastgele, önce-sonra kareleri birebir aynı değil. Kanıt: `docs/kanit/gorunum2/` (gezegen ve sis, telefon yatay 844x390 + masaüstü 1280x720). Not: çevrimdışı önbellek listesi tüm dosyaları kapsar; telefon HD gezegen dosyalarını da indirir (~3,6 MB). Ek (Mehmet kararları, 18:40–18:53): (5) Demir = pas-kahve nihai: AF dalı `claude/af-demir-pas` (443b431) birleştirildi; kristal son tur: `claude/af-kristal-oyun` (09f45e8) birleştirildi (iki dal da yalnız kendi .glb dosyasını içeriyor; Lead commit'inde models/ değişikliği yok). (6) Yükleyici: cevher dalındaki düzeltmeler alındı (AST_<tür>_n_LOD0 adı da kabul, PICK yoksa ORE_<tür>_1, mat cevher parçası, hale 0,12). (7) Cevher rengi kaya türüne göre: uzaydaki hale, kopma kıvılcımı ve toplama parlaması demir pas-kahve 0xb0673a, buz mavi, kristal kırmızı 0xff3b4e (`ORE_DUNYA`, `oreHex`); kargo/pazar ekranı renkleri değişmedi. (8) Lider r010 reddedildi: bu dalda npc_leader YOK (r011 bekleniyor). `claude/lead-cevher-netlik` dalı r010 ve geçersiz demir içerdiği için birleşmemeli; yerini bu dal alır. Kanıt: `docs/kanit/gorunum2/demir_kristal_{telefon,masaustu}_once_sonra.jpg` (sol yakın 28 m, sağ uzak 140 m; üst önce, alt sonra). Testler 5/5 PASS. Gerçek cihazda denenmedi. | Mehmet birleştirme; kristal modeli için AF son turu bekleniyor (yükleyici AST_kristal_n_LOD0 adını zaten kabul ediyor, cevher dalında) |
| Gezegen v2 yükleyici tüm sistemler | `claude/lead-gezegen-tum-sistem` (origin, main 44369aa'dan; PR #126'ya katılmadı) | 1.69.35 | 2026-12-05: Ana gezegen dokusu her sistem (0–5) için aynı yoldan yükleniyor (`plHaritaYukle`): önce `pmap_<N>_std.webp` (telefon/tablet) ya da `pmap_<N>_hd.webp` (masaüstü) denenir; dosya yoksa eski `pmap_<N>.webp` yüklenir, hata vermez. Kabartma `pmap_<N>_n.webp` varsa kullanılır, yoksa atlanır. Tembel yükleme korunuyor (yalnız o sisteme girince ya da açılıştan sonra arka planda). Çevrimdışıyken eksik dosya önbellekte olmadığı için yine eski dokuya düşer. Yeni doku YÜKLENMEDİ (AF konseptleri ve Mehmet onayı bekleniyor); dosyalar `assets/img/` altına bu adlarla konunca kod değişmeden devreye girer, `offline_list.py` yeniden çalıştırılmalı. Tanı: konsolda `__plV2` sistem başına 'v2' ya da 'eski' gösterir. Deneme: 6 sistemde eski doku yüklendi, sistem 1'e geçici v2 sunulunca v2 kullanıldı; sayfa hatası yok. Not: v2 dosyası olmayan sistemler için çevrimiçi oturumda sistem başına 2 boşa istek (404) gider. Zümrüt Sis (sistem 3) gezegen çizimi yok, AF'den bekleniyor. Testler 5/5 PASS, çevrimdışı TEMİZ. Gerçek cihazda denenmedi. Ek 2026-12-05 (Mehmet onayı): ana dal fad8eca bu dala alındı (birleştirme commit'i, force-push yok). Zümrüt Sis (sistem 3) v2 dokuları AF `claude/af-gezegen-zumrut` e2392aa'dan `assets/img/` altına kopyalandı: `pmap_3_hd`, `pmap_3_std`, `pmap_3_n` (yeni), `pmap_3_glow` (yenisiyle değişti; eskisi git geçmişinde). Yeni albedo eskiden ~3 kat açık (ortalama 142 / 47). AF'nin önerdiği 0,6–0,7 çarpanı güneşli yüzü beyaza patlattı (bulut, ışıma, kabartma kapatılarak denendi, neden albedo). 0,30–0,45 denendi, 0,38 seçildi (`PL_V2_RENK`, yalnız v2 dokuya uygulanır). Kanıt: `docs/kanit/gezegen_zumrut/zumrut_{telefon,masaustu}_{uzak,yakin}.jpg` (önce, 0,65, 0,30/0,35/0,40/0,45). Not: renk çıkışı dalı (sRGB) birleşirse bu çarpan yeniden ayarlanmalı. Testler 5/5 PASS, çevrimdışı TEMİZ. Gerçek cihazda denenmedi. | PR'ı Yönetici açacak (Lead'in PR açma izni yok); birleştirme Yönetici |
| Ana sayfa 2: amblem kaldırma, logo ortalama | `claude/lead-ana-sayfa-2` (origin) | 1.69.24 | 2026-12-04: Yıldız amblemi (`a8_i_logo.webp`) oyundan tamamen kaldırıldı: başlık ekranındaki resim, A8 listesindeki kayıt, önceden yükleme satırı ve dosyanın kendisi; offline.json yeniden üretildi (başka kullanım yeri yoktu: index.html, manifest, diğer js dosyaları tarandı). SOLARIFT logosu yatayda ortalandı (başlık kutusu tam genişlik + ortalama; ölçüm: telefon 844x390 ve masaüstü 1440x900'de logo merkezi ekran ortasında). Testler 5/5 PASS. Gerçek cihazda denenmedi. | Mehmet birleştirme (PR'ı Yönetici açacak) |
| Başlık ekranı Solarift logosu | `claude/lead-baslik-solarift` (origin) | 1.69.23 | 2026-12-04: Başlangıç ekranındaki 'SOLARIFT' yazısı yerine Solarift kelime logosu (`assets/img/logo_solarift.webp`, referans `logo_solarift.png`'den arka planı saydamlaştırılarak). Not: `a8_title.webp` yazı değil arka plan resmi (gezegen + gemi), bu yüzden değiştirilmedi; `a8_i_logo.webp` (yıldız amblemi) yerinde. Ayrıca main'deki `offline.json`'da app_180/192/512 simgelerinin özet değerleri eskiydi, düzeltildi (telefonda eski simge/önbellek görünmesinin olası nedeni). Testler 5/5 PASS. Gerçek cihazda denenmedi. | Mehmet birleştirme |
| Ayarlar > Grafik profilleri (K73) | `claude/lead-grafik-ayarlari` (origin) | 1.69.20 | 2026-12-04: Profil Düşük / Orta / Yüksek / Özel; ayarlar: kare hızı sınırı (Sınırsız/60/30), piksel oranı üst sınırı (1,25/1,6/2,0), keskinleştirme, kenar yumuşatma, parlama, toz parçacıkları (toz zerreleri + hız çizgileri), NPC motor izleri. Düşük = 30, 1,25, hepsi kapalı; Orta = 60, 1,6, keskinleştirme açık, diğer efektler kapalı, toz ve izler açık; Yüksek = sınırsız, 2,0, hepsi açık. Varsayılan (Mehmet kararı): telefon/tablet Orta (60 fps, 1,6, keskinleştirme açık, kenar yumuşatma ve parlama kapalı), masaüstü Yüksek (eski davranış). Özel profil seçilebilir, o anki değerlerle açılır; tek ayar değişince de Özel olur; profil seçilince değerler profile döner. Her satırda (i) ile kısa açıklama. Saklama localStorage `sd_grafik`; bozuk/okunamaz ise cihaz varsayılanı. Eski 'Parlama efekti: Kapalı' seçimi korunur (Özel olarak). Kenar yumuşatmanın tuval kısmı sayfa açılırken seçilir (oyun yeniden açılınca tam etki). Dinamik çözünürlük ve kalite koruyucusu çizilen kareyi sayar. `?tani=1` panelinde 'çizilen fps / kare sınırı / profil' satırı. Telefon ölçüm talimatı: `?tani=1` ile hangar menüsü 2 dk, rıhtım 2 dk, uçuş 5 dk; her durumda panel görüntüsü ve başlangıç/bitiş pil yüzdesi; 'çizilen' değerine bakılır. Ek (15:11 kararı): (a) '2B gösterge çözünürlüğü' seçeneği 1,25 / 2,0 / 2,5 (Düşük 1,25, Orta 2,0, Yüksek 2,5; Özel serbest); (b) kokpit ekran katmanı önbellekli: sallanma CSS kaydırmasıyla, her karede yalnız içeriği yenilenen tek ekranın bölgesi silinip çiziliyor (önce: tüm katman + 3 ekran); önce-sonra karede görsel fark yok (ortalama piksel farkı 0,2, yalnız değişen sayılar); kokpit resmi zaten önbellekliydi; (c) uzak NPC motor izi: Düşük/Orta 1500 m, Yüksek 2500 m'den başlayıp 400 m'de yumuşak söner, sönünce çizilmez (oyunda doğrulandı: Orta 1992 m gizli, Yüksek 2030 m görünür / 3193 m gizli). Hangar arkası sahne durdurma UYGULANMADI (karar). Testler 5/5 PASS. Gerçek cihazda denenmedi. `claude/lead-telefon-pil` bu dalla gereksiz kaldı. | Mehmet birleştirme; telefonda Düşük/Orta ile ısınma karşılaştırması |
| Görsel düzeltme 1 | #94 (main'de) | 1.69.5 | Bitti, main'de; ek görsel iş yapılmadı | Harita/radar okunurluğu bir görünüm kararı: istenirse önce örnek görsel sunulur |
| WebGL bağlam kaybı (açılıştan ~8,5 sn sonra bir kez) | `lead-webgl-baglam` (yerel, temiz) | - | Yeniden üretme/neden bulma yapılmadı | Öncelik onayı |
| QA açılış yarışı | `qa-boot-yaris` (yerel) | - | Yarım, geçici betik | Gerek var mı |
| NPC renk paleti r3 | `npc-palet-r3`, `npc-renk-r3` | - | Commit'siz (AF) | Palet onayı |
| NPC r2/r5, Kurt+Yağmacı | `asset-factory-npc` (origin), `af-npc-*`, `npc-kurt-yagmaci-kapi` | - | Teslimler commit'siz; Kurt ve Yağmacı alınabilir önerisi (bölüm 3) | Oyuna alma kararı |
| Hayalet/Kaşif modeli | `stardrift-hayalet-kasif`, `Stardrift-model-af` | - | Commit'siz, 204 dosya | Kaşif dokunulmaz kuralı geçerli; Hayalet cila onayı |
| Hangar çeşitliliği, model revize 1 | `stardrift-hangar-cesit`, `model-revize-1` | - | Commit'siz | Değerlendirme |
| Hangar yükleyici | `stardrift-hangar-yukleyici`, #69 | 1.68.6 | Açık PR | Toplu merge sırası |
| Sonda/konteyner, gemi ışığı 2, Şahin r005 | `stardrift-props-sonda`, `-gemi-isik2`, `-sahin-r005` | 1.68.7 / 1.68.9 / 1.69.0 | Dallar hazır, PR yok; main 1.69.5 olduğundan sürüm çakışması beklenir | PR açılsın mı, sıra |
| iPad hızı | #60 kapatıldı | - | Sonraya | Yeni çözüm istenir mi |
| Tier 3-4 görevler, ekonomi turları, oyun sonu E2 (kayıt şeması), bölge devriyesi | - | - | Kod yok / bekliyor (bölüm 5) | Şema ve ekonomi için açık onay |
| Kullanılmayacak 4 dal (`stardrift-ipad-hiz`, `-kaya-duzelt`, `festive-clarke-2pah2z`, `cizim-deneme`) | - | - | Silinmedi | Silme izni |

### Doğrulanamayanlar
- Arka plan ajanlarının (QA açılış yarışı, motor ışığı, NPC renk paleti, Hayalet/Kaşif modeli, NPC r5) şu an çalışıp çalışmadığı bu oturumdan bilinmiyor. Çalışıyorlarsa yukarıdaki commit'siz dosyalar değişiyor olabilir; tablo anlık görüntüdür.
- Hiçbir test gerçek cihazda PASS işaretlenmedi; yerel testlerin hepsi swiftshader (yazılım ekran kartı) ile.
- `wt-guided` içeriğinin main'de tamamen olduğu doğrulanmadı.

### Sıradaki adım
1. Mehmet bilgisayarda çalışan ajan var mı bakar; bitirir ya da durdurur.
2. Commit'siz işler dal başına commit edilip `git push` ile gönderilir (bunu yalnız bilgisayar yapabilir). Öncelik: motor ışığı, görsel düzeltme, Hayalet/Kaşif, NPC palet ve r2.
3. Bulut: `git pull`, sonra WebGL bağlam kaybı araştırması ve bekleyen PR'lar.

### SENDEN (Mehmet) BEKLENEN KARARLAR
1. Commit'siz işler commit edilip GitHub'a gönderilsin mi? Hangileri atılsın?
2. Motor ışığı (1.69.6) ve görsel düzeltme 1 devam mı?
3. PR #78 kapatılsın mı? Kurt ve Yağmacı oyuna alınsın mı?
4. Hangar/sonda/ışık/Şahin dalları için PR açılsın mı, hangi sırayla?
5. Dört kullanılmayacak dalın silinmesine izin; iPad hızı için yeni çözüm?
6. Kayıt şeması (oyun sonu E2) ve ekonomi yalnız açık onayla değişir; hâlâ geçerli.

---

**Tarih:** 2026-11-29 · **Ana sürüm:** `main` = 1.68.3 · **Kural:** Mehmet PR'ları kendisi birleştirir; ben birleştirmem. **Nerede kaldığımızı unutma: bu belge.** (Önceki not 2026-11-21 tarihliydi; geliştirme "duraklatıldı, öncelik asset" kararı hâlâ geçerli, ancak Mehmet 11-27'de "oyun kodu geliştirmesine devam et" dedi.)

**2026-11-29 ek (dal `araclar/playwright-edge`):** Mehmet'in bilgisayarında Google Chrome kurulu değil; Playwright aracı tarayıcı indirmeden Windows'ta hazır gelen Edge'i kullansın diye `.mcp.json`'a `--browser msedge` eklendi. Oyun kodu ve sürüm değişmedi.

**2026-11-29 ek (dal `araclar/playwright`):** Mehmet'in onayıyla kök dizine `.mcp.json` eklendi; içinde yalnız Playwright tarayıcı aracı var (oyunu tarayıcıda açıp ekran görüntüsü almak, menülerin telefon yatay ekranına sığdığını kontrol etmek için). Oyun kodu ve sürüm değişmedi. Blender aracı bu dosyada yok: o yalnız Mehmet'in bilgisayarına özel (yerel ayar). Anahtar yok. Sıradaki: Mehmet PR'ı birleştirir, bilgisayarda `git pull` ve ilk açılışta aracı onaylar.

**2026-11-29 ek (dal `araclar/gltf-transform`, sürüm 1.69.1):** Mehmet'in açık komutuyla `tools/asset_factory`'ye geliştirme aracı olarak `@gltf-transform/cli` 4.5.1 kuruldu. `package.json` zaten vardı; yalnız `devDependencies` eklendi (three 0.128.0 ve gltf-validator değişmedi). `npx gltf-transform --version` = 4.5.1. `inspect` salt okunur denendi (`models/cockpit_sahin_m.glb`), `models/` değişmedi, Draco kullanılmadı. Oyun kodu etkilenmez. `npm audit`: 4 orta düzey uyarı (aracın kendi bağımlılıkları, oyuna girmez). Sıradaki: Mehmet PR'ı birleştirir; aracın gerçek kullanımı (dedup/sıkıştırma) ayrı iş, Asset Factory ile ve Mehmet onayıyla.

## 0. Son iş (2026-11-28): güdümlü roket 3B (V-09)
- **Dal:** `claude/lead-roket-guided-v2` (main 71bfe40 üstüne), **sürüm 1.69.5** (1.69.4 koduna yalnız sürüm artışı; kod aynı). Roket GLB'leri (`prop_rocket_free/guided`) ve bağlama kodu `claude/lead-roket-model` dalından (5732ac0, 59dab63) alındı; serbest roket 3B bağı kaldırıldı. Yalnız güdümlü roket 3B (ölçek 15, hafif gövde parlaması, önyükleme yalnız güdümlü model); **serbest roket eski resim (Mehmet kararı)**. `lead-roket-model` 1.69.3 (serbest ölçek 20) bilerek alınmadı.
- **Ana klasördeki commit edilmemiş değişiklikler:** index.html, js/game.js, js/glb.js, offline.json origin'deki 1.69.4 commit'iyle birebir aynıydı (yeni iş yok), commit edilmedi. `.claude/` ve `work/` roketle ilgisiz, dokunulmadı.
- **Testler (yazılım ekran kartı swiftshader; gerçek cihazda DENENMEDİ; 1.69.5, kendi portumda):** glb_yukleyici PASS (ilk denemede açılış hatası "Execution context was destroyed", yeniden çalıştırınca PASS), hangar_geri PASS, ipad_kokpit PASS, hangar_bellek PASS, toplu_regresyon PASS (ilk 3 denemede aynı açılış hatası; 4. ve 5. denemede PASS; bir sahte FAIL Windows konsol kodlamasından geldi, `PYTHONIOENCODING=utf-8` ile PASS). Açılış hatası test betiğinin ilk açılış yarışı; oyun hatası değil. Roketin oyun içi görüntüsü alınmadı.
- **Test ortamı notu:** 8771 portunu başka oturumlar tutabiliyor ve eski sürümü sunabiliyor; testleri `BASE=http://localhost:<boş port>/` ile kendi sunucuna yönlendir ve sürümü doğrula. Playwright node paketi repoda yok (repo dışı klasör C:/Users/mehmt/pw_tools, `NODE_PATH` ile).
- **Mehmet'ten beklenen:** dalı gözden geçirip PR/merge kararı (PR açılmadı). Eski dallar `claude/lead-roket-model` ve yerel `claude/lead-roket-guided` artık gereksiz olabilir.
- **Sıradaki:** merge sonrası güdümlü roketi telefonda yatay oyunda gör (boyut/parlama), gerekirse cila.

## 1. Ana koda alınanlar (main 1.68.3)
- Oyun sonu E1 (#62), GLB entegrasyonu 1. dilim (#63: kaya, toplanabilir cevher, kırılan parça, monolit, lav, **Yük Devi**), kaya karanlık düzeltmesi (#66), **Yük Devi r011 + Hayalet r003 dış modelleri (#68)**.
- 3B yükleyici (`js/glb.js`) **varsayılan AÇIK** (1.68.0). iPad'de otomatik kapalı (`?glb=1` ile açılabilir, kendi riskinle); bağlam kaybı olmuş cihazda kapalı.
- Oyunda yeni model olarak yalnız: kaya/cevher/parça/monolit/lav, Yük Devi, Hayalet. **Şahin, Kaşif, NPC'ler, hangar, sonda, konteyner: eski (prosedürel) görünüm.**

## 2. Hazır, birleşmeyi bekleyen dallar (Mehmet "toplu merge" dedi; sırayla birleşir, hepsi birbirinin üstüne kurulu)
| Sıra | Dal | Sürüm | İçerik | PR |
|---|---|---|---|---|
| 1 | `claude/stardrift-hangar-yukleyici` | 1.68.6 | Hangar GLB koridor+kapı yükleyicisi, önyükleme, ışık dengesi, **6 istasyon r7 koridor/kapı modelleri**, eski iç donanımın gizlenmesi, `hangar_bellek` testi GLB'siz ölçer | **#69 açık** |
| 2 | `claude/stardrift-props-sonda` | 1.68.7 | Kayıp sonda ve kaçak yük konteyneri modelleri | PR yok (açılacak) |
| 3 | `claude/stardrift-gemi-isik2` | 1.68.9 | Hangar gemi ekranı: gölgeli üç noktalı ışık + ortam yansıması (masaüstü); gemi/NPC malzemelerinde normal harita x1,5, AO x1,4, anizotropik filtre 8; bellek testi beklenen doku 24 → 25 (tek seferlik ortam dokusu, sızıntı değil) | PR yok (açılacak) |
| 4 | `claude/stardrift-sahin-r005` | 1.69.0 | **Şahin Çatal r005** (STD, 12 MB GPU). Mehmet: "Şahin daha iyi, koyalım" | PR yok (açılacak) |
Her dalda `glb_yukleyici`, `hangar_geri`, `ipad_kokpit`, `hangar_bellek` (ve sonradan `toplu_regresyon`) PASS; hepsi yazılım ekran kartı (swiftshader) ile, **gerçek cihazda denenmedi**. Masaüstünde gölge/yansıma kare hızı ölçülmedi.
Diğer açık: **#60** iPad hızı (geçici, kalite düşürür; Mehmet iPad işini sona bıraktı). #67 kapatıldı (yerini #68 aldı).

## 3. Oyuna alınmayı bekleyen çizimler (Mehmet kararı)
- **NPC'ler (Asset Factory, `claude/asset-factory-npc`, `deliveries/npc_hard_r2/`)**: oyun içi yakın ve uzak kıyas yapıldı. **Kurt (brute) ve Yağmacı (reaver) alınabilir** (öneri), Akbaba/korvet/kargo/tanker/kurye/madenci revizede (ticaret gemileri ve korvet uzak mesafede koyu/küçük). Oyuna alınan NPC yok.
- Kapı çerçeveleri E2 (`deliveries/parti2/e2/`) teslim edildi, **oyunda denenmedi**.
- Yük Devi ve Hayalet: mevcut mimari korunur, **sonra yalnız cila**. **Kaşif dokunulmaz.**

## 4. Mehmet'in 11-27 kararları (özet; ayrıntı `DECISIONS.md` K57–K66)
- **Global sanat yönü resetini onayladı:** premium sinematik hard sci-fi, oyuncak/blok/jenerik yok, her gemi ayrı kimlik, 50–150 m okunabilirlik. Sıra: Şahin → Akbaba → Kurt → Yağmacı → korvet ve ticaret → diğer NPC/özel → lider/patron.
- Üretimden önce konsept (3 farklı konsept: üst/yan/ön/üç çeyrek/siyah silüet) ve onay; olumsuz referans = daha önceki dört başarısız görsel; olumlu referans panosu; gemi başına **GPU ≤ 40 MB**, **STD kademesi (≈12 MB) oyun içi varsayılan**, HD yalnız hangar; `_m` sürümü kalkar.
- **Şahin Çatal (konsept B) seçildi**; r005 üretildi (kanopi gömülü, ölçek ipuçları, radyatör derinliği). **NPC'lerde onay sormadan referansa en uygun konsepti AF seçer**, ben oyun içi kıyası yapıp gösteririm.
- Hangar r7 (gri-çelik, sade) ve gemi ışığı denemesi onaylı yönde; "toplu merge yapacağız".
- Referans gerçekçilik kontrol listesi (a–g): geometrik derinlik, hiyerarşi, ölçek ipuçları (hatch/pencere/korkuluk), malzeme rolleri, fonksiyonel mühendislik, sınırlı palet, oyun kamerasında okunur detay. Her teslim puanlanır.

## 5. Yarım kalan işler (sırayla)
1. **PR'ları açmak:** sonda, ışık ve Şahin dalları için ayrı PR (Mehmet isterse); toplu merge sırası yukarıdaki tablo. Merge sonrası ana sürümde tüm istasyon hangarlarını, Şahin ve sondayı yeniden doğrula (Buzul/Kristal hangarını düzeltme sonrası yeniden çekemedim).
2. **Roket modeli:** güdümlü v2 alındı (K69, PR #76 birleştirme bekliyor); serbest roket eski resim kalır.
3. **Gemi üstü konum ışıkları ve küçük donanım** (oyun tarafı): Mehmet'e sorulacak.
4. **NPC revizeleri** Asset Factory'de; her teslimi oyunda yakın/uzak kıyasla (`/tmp` betikleri yeniden yazılabilir: sahte NPC'yi uzağa doğur, öldürme yok).
5. **Kapı çerçeveleri (E2)** oyun içi deneme; Kadim kapı özel tasarımı yok.
6. **iPad hızı kalıcı çözüm (#60 geçici)**, gerçek iPad/iPhone testleri, Firebase kontrolü: Mehmet'ten ekran görüntüsü/cihaz gerekir. **Hiçbir test gerçek cihazda PASS işaretlenmedi.**
7. Önceki nottan sürenler: Tier 3–4 unvan görevleri (tasarım hazır, kod yok; kural: kredi/XP yok), ekonomi turları (hiçbir değer değişmedi), oyun sonu E2 Yeni Döngü (**kayıt şeması değişikliği, Mehmet onayı şart**), Kara Liman benzeri bölge devriye uyarısı (sertlik Mehmet'in kararı).
8. Lider/patron gemileri en sonda.

## 6. Dersler / dikkat
- **Hangar testi yanlış dosya yüklemişti:** test betiğinde yol değişimi `sed` ile yalnız ilk eşleşmede yapıldı; eski dosya yüklendi, AF'ye yanlış hangar geri bildirimi verildi (düzeltildi). Betik yollarını doğrulamadan bulgu yazma.
- Hangar modeli ilk yüklemede geç gelirse animasyonda eski görünüm sonra yenisi görünürdü → önyükleme eklendi.
- `tools/offline_list.py` `git ls-files` kullanır: yeni dosyalar önce `git add`.
- NPC GLB'leri oyunda koyu görünmesinin kökü: ORM (metal/pürüzlülük/AO) ayarı + tek yön ışık; AF r2'de düzeltti. Dokuya gömülü ışık (mevcut NPC) uzaktan okunur.
- Yeni model alınma kuralı: mevcudundan **açıkça** iyi olmayan oyuna girmez; her sunumda oyun içi görüntü (K24) ve dürüst değerlendirme.

## 7. Kurallar (hatırlatma)
Asset Factory talimatları Mehmet'in kararlarını iletmekle sınırlı; 3B çizim sunmadan önce oyun içi görüntü alınıp gönderilir; gerçek cihazda denenmeyen hiçbir test PASS yazılmaz; PR'ları Mehmet birleştirir; kayıt şeması, Firebase kuralları, veri silme ayrı onay ister; ekonomide ölçümsüz değer değişmez (şu ana dek hiçbiri değişmedi).

## 8. Güncelleme 2026-11-29 (PR kayıtları, WebGL bulgusu)
- **Güdümlü roket 3B** (`claude/lead-roket-guided-v2`, 1.69.5): PR zaten açık, **#76**. Yeniden açılmadı. Diğer açık PR'lar: #78 (`lead-roket-model`), #79 (durum belgesi), #60 (iPad).
- **gltf-transform aracı** (`araclar/gltf-transform`, 6d83887): **#77 ile main'e birleşti** (2026-11-29). Yeni PR gerekmedi.
- **WebGL bağlam kaybı** (1.69.4 testi, açılıştan ~8,5 sn sonra, bir kez): ROADMAP "Açık kalanlar"a eklendi, kod düzeltmesi yapılmadı. Sıradaki iş: yeniden üretmek ve nedenini bulmak.
- Bu oturumda GitHub araçlarına (MCP, `gh`) erişilemedi; PR durumu herkese açık GitHub API ile okundu. Yeni PR açılmadı.
- Sıradaki adım: Mehmet #76/#78 kararı; sonra WebGL bağlam kaybı araştırması.

## 9. Kullanılmayacak dallar (2026-11-29)
- **PR #60 (iPad hızı) kapatıldı** (birleştirilmeden, `gh pr close`; kapatma yorumu eklendi, PR içeriği güncellenmedi). iPad hızı kalıcı çözümü ayrı iş olarak sonraya kalır (bkz. bölüm 5, madde 6).
- Aşağıdaki dört dal **kullanılmayacak**: PR açılmayacak, **silinmeyecek** (GitHub'da duruyor, yalnız kayıt için):
  - `claude/stardrift-ipad-hiz` (PR #60'ın dalı)
  - `claude/stardrift-kaya-duzelt` (kaya düzeltmesi main'e #66 ile girdi)
  - `claude/festive-clarke-2pah2z`
  - `claude/cizim-deneme`
- Bu iş yalnız belgedir; kod ve `index.html` sürümü değişmedi.
- **Sıradaki adım:** Mehmet açık PR'lara (#76, #78, #79 ve bu belge PR'ı) karar verir; sonra WebGL bağlam kaybı araştırması.
- **Mehmet'ten beklenen karar:** bu dört dalın ileride silinmesine izin verir mi (ben silmem), ve iPad hızı için yeni bir çözüm istenir mi (şimdilik sona bırakıldı).

## Ek (2026-11-29): `claude/lead-roket-guided` dalı main ile birleştirildi
- Yerel dalda kaydedilmemiş 1.69.4 değişiklikleri (güdümlü roket 3B, serbest roket eski resim) `origin/claude/lead-roket-guided-v2` içindeki `d0bf0d8` ile içerik olarak aynıydı; dalın kendi uzak karşılığı olmadığından yine de commit edildi (`59f6ab7`).
- `origin/main` (PR #85 dahil; `.mcp.json` Playwright ayarı dalda mevcut) dala birleştirildi. Tek çakışma `index.html` sürüm satırı: 1.69.4 korundu (main 1.69.1). `node --check` js/game.js ve js/glb.js geçti; offline.json geçerli ve güncel.
- Sürüm: 1.69.4. Daha yeni iş `lead-roket-guided-v2` dalında (1.69.5, V-09 testleri).
- Sıradaki adım: Mehmet hangi roket dalını esas alacağını seçer (v2 = 1.69.5 önerilir); gerçek cihazda test yok.

## Ek (2026-11-29): PR #76 ana dalla birleştirildi (çakışma çözüldü)
- `claude/lead-roket-guided-v2` dalına `origin/main` (1.69.4) birleştirildi. Tek çakışma `index.html` sürüm satırıydı; 1.69.5 korundu. Oyun kodu değişmedi, test çalıştırılmadı.
- Sıradaki adım: Mehmet PR #76'yı birleştirir.

## Ek (2026-11-29, karar): Roket için "v2 al" (K69)
- Mehmet kararı: güdümlü roket v2 (`claude/lead-roket-guided-v2`, 1.69.5, **PR #76**) alınır. Serbest roket eski resim kalır. **PR #78** (`lead-roket-model`, 1.69.3) kapatılabilir; ben kapatmadım, birleştirme de yapmadım.
- PR durumu (GitHub, bu oturumda okundu): #76 açık, ana dalla ÇAKIŞIYOR (dirty); #78 açık, durumu GitHub henüz hesaplamamış (bilinmiyor). main şu an 1.69.4 (PR #87 birleşti).
- Sıradaki adım: Mehmet #76'yı birleştirir (çakışma önce çözülmeli: ben isteyince v2 dalına main'i birleştirip index.html sürüm satırında 1.69.5'i korurum), #78'i kapatır. Roket işi (V-09) sonra gerçek cihazda denenir.

## Ek (2026-11-29): PR #76 ikinci çakışma çözümü (main PR #87/#88 sonrası)
- Dal: `claude/lead-roket-guided-v2-cakisma` (PR #76 dalının üstüne `origin/main` birleştirildi; main'e birleştirme yapılmadı). Çakışan dosyalar yalnız `docs/DURUM_DEVAM.md` ve `docs/ROADMAP.md`; ikisinde de iki taraf korundu.
- ROADMAP V-09 satırı: dal durumu (1.69.5, 5 test PASS swiftshader, gerçek cihaz yok) ile K69 kararı (v2 alınır, #78 kapatılabilir) tek satırda birleştirildi. K69 esas alındı.
- Oyun kodu ve `index.html` bu işte değişmedi; dalın sürümü 1.69.5 (main 1.69.4).
- Sıradaki adım: Mehmet bu dalı (veya #76'yı) birleştirir, #78'i kapatır; sonra roket gerçek cihazda denenir. Not: #79 (`durum-guncelle-2026-11-29`) da aynı iki dosyada main ile çakışıyor; ayrı iş.

## Ek (2026-11-29): Güdümlü roket v2 main'e birleştirildi (1.69.5)
- Mehmet'in açık komutuyla `claude/lead-roket-guided-v2-cakisma` dalı main'e PR ile birleştirildi; PR #76'nın yerini aldı (#76 kapatılır). PR #78 zaten kapalıydı.
- Kontrol: main dalın atası, çakışma yok; main'e göre fark yalnız index.html sürümü (1.69.4 -> 1.69.5) ve iki belge. `node --check` js/game.js ve js/glb.js geçti, offline.json geçerli, çevrimdışı liste temiz.
- Oyun içi testler (glb_yukleyici, hangar_geri) bu bilgisayarda açılışta "Execution context was destroyed" ile düştü; yeniden denemede ve main'de de aynı, yani dalın değil test ortamının sorunu. Testler çalıştırılamadı, PASS yazılmadı. Gerçek cihazda denenmedi.
- Sıradaki adım: roketi gerçek cihazda dene; WebGL bağlam kaybı araştırması; test betiğinin açılış yarışını düzelt.
