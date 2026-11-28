# Durum ve devam notu (öncelik: gemi/NPC çizimleri ve entegrasyon)

**Tarih:** 2026-11-28 (güncelleme: toplu merge sonrası) · **Ana sürüm:** `main` = 1.69.0 (#69, #71, #72, #73, #74 birleşti; ana sürüm swiftshader ile doğrulandı, regresyon PASS) · **Kural:** Mehmet PR'ları kendisi birleştirir; ben birleştirmem. **Nerede kaldığımızı unutma: bu belge.** (Önceki not 2026-11-21 tarihliydi; geliştirme "duraklatıldı, öncelik asset" kararı hâlâ geçerli, ancak Mehmet 11-27'de "oyun kodu geliştirmesine devam et" dedi.)

## 0. SON NOKTA (2026-11-28 akşam, PC'ye geçiş öncesi; buradan devam et)
- **Dal:** `claude/lead-roket-model` · **sürüm 1.69.3** (commit `6296285`, push edildi). PR yok, merge yok. Ana sürüm `main` = 1.69.0.
- **İçerik:** roketler 3B model: güdümlü roket ölçek 15 + hafif parlama (1.69.2'de doğrulandı, güdümlü modelin yüklendiği teyitli); **serbest roket 1.69.3'te ölçek 20 + daha belirgin gövde parlaması** (görüntüsü Mehmet'e gönderildi: arkadan bakışta nozul ve kanatçıklar seçiliyor, gövde boyu kamera arkada olduğu için kısa görünüyor).
- **Testler:** 1.69.2'de glb_yukleyici, hangar_geri, ipad_kokpit, toplu_regresyon, hangar_bellek hepsi PASS. **1.69.3 için test koşusu yarıda bırakıldı (sonuç yok);** devam edince önce bunları koş. Hepsi swiftshader, **gerçek cihazda denenmedi.**
- **Yarım kalan / sıradaki adım:** (1) 1.69.3 testleri. (2) Yönetici oturumunun (Mehmet adına) isteği: 1.69.2 üzerinden `claude/lead-roket-guided` dalı: yalnız güdümlü roket 3B, serbest roket eski resim; **bu dal henüz AÇILMADI.** Yapılacak: `fireMissile` içinde prop çağrısını `guided` koşuluna bağla, `prop_rocket_free` dosyası/index girdisi çıkarılabilir, sürümü 1.69.4 yap, aynı 5 testi koş, push (PR/merge yok).
- **Güdümlü roket testi notu:** oyunda güdümlü roket ancak roket seçimi `save.rSel = 'g'` iken ve kilit varken çıkar; test betiğinde bunu ayarla (yoksa iki atış da serbest olur).
- **Mehmet'ten beklenen karar:** roketlerin hangi hâli alınsın: (a) iki roket 3B (`lead-roket-model`, 1.69.3), (b) yalnız güdümlü 3B (`lead-roket-guided`, açılacak), (c) hiçbiri (roketler eski resim). Ayrıca Kurt/Yağmacı için AF'nin çeşitlendirme turu bekleniyor ("hepsi aynı tip, LEGO gibi" geri bildirimi iletildi).

## 1. Ana koda alınanlar (main 1.68.3)
- Oyun sonu E1 (#62), GLB entegrasyonu 1. dilim (#63: kaya, toplanabilir cevher, kırılan parça, monolit, lav, **Yük Devi**), kaya karanlık düzeltmesi (#66), **Yük Devi r011 + Hayalet r003 dış modelleri (#68)**.
- 3B yükleyici (`js/glb.js`) **varsayılan AÇIK** (1.68.0). iPad'de otomatik kapalı (`?glb=1` ile açılabilir, kendi riskinle); bağlam kaybı olmuş cihazda kapalı.
- Oyunda yeni model olarak yalnız: kaya/cevher/parça/monolit/lav, Yük Devi, Hayalet. **Şahin, Kaşif, NPC'ler, hangar, sonda, konteyner: eski (prosedürel) görünüm.**

## 2. ~~Hazır, birleşmeyi bekleyen dallar~~ (HEPSİ BİRLEŞTİ, 1.69.0) (Mehmet "toplu merge" dedi; sırayla birleşir, hepsi birbirinin üstüne kurulu)
| Sıra | Dal | Sürüm | İçerik | PR |
|---|---|---|---|---|
| 1 | `claude/stardrift-hangar-yukleyici` | 1.68.6 | Hangar GLB koridor+kapı yükleyicisi, önyükleme, ışık dengesi, **6 istasyon r7 koridor/kapı modelleri**, eski iç donanımın gizlenmesi, `hangar_bellek` testi GLB'siz ölçer | **#69 açık** |
| 2 | `claude/stardrift-props-sonda` | 1.68.7 | Kayıp sonda ve kaçak yük konteyneri modelleri | PR yok (açılacak) |
| 3 | `claude/stardrift-gemi-isik2` | 1.68.9 | Hangar gemi ekranı: gölgeli üç noktalı ışık + ortam yansıması (masaüstü); gemi/NPC malzemelerinde normal harita x1,5, AO x1,4, anizotropik filtre 8; bellek testi beklenen doku 24 → 25 (tek seferlik ortam dokusu, sızıntı değil) | PR yok (açılacak) |
| 4 | `claude/stardrift-sahin-r005` | 1.69.0 | **Şahin Çatal r005** (STD, 12 MB GPU). Mehmet: "Şahin daha iyi, koyalım" | PR yok (açılacak) |
Her dalda `glb_yukleyici`, `hangar_geri`, `ipad_kokpit`, `hangar_bellek` (ve sonradan `toplu_regresyon`) PASS; hepsi yazılım ekran kartı (swiftshader) ile, **gerçek cihazda denenmedi**. Masaüstünde gölge/yansıma kare hızı ölçülmedi.
Diğer açık: **#60** iPad hızı (geçici, kalite düşürür; Mehmet iPad işini sona bıraktı). #67 kapatıldı (yerini #68 aldı).

## 2b. Yeni dal (PR yok, merge yok)
- `claude/lead-roket-model` (1.69.2): roketler 3B model (serbest + güdümlü), ölçek 15, gövdeye kendi dokusuyla hafif parlama; modeller önyüklenir. Testler PASS (swiftshader). Güdümlü roket oyunda yalnız roket seçimi 'g' iken çıkar (`save.rSel`). Görüntüler Mehmet'e gönderildi; **Mehmet'in kararı bekleniyor** (al / alma). Gerçek cihazda denenmedi.
- Kurt ve Yağmacı: Mehmet "yeni revize turunu bekleyelim" dedi; AF'ye "hepsi aynı tip, LEGO gibi" geri bildirimiyle tür başına palet/kaplama/işaret çeşitlendirmesi istendi.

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
2. **Roket modeli:** `claude/lead-roket-model` dalında hazır (1.69.2), Mehmet kararı bekliyor.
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
