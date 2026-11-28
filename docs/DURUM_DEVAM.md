# Durum ve devam notu (öncelik: gemi/NPC çizimleri ve entegrasyon)

**Tarih:** 2026-11-29 · **Ana sürüm:** `main` = 1.69.0 (git'te `index.html` doğrulandı; son commit 71bfe40, PR #75) · **Kural:** Mehmet PR'ları kendisi birleştirir; ben birleştirmem. **Nerede kaldığımızı unutma: bu belge.** (Geliştirme "duraklatıldı, öncelik asset" kararı vardı; Mehmet 11-27'de "oyun kodu geliştirmesine devam et" dedi.)

## 1. Ana koda alınanlar (main 1.69.0)
- Oyun sonu E1 (#62), GLB entegrasyonu 1. dilim (#63: kaya, cevher, kırılan parça, monolit, lav, Yük Devi), kaya karanlık düzeltmesi (#66), Yük Devi r011 + Hayalet r003 (#68).
- **Toplu merge tamamlandı (11-28):** #69 hangar GLB yükleyici + 6 istasyon r7 modelleri (1.68.6), #72 kayıp sonda ve kaçak yük konteyneri (1.68.7), #73 hangar gemi ışığı ve malzeme ayrıntısı (1.68.9), #74 **Şahin Çatal r005** (1.69.0). Ayrıca belge PR'ları #70 (CLAUDE.md), #71 (durum notu, K57-K66), #75 (`docs/YONETICI.md`, PC kapalıyken bulut yöneticisi).
- 3B yükleyici (`js/glb.js`) varsayılan AÇIK (1.68.0). iPad'de ve bağlam kaybı olmuş cihazda otomatik kapalı (`?glb=1` ile zorla açılır).
- Oyunda yeni model: kaya/cevher/parça/monolit/lav, Yük Devi, Hayalet, Şahin, hangar koridor/kapıları, sonda, konteyner. **Kaşif ve NPC'ler eski (prosedürel) görünüm; roketler düz resim (sprite).**

## 2. Açık dallar (main'e birleşmedi)
| Dal | Sürüm | İçerik | Durum |
|---|---|---|---|
| `claude/lead-roket-guided-v2` | 1.69.5 | **Yalnız güdümlü roket 3B** (ölçek 15, hafif gövde parlaması, önyükleme yalnız güdümlü). Serbest roket eski resim kalır (Mehmet kararı). main'in üstünde 4 commit | **PR açılmadı.** glb_yukleyici, hangar_geri, ipad_kokpit, hangar_bellek, toplu_regresyon PASS (swiftshader; ilk denemelerde "Execution context was destroyed" açılış hatası, yeniden çalıştırınca PASS). **Gerçek cihazda denenmedi.** |
| `claude/lead-roket-model` | 1.69.3 | Serbest roketi de 3B yapıyor (ölçek 20) | **Alınmadı:** serbest roketin eski kalması Mehmet kararına aykırı. Gereksiz olabilir; silme kararı Mehmet'te |
| `claude/asset-factory-npc` | (main'den 151 commit ayrı) | NPC r5 (WIP) ve AF durum notu | Oyuna alınmadı, bkz. bölüm 3 |
| #60 | | iPad hızı (geçici, kalite düşürür) | Mehmet iPad'i sona bıraktı; bu oturumda GitHub'dan açık/kapalı doğrulanmadı |
Yerel not: ana klasörde `claude/lead-roket-guided` (eski) dalı ve `wt-guided` çalışma klasörü var; commit edilmemiş değişiklikler (index.html, js/game.js, js/glb.js, offline.json) roket 1.69.4 ile aynı içerikti, yeni iş değil.
Birleşmiş dallar (silinebilir, karar Mehmet'te): hangar-yukleyici, props-sonda, gemi-isik2, sahin-r005, proje-hafizasi, durum-notu, bulut-yonetici.

## 3. Çizimler ve NPC durumu (Mehmet kararı)
- **NPC'ler (Asset Factory, `claude/asset-factory-npc`):** r2 (`deliveries/npc_hard_r2/`) oyun içi kıyaslandı; **Kurt ve Yağmacı alınabilir (öneri, Mehmet onayı bekliyor)**. **r5 ("her tür ayrı kimlik") teslim edilmedi:** derleme yarım (8 türün modeli tamam; bake/görünüm yalnız cargo ve corvette tam, courier yarım, kalan 5 yok). Neden: toplu arka plan derlemesi konteyner yeniden başlayınca öldü. PC'de yeniden üretilecek (adımlar `tools/asset_factory/NOT.md`, o dalda). **Oyuna alınan NPC yok.**
- Kapı çerçeveleri E2 (`deliveries/parti2/e2/`) teslim edildi, **oyunda denenmedi**.
- Yük Devi ve Hayalet: yalnız cila. **Kaşif dokunulmaz.**

## 4. Mehmet'in 11-27 kararları (özet; ayrıntı `DECISIONS.md` K57–K66)
- **Global sanat yönü resetini onayladı:** premium sinematik hard sci-fi, oyuncak/blok/jenerik yok, her gemi ayrı kimlik, 50–150 m okunabilirlik. Sıra: Şahin → Akbaba → Kurt → Yağmacı → korvet ve ticaret → diğer NPC/özel → lider/patron.
- Üretimden önce konsept (3 farklı konsept: üst/yan/ön/üç çeyrek/siyah silüet) ve onay; olumsuz referans = daha önceki dört başarısız görsel; olumlu referans panosu; gemi başına **GPU ≤ 40 MB**, **STD kademesi (≈12 MB) oyun içi varsayılan**, HD yalnız hangar; `_m` sürümü kalkar.
- **Şahin Çatal (konsept B) seçildi**; r005 üretildi (kanopi gömülü, ölçek ipuçları, radyatör derinliği). **NPC'lerde onay sormadan referansa en uygun konsepti AF seçer**, ben oyun içi kıyası yapıp gösteririm.
- Hangar r7 (gri-çelik, sade) ve gemi ışığı denemesi onaylı yönde; "toplu merge yapacağız".
- Referans gerçekçilik kontrol listesi (a–g): geometrik derinlik, hiyerarşi, ölçek ipuçları (hatch/pencere/korkuluk), malzeme rolleri, fonksiyonel mühendislik, sınırlı palet, oyun kamerasında okunur detay. Her teslim puanlanır.

## 5. Yarım kalan işler (sırayla)
1. **Güdümlü roket PR'ı:** Mehmet isterse `claude/lead-roket-guided-v2` için PR açılır. Merge sonrası roketi telefonda yatay oyunda gör (boyut/parlama).
2. **Serbest roket:** Mehmet kararı eski resim; 3B isterse ayrı karar.
3. **Gemi üstü konum ışıkları ve küçük donanım** (oyun tarafı, V-10): Mehmet'e sorulacak.
4. **NPC:** AF r5 derlemesini PC'de bitirecek; her teslim oyunda yakın/uzak kıyaslanır (sahte NPC'yi uzağa doğur, öldürme yok). Kurt/Yağmacı kararı Mehmet'te.
5. **Kapı çerçeveleri (E2)** oyun içi deneme; Kadim kapı özel tasarımı yok.
6. **Merge sonrası doğrulama:** tüm istasyon hangarları, Şahin, sonda ana sürümde yeniden bak (Buzul/Kristal hangarı düzeltmeden sonra yeniden çekilemedi). Masaüstü gölge/yansıma kare hızı ölçülmedi.
7. **iPad hızı kalıcı çözüm (#60 geçici)**, gerçek iPad/iPhone testleri, Firebase kontrolü: Mehmet'ten ekran görüntüsü/cihaz gerekir. **Hiçbir test gerçek cihazda PASS işaretlenmedi.**
8. Önceki nottan sürenler: Tier 3-4 unvan görevleri (tasarım hazır, kod yok; kural: kredi/XP yok), ekonomi turları (hiçbir değer değişmedi), oyun sonu E2 Yeni Döngü (**kayıt şeması değişikliği, Mehmet onayı şart**), bölge devriye uyarısı (sertlik Mehmet'in kararı).
9. Lider/patron gemileri en sonda.

## Kararlar bekleniyor (Mehmet)
- Güdümlü roket dalı için PR açılsın mı / birleşsin mi; `lead-roket-model` ve eski yerel roket dalı silinsin mi.
- Serbest roket 3B olsun mu (şimdiki karar: hayır).
- Kurt ve Yağmacı (r2) oyuna alınsın mı, yoksa r5 beklensin mi.
- Gemi üstü konum ışıkları/donanım denensin mi; kapı çerçeveleri E2 denensin mi.
- iPad/iPhone gerçek cihaz testi zamanı; #60'ın akıbeti.

## 6. Dersler / dikkat
- **Hangar testi yanlış dosya yüklemişti:** test betiğinde yol değişimi `sed` ile yalnız ilk eşleşmede yapıldı; eski dosya yüklendi, AF'ye yanlış hangar geri bildirimi verildi (düzeltildi). Betik yollarını doğrulamadan bulgu yazma.
- Hangar modeli ilk yüklemede geç gelirse animasyonda eski görünüm sonra yenisi görünürdü → önyükleme eklendi.
- `tools/offline_list.py` `git ls-files` kullanır: yeni dosyalar önce `git add`.
- NPC GLB'leri oyunda koyu görünmesinin kökü: ORM (metal/pürüzlülük/AO) ayarı + tek yön ışık; AF r2'de düzeltti. Dokuya gömülü ışık (mevcut NPC) uzaktan okunur.
- Yeni model alınma kuralı: mevcudundan **açıkça** iyi olmayan oyuna girmez; her sunumda oyun içi görüntü (K24) ve dürüst değerlendirme.

## 7. Kurallar (hatırlatma)
Asset Factory talimatları Mehmet'in kararlarını iletmekle sınırlı; 3B çizim sunmadan önce oyun içi görüntü alınıp gönderilir; gerçek cihazda denenmeyen hiçbir test PASS yazılmaz; PR'ları Mehmet birleştirir; kayıt şeması, Firebase kuralları, veri silme ayrı onay ister; ekonomide ölçümsüz değer değişmez (şu ana dek hiçbiri değişmedi).
