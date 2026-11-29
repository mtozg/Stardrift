# Durum ve devam notu (öncelik: gemi/NPC çizimleri ve entegrasyon)

**Tarih:** 2026-11-29 · **Ana sürüm:** `main` = 1.68.3 · **Kural:** Mehmet PR'ları kendisi birleştirir; ben birleştirmem. **Nerede kaldığımızı unutma: bu belge.** (Önceki not 2026-11-21 tarihliydi; geliştirme "duraklatıldı, öncelik asset" kararı hâlâ geçerli, ancak Mehmet 11-27'de "oyun kodu geliştirmesine devam et" dedi.)

**2026-11-29 ek (dal `araclar/playwright-edge`):** Mehmet'in bilgisayarında Google Chrome kurulu değil; Playwright aracı tarayıcı indirmeden Windows'ta hazır gelen Edge'i kullansın diye `.mcp.json`'a `--browser msedge` eklendi. Oyun kodu ve sürüm değişmedi.

**2026-11-29 ek (dal `araclar/playwright`):** Mehmet'in onayıyla kök dizine `.mcp.json` eklendi; içinde yalnız Playwright tarayıcı aracı var (oyunu tarayıcıda açıp ekran görüntüsü almak, menülerin telefon yatay ekranına sığdığını kontrol etmek için). Oyun kodu ve sürüm değişmedi. Blender aracı bu dosyada yok: o yalnız Mehmet'in bilgisayarına özel (yerel ayar). Anahtar yok. Sıradaki: Mehmet PR'ı birleştirir, bilgisayarda `git pull` ve ilk açılışta aracı onaylar.

**2026-11-29 ek (dal `araclar/gltf-transform`, sürüm 1.69.1):** Mehmet'in açık komutuyla `tools/asset_factory`'ye geliştirme aracı olarak `@gltf-transform/cli` 4.5.1 kuruldu. `package.json` zaten vardı; yalnız `devDependencies` eklendi (three 0.128.0 ve gltf-validator değişmedi). `npx gltf-transform --version` = 4.5.1. `inspect` salt okunur denendi (`models/cockpit_sahin_m.glb`), `models/` değişmedi, Draco kullanılmadı. Oyun kodu etkilenmez. `npm audit`: 4 orta düzey uyarı (aracın kendi bağımlılıkları, oyuna girmez). Sıradaki: Mehmet PR'ı birleştirir; aracın gerçek kullanımı (dedup/sıkıştırma) ayrı iş, Asset Factory ile ve Mehmet onayıyla.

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

## Ek (2026-11-29, karar): Roket için "v2 al" (K69)
- Mehmet kararı: güdümlü roket v2 (`claude/lead-roket-guided-v2`, 1.69.5, **PR #76**) alınır. Serbest roket eski resim kalır. **PR #78** (`lead-roket-model`, 1.69.3) kapatılabilir; ben kapatmadım, birleştirme de yapmadım.
- PR durumu (GitHub, bu oturumda okundu): #76 açık, ana dalla ÇAKIŞIYOR (dirty); #78 açık, durumu GitHub henüz hesaplamamış (bilinmiyor). main şu an 1.69.4 (PR #87 birleşti).
- Sıradaki adım: Mehmet #76'yı birleştirir (çakışma önce çözülmeli: ben isteyince v2 dalına main'i birleştirip index.html sürüm satırında 1.69.5'i korurum), #78'i kapatır. Roket işi (V-09) sonra gerçek cihazda denenir.

## Ek (2026-11-29): NPC renk önerisi (dal `claude/npc-renk-onerisi`)
- **Ne yapıldı:** Dost (devriye), düşman (korsan), ticaret/sivil (kargo, tanker, kurye, madenci) için tek paletli renk önerisi yazıldı: `docs/NPC_RENK_ONERISI.md`. Kıyas görselleri `docs/npc_renk_kiyas.jpg`, `docs/npc_renk_uzak_gri.jpg` (benzetim, oyun içi değil). Gri ton ve renk körlüğü ölçüldü: gövde üç görüşte de ayrılıyor, vurgu gri tonda zayıf.
- **Yapılamayan:** Oyun içi görüntü alınamadı (Playwright aracı yok). Oyun kodu, `index.html` ve NPC modelleri değişmedi; sürüm artmadı.
- **Sıradaki adım:** Mehmet paleti onaylarsa AF r3'te üç grup için dokuyu bu paletle üretir (ya da maske + oyunda renk ataması, Lead Developer); önce ziyaretçi tüccar `uTint` çakışması çözülür.
- **Mehmet'ten beklenen karar:** Palet yönü (dost açık-mavi, ticaret kum-kehribar, düşman koyu-kırmızı) uygun mu?
