# Durum ve devam notu (öncelik: gemi/NPC çizimleri ve entegrasyon)

**Tarih:** 2026-11-28 · **Ana sürüm:** `main` = 1.69.0 (hangar, sonda, gemi ışığı, Şahin r005 birleşti) · **Kural:** Mehmet PR'ları kendisi birleştirir; ben birleştirmem. **Nerede kaldığımızı unutma: bu belge.** (Önceki not 2026-11-21 tarihliydi; geliştirme "duraklatıldı, öncelik asset" kararı hâlâ geçerli, ancak Mehmet 11-27'de "oyun kodu geliştirmesine devam et" dedi.)

## 0. NEREDE KALDIK (11-28 PC'ye geçiş notu)
- **Ana sürüm:** `main` 1.69.0. Birleşen: #69, #72, #73, #74, #75.
- **Roket (Lead Developer):**
  - `claude/lead-roket-model`: 1.69.2 (commit `59dab63`) push edildi. Serbest ve güdümlü roketler 3B model; ölçek 15, gövdeye emissive 0,35. Güdümlü roket yakında net okunuyor; **serbest roket yakında hâlâ küçük ve koyu, uzakta çoğunlukla iz.**
  - Son istek: serbest roketi belirginleştirmek (1.69.3) ve güdümlü için ayrı dal `claude/lead-roket-guided` (yalnız güdümlü 3B). Bu iş PC geçişi için durduruldu; durumu Lead'den bekleniyor.
  - **Mehmet kararı:** güdümlü roket alınabilir; serbest roket için ek ayar yapılmadan alınmasın.
- **NPC (Asset Factory):** Kurt (brute), Yağmacı (reaver) ve diğer türler için r5 **teslim yok**. 15:51 UTC'de başlatılan 7 tür derlemesi ETA'yı (16:25–16:30) geçti; AF oturumu bağlantı kesik görünüyor. Dal: `claude/asset-factory-npc` (son commit `bd3ec02`, WIP). Oyuna alınan NPC yok.
- **Durdurma:** Bu notla birlikte Lead ve AF'ye işi güvenli noktada durdurmaları ve WIP durumlarını push etmeleri istendi.
- **Sıradaki (PC'de):** (1) roket dallarını gerçek cihazda ya da masaüstünde kontrol etmek, (2) Buzul ve Kristal hangarını kendi cihazınızda kontrol etmek, (3) AF'nin r5 durumunu netleştirip NPC'leri karşılaştırmak.

## 1. Ana koda alınanlar (main 1.69.0)
- Oyun sonu E1 (#62), GLB entegrasyonu 1. dilim (#63: kaya, toplanabilir cevher, kırılan parça, monolit, lav, **Yük Devi**), kaya karanlık düzeltmesi (#66), **Yük Devi r011 + Hayalet r003 dış modelleri (#68)**.
- **11-28 birleşenler (Mehmet merge etti):** #69 hangar GLB yükleyici + 6 istasyon r7 modeli (1.68.6); #72 kayıp sonda ve kaçak yük konteyneri (1.68.7); #73 gemi ışığı (gölge/yansıma) + gemi/NPC malzeme ayarı (1.68.9); #74 **Şahin Çatal r005** (1.69.0); #75 bulut yönetici belgesi.
- 3B yükleyici (`js/glb.js`) **varsayılan AÇIK** (1.68.0). iPad'de otomatik kapalı (`?glb=1` ile açılabilir, kendi riskinle); bağlam kaybı olmuş cihazda kapalı.
- Oyunda yeni model: kaya/cevher/parça/monolit/lav, Yük Devi, Hayalet, hangar istasyon modelleri, sonda/konteyner, **Şahin r005**. **Kaşif, Kurt, Yağmacı ve diğer NPC'ler: eski (prosedürel) görünüm.**

## 2. Birleşmeyi bekleyen dal: yok
Toplu merge tamamlandı (#69, #72, #73, #74). Açık kalan: **#60** iPad hızı (geçici, kalite düşürür; Mehmet iPad işini sona bıraktı). #67 kapatıldı (yerini #68 aldı).
Hepsi yazılım ekran kartı (swiftshader) ile PASS; **gerçek cihazda denenmedi**. Masaüstünde gölge/yansıma kare hızı ölçülmedi.

## 3. Oyuna alınmayı bekleyen çizimler (Mehmet kararı)
- **NPC'ler (Asset Factory, `claude/asset-factory-npc`, `tools/asset_factory/deliveries/npc2_r3/`)**: Kurt (brute) ve Yağmacı (reaver) **son revize aşamasında** (Mehmet 11-28: "son bir revize yapıyordu"). Bu dal henüz `main`'e girmedi; oyuna alınan NPC yok. Akbaba/korvet/kargo/tanker/kurye/madenci de revizede (ticaret gemileri ve korvet uzak mesafede koyu/küçük). Revize teslimi gelince oyun içi yakın/uzak kıyas yapılır, sonra Mehmet karar verir.
- Kapı çerçeveleri E2 (`deliveries/parti2/e2/`) teslim edildi, **oyunda denenmedi**.
- Yük Devi ve Hayalet: mevcut mimari korunur, **sonra yalnız cila**. **Kaşif dokunulmaz.**

## 4. Mehmet'in 11-27 kararları (özet; ayrıntı `DECISIONS.md` K57–K66)
- **Global sanat yönü resetini onayladı:** premium sinematik hard sci-fi, oyuncak/blok/jenerik yok, her gemi ayrı kimlik, 50–150 m okunabilirlik. Sıra: Şahin → Akbaba → Kurt → Yağmacı → korvet ve ticaret → diğer NPC/özel → lider/patron.
- Üretimden önce konsept (3 farklı konsept: üst/yan/ön/üç çeyrek/siyah silüet) ve onay; olumsuz referans = daha önceki dört başarısız görsel; olumlu referans panosu; gemi başına **GPU ≤ 40 MB**, **STD kademesi (≈12 MB) oyun içi varsayılan**, HD yalnız hangar; `_m` sürümü kalkar.
- **Şahin Çatal (konsept B) seçildi**; r005 üretildi (kanopi gömülü, ölçek ipuçları, radyatör derinliği). **NPC'lerde onay sormadan referansa en uygun konsepti AF seçer**, ben oyun içi kıyası yapıp gösteririm.
- Hangar r7 (gri-çelik, sade) ve gemi ışığı denemesi onaylı yönde; "toplu merge yapacağız".
- Referans gerçekçilik kontrol listesi (a–g): geometrik derinlik, hiyerarşi, ölçek ipuçları (hatch/pencere/korkuluk), malzeme rolleri, fonksiyonel mühendislik, sınırlı palet, oyun kamerasında okunur detay. Her teslim puanlanır.

## 5. Yarım kalan işler (sırayla)
1. **Merge sonrası doğrulama (ana sürüm 1.69.0):** tüm istasyon hangarlarını, Şahin r005'i ve sondayı oyunda yeniden kontrol et (Buzul/Kristal hangarını düzeltme sonrası yeniden çekemedim). Gerçek cihaz testi yok.
2. **Roket modeli** (`prop_rocket_free/guided`) bağlı değil: roketler şu an düz resim (sprite); 3B modele geçiş ayrı iş.
3. **Gemi üstü konum ışıkları ve küçük donanım** (oyun tarafı): Mehmet'e sorulacak.
4. **NPC revizeleri** Asset Factory'de (Kurt ve Yağmacı son revizede); her teslimi oyunda yakın/uzak kıyasla (`/tmp` betikleri yeniden yazılabilir: sahte NPC'yi uzağa doğur, öldürme yok).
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
