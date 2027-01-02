# Stardrift — Karar Günlüğü

Kararlar Mehmet (proje sahibi) tarafından verilir. HOD kaydeder ve ilgili ajanlara iletir.
Biçim: ID · tarih · karar · kapsam · etkilenen ajan.

## 2026-11-20

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K3 | Yük Devi PREVIEW r007 görsel onayı geçerli. | PRODUCTION'a başlanmaz; tam modelleme için ayrı onay gerekir. | Asset Factory |
| K5 | PR #28 henüz birleştirilmeyecek. | S1-02a düzeltmeleri, QA PASS raporu ve gerçek iPhone/iPad testi beklenir. | Asset Factory, QA |
| K6–K7 | Korsan itibarı, gümrük riski, yol taraması ve kaçak satış XP önerileri için Game Designer denge analizi yapacak. | Her biri ayrı değerlendirilir. Kod değişmez. Uygulama kararı sonra. | Game Designer |
| K8 | Taraf değiştirme ekranındaki "Usta Pilot rütbesi" ifadesi "1200 XP" olacak. README'deki yanlış ifade de düzeltilebilir. | Gereken XP miktarı (1200) değişmez. | Developer |
| K9 | Kargo kaydedilecek. | Sayfa yenilenince ya da oyuna yeniden girilince kargo korunur. Kopya kargo veya ödül oluşmaz. | Developer, QA |
| K10 | Üs pasif geliri ve yan görev ödülleri yalnızca ölçülecek. | Hiçbir ekonomi değişikliği yapılmaz. | Developer, Game Designer |
| K11 | `docs/ROADMAP.md` ve karar günlüğü oluşturulacak. | — | HOD |
| K12 | Developer Aşama 1 planına genel onay verilmedi. | Bölge tablosu, hedef renkleri ve devriye karar mantığı ayrı ayrı incelenecek. | Developer |
| M-1 | QA'nın Morr erişimi için üç iyileştirmesi Developer'a görev olarak verilir. | Ekonomi değişmez. | Developer, QA |
| M-2 | QA'nın Playwright tarayıcı testleri için komut izni Mehmet tarafından onaylanacak. | İzin istendiğinde. | QA |
| G-1 | Tüm görevlerde ayrı dal/PR, QA kontrolü ve değişen dosyalar listesi zorunlu. | Rütbe, XP ve kredi ekonomisi izinsiz değişmez. | Tüm ekip |

## 2026-11-20 (2)

Mehmet: "Hepsi önerin gibi. Yük Devi tam modelleme başlasın."

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K5b | PR #28 Mehmet'in gerçek telefon/tablet denemesinden sonra birleştirilecek. | QA PASS (bc5ba4a), doku ölçümü Δ=0. | Mehmet |
| K6 | Korsan başlangıç Filo itibarı −65 → **−50**. | Seçim ekranındaki dezavantaj metni güncellenir. Mevcut kayıtlara tek seferlik göç: yalnız Korsan, devriye/avcı düşürmemiş (save.st.avci === 0), aranmayan (wanted 0), Filo itibarı −50'nin altında; bayrakla bir kez. Taraf değiştirmedeki −65 ihanet bedeli korunur. | Developer |
| K7a | Gümrük riski Korsan için %40 → **%25**. | Filo %40'ta kalır, Lonca %25. | Developer |
| K7b | Yol taraması riski Korsan için %30 → **%25**. | Lonca %20 kalır. | Developer |
| K7c | Kaçak satışından XP **ertelendi**. | K13 düzeltilip QA'dan geçtikten sonra yeniden karar. | — |
| K13 | Oyuncu üssünde kaçak satışı **kapatılır**; kara pazar (alım, kayıt sildirme) yalnız Kara Liman ana istasyonunda çalışır. | Fiyat, ceza ve ödül değerleri değişmez. | Developer, QA |
| K14 | Kokpit modeli kalıcı olarak yüklenemezse oyuncuya durum bilgisi gösterilir (Ayarlar veya tanı paneli satırı). | Sessiz yeniden deneme sürer; çizim kokpitine dönüş yok. PR #28 birleştikten sonra. | Developer |
| K15 | Yük Devi kokpiti **PRODUCTION başlasın**. | Kapı 2 (teknik) ve Kapı 3 (entegrasyon) onayları ayrıca alınır. | Asset Factory |
| G-2 | Developer oturumu yalnız `claude/bold-bardeen-oqf73o` dalına push edebiliyor: işler bu dalda sırayla, aynı anda tek açık PR, her PR birleşince dal `main`'den tazelenir. | G-1 kuralının uyarlaması. | Developer |

## 2026-11-20 (3) — Ekip yapısı

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K16 | Aktif ekip 2 ajan: **Lead Developer** (HOD + Developer + QA + Game Design, ana oturum) ve **Asset Factory** (bağımsız 3D uzmanı). | QA Engineer, Game Designer ve Developer oturumlarına yeni görev atanmaz; oturumlar silinmez (Mehmet'in son onayına kadar). Açık PR, dal ve dosya silinmez. Gereksiz paralel oturum açılmaz; işler ana oturumda sırayla yürür. Rütbe, XP ve kredi onay kuralları aynen geçerli. | Tümü |

## 2026-11-20 (4)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K17 | PR'ları Lead Developer açar, **Mehmet elle birleştirir**. | Lead Developer hiçbir PR'ı birleştirmez. | Lead Developer |
| K18 | Pasif oturumlar (Developer, QA Engineer, Game Designer) **silinmeyecek**. | Yeni görev yok. | — |
| K19 | Asset Factory'nin Yük Devi Kapı 1 kayıt komutuna izin verildi. | Kayıt geçti (r007 visual_approved); PRODUCTION başladı. | Asset Factory |
| K12b | Aşama 1: **A bölge tablosu ve B hedef renkleri onaylandı.** C devriye karar mantığı için önce tasarım notu hazırlanacak, karar Mehmet'te. D taraf unvanları C'den sonra planlanacak. | Rütbe, XP ve kredi değerleri değişmez. | Lead Developer |

## 2026-11-20 (5)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K20 | **Aşama 1-C onaylandı:** devriye akışı (tespit → çağrı → uy/kaç → tarama ya da takip → saldırı) ve bölge tablosu tasarım notundaki gibi. **Rüşvet** girsin; ücreti Lead Developer ekonomiye uygun belirler. **Tüccar kaçışı** ve korsan selamı aynı pakette. | Rüşvet: yalnız Korsan, `max(150, kaçak × 45 + aranma × 120)` kredi. Kaçak yakalanma kaybına (mal + birim başı 60 ceza + aranma) yakın, taramadan biraz ucuz. Tarama oranları, el koyma ve ceza değişmez. | Lead Developer |
| K21 | Yük Devi r008 beğenildi; **Kapı 2 henüz onaylanmadı**: sağ ve sol dikmeler inceltilecek. | Diğer her şey aynı. | Asset Factory |
| — | PR #32 yalnız ilk commit'le (K13) birleşti; kalan 8 commit PR #33'e taşındı. | — | Lead Developer |

## 2026-11-20 (6)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K22 | Yük Devi r009: Kapı 2 (teknik) onayı verilmişti, ama oyunda **görsel olarak Şahin'in çok gerisinde** (düz yüzeyler, detay ve malzeme yok) bulundu. Oyuna eklenme geri alındı; **r010 revizyonu** (panel derzi, bulon, uyarı şeritleri, 3-4 malzeme, anahtar blokları) istendi. | Dikme inceltmesi aynen kalır. Görsel onay yeniden Mehmet'te. | Asset Factory |
| K23 | Kokpit siluet QC ölçütü 1 px toleranslı yapıldı; eşik Kaşif, Şahin, Yük Devi ölçümleriyle kalibre (FAIL > %0,4, WARN > %0,25). Eski ölçüt raporda bilgi olarak duruyor. | Ölçüm artefaktı düzeltmesi; kalite eşiği düşürülmedi. | Asset Factory |
| K24 | Model politikası: varsayılan Sonnet; Opus yalnız Mehmet onayıyla. **PR "hazır" denince birleştirilir; hazır denen PR'a commit eklenmez.** **Bir model oyuna girmeden önce Kaşif ve Şahin ile yan yana ekran görüntüsüne bakılır ve Mehmet'e gösterilir** (yalnız ölçüm yetmez). | — | Tüm ekip |
| K25 | **Sprint 2 başladı.** Ana görev Bölüm 6'ya yeni son adım: **Kadim Kapı'nın Bekçisi** (Ankora). Ödül yalnızca rozet; kredi, XP, parça yok. Mevcut öldürme ödülü (normal düşman bounty'si) geçerli. `save.boss`'a yazılmaz, ayrı bayrak `save.bekci`. Korsan dahil herkese düşman. | Ekonomi değerleri değişmedi. | Lead Developer |

## 2026-11-20 (7)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K26 | **Ana görsel referans artık Kaşif** (oyun içi onaylı 3B kokpit). Yük Devi r012 ve **Şahin r013** (yeni revizyon) Kaşif düzeyine çekilecek: pişirilmiş AO, kir, aşınma, derin panel yüzeyi. | Şahin r012 donmuş ve oyunda; r013 ayrı aday, Mehmet'in görsel onayına kadar oyundaki dosyalara dokunulmaz. Yük Devi r010 ve r011 görsel olarak reddedildi. | Asset Factory |
| K27 | Kokpit **cam denemesi**: Şahin kopyasında 3 varyant (camsız, hafif, belirgin), yalnız görsel kıyas. | Oyuna girmez; beğenilirse yayma ayrı onay. | Asset Factory |

## 2026-11-20 (8)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K28 | Sprint 3 başladı (Lead Developer, onay gerektirmeyen işler): **Aşama 1-D taraf unvanları** (zincir ilerlemesinden türetilir, ekonomi yok), hangar animasyonu kare hızından bağımsız (120 Hz hatası), oyuncuya ham hata metni yerine sade uyarı (ayrıntı yalnız `?tani=1` ve test kaydında), yaklaşma yazısı 3B kokpitte üst orta kısma taşındı. | Rütbe, XP, kredi değişmedi. | Lead Developer |

| K29 | Kokpit **cam hissi oyun tarafında** (Mehmet: "yeterli"): pencere alanında hafif soğuk pus perdesi + güneşe bakınca ışıma; varsayılan açık, `?cam=0` ile kapanır. Asset Factory'nin model içi cam yüzeyi denemesi (K27) kapatıldı: referansın yaptığı şey yüzey değil, atmosfer. | Kokpit modellerine dokunmaz, tüm gemilere uygulanır, ek çizim çağrısı yok. | Lead Developer |

## 2026-11-20 (9) — "Evet, ayarla": ekonomi ve unvan görevleri

Mehmet: "Evet ayarla, sonra da diğer işlere devam et." Değerler Lead Developer tarafından belirlendi; itiraz edilirse geri alınır.

| ID | Karar | Değer / kısıt | Ajan |
|---|---|---|---|
| K30 | **Başlangıç kargosu 12 → 16** (Game Designer önerisi 16-18; alt uç seçildi). | Gemi katsayısıyla çarpılır: Kaşif 16, Şahin 11, Yük Devi 32, Hayalet 19. Yetenek ve mürettebat eklemeleri aynı. Sefer geliri yaklaşık +%33 (erken oyun). | Lead Developer |
| K31 | **Kaçak satışından XP: birim başına 5** (Designer önerisi 6; biraz kısıldı). | Yalnız gümrüklü istasyonda satışta (üste satış zaten kapalı). Saatte yaklaşık 450-560 XP; yalnız kaçakla Usta Pilot yaklaşık 5-6 saat. Rütbe eşikleri değişmedi. | Lead Developer |
| K32 | **Unvanla açılan özel görevler, 2. kademe**: Filo "Uzak devriye", Korsan "Pusu" (istasyondan 3 km ötede N düşman), Lonca "Toplu sipariş" (28-40 birim). 3. ve 4. kademe sonra. | Panodaki ikinci teklifin yerine geçer; ödül formülleri mevcutlarla aynı; yeni değer yok. | Lead Developer |
| K33 | **"Pilot Kütüğü" → "Başarımlar"** olarak yeniden adlandırıldı (Mehmet: "kütük nedir ya"). Başarımlar bölümü gizlenmez, varsayılan kapalı kalır. Yeni oyuncuda **yan görev panosu ilk ana görev adımı alınana kadar kapalı** gelir. Köşe izleyicisi zaten yalnız ana görev adımını ve aktif yan görevleri gösteriyor (değişiklik gerekmedi). | Ekonomiye dokunmaz. | Lead Developer |
| — | **Yetenek sıfırlama zaten var** (300 kredi + harcanan puan başına 100). Game Designer'ın "sıfırlama yok" bulgusu yanlıştı; yeni iş yok. | — | — |

## 2026-11-20 (10)

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K34 | **Başarım ve unvan bildirimleri** (Lead Developer, onay gerektirmeyen): rozet kazanılınca toast + ses; unvan atlayınca toast + tarafın kısa telsiz mesajı. Bildirimler sıraya konur. | Açılıştan 8 sn sonra mevcut seviyeler sessizce kaydedilir (eski oyunculara bildirim yağmaz). Ekonomi yok. | Lead Developer |
| K35 | Unvan görevleri **3. ve 4. kademe ertelendi**: eskort mevcut sinyal sistemiyle, patron avı mevcut patron ödülüyle çakışıyor (yeni gelir kapısı riski). QA'nın bulut zaman damgası ve `saveWorld` bulguları yeniden değerlendirildi: gerçek ilerleme kaybı riski düşük, düzeltme yapılmadı. | Gerekirse sonra, Mehmet onayıyla. | Lead Developer |

## 2026-11-20 (11) — "Onay gerektirenleri de yap, ben kontrol edip onaylarım"

Mehmet blanket izin verdi; ekonomiye dokunan her madde PR'da kırmızı uyarıyla işaretlenir, onay PR incelemesinde.

| ID | Karar | Değer / kısıt | Ajan |
|---|---|---|---|
| K36 | **Yeni pano görev türleri** (Game Designer önerisi): "Keşif" (bu sistemde N yeni bölge karesi, N = 25-45, ödül 7 × N kredi, 3 × N XP) ve "Kargoyu doldur" (100 kredi, 40 XP). Teklif sayısı değişmez; 'kaya' ya da 'ziyaret' teklifinin yerine %60 olasılıkla geçer. | Ödüller mevcut aralıkta (150-450 / 100); **yeni gelir değil, yer değiştirme**. Yeni sayaç yok (mevcut keşif ve kargo). | Lead Developer |
| K37 | **Derin sinyal "Kadim yankı"** (Designer: hikâye sonrası hedef). Yalnız derin kuşakta (üsten > 12,6 km) çıkan sinyal: 5 muhafız (2 brute, 2 reaver, 1 raider). Ödül: **450-750 kredi** (× sistem ödül çarpanı) + 3 levha + 2 devre kartı + 1 enerji hücresi + 12 cevher. | **EKONOMİ ETKİSİ VAR.** Karşılaştırma: Korsan kampı 300-520 kredi + 2 levha + 1 devre. Derin sinyal ≈ 1,5 kat; riski de yüksek. Ağırlık 2 (kamp ile aynı). Rütbe ve XP formülleri değişmedi. | Lead Developer |
| K38 | **Ölüm bedeli üst sınırı (EKONOMİ, Mehmet incelemesi bekliyor).** Bedel kredinin %10'u, en az 50; artık **en fazla 2000** (eskiden sınırsız: 500k kredide 50k kayıp). | **Onaylandı** (Mehmet, 2000 üst sınırı korunur; PR #39) |
| K39 | **K37 toplam kazanç analizi (değer DEĞİŞMEDİ).** 5 muhafızın öldürme ödülleri sistem çarpanıyla ölçeklenir (korsan başına 90-160 × bounty; Filo itibarı bonusu ayrıca). Toplam ortalama kredi: Ankora ≈ 1225 (görev 600 + gemiler 625), Kızıl ≈ 1845, Buzul ≈ 1547, Zümrüt ≈ 2806. Karşılaştırma: Ankora'da 5 gemilik "av" görevi ≈ 1175. Mehmet'in ön önerisi 350-600 ortalama toplamı Ankora'da ≈ 1100'e çeker (av görevinin altına). Nihai değer Mehmet'te | Analiz sunuldu |
| K40 | **İstasyon bülteni** (Game Designer P3). İstasyona yanaşınca başlık yanında tarafa göre tek satır: Filo Bülteni, Lonca Haberleri, Kara Liman Dedikodusu. Tehdit düzeyi, aranma ve unvana göre seçilir. Yalnız bilgi: kredi, XP ve kayıt alanı yok. K36 ve K37 Mehmet tarafından kabul edildi, K37 ödülü 450-750 olarak kaldı | Önerildi (1.63.0) |
| K41 | **Zincir telsiz sahnesi** (Game Designer: taraf zincirine telsiz sahnesi). Taraf zincirinin 1., 3. ve 5. adımı tamamlanınca tarafın telsizinden kısa mesaj (3 taraf × 3 adım = 9 satır). Çift adımlar zaten unvan mesajı verir. Yalnız metin; ödül, kredi, XP yok | Önerildi (1.63.1) |
| K42 | **Hesap açma hatası düzeltmesi.** Doğrulama e-postası, dönüş adresi Firebase'de yetkili değilse (`unauthorized-continue-uri`) reddediliyordu; hesap açılmış olduğu için oyuncu "Bir sorun oldu" görüyor, tekrar denince "zaten hesap var" alıyordu. Artık e-posta adressiz yeniden denenir; yine olmazsa "doğrula" ekranına geçilir ve yeniden gönderme sunulur. Eksik Türkçe hata metinleri eklendi. Ekonomi/kayıt verisine dokunmaz | Uygulandı (1.63.2) |
| K43 | **Oyunu sıfırla** (Mehmet isteği). Ayarlar > Kayıt bölümünde düğme; açıklama + "SIFIRLA" yazma onayı (yanlış yazıda silmez). Yerel kaydı siler, hesap açıksa buluttaki kaydı da siler; hesap oturumu ve ayarlar (ses, kalite) kalır. Sıfırlama sırasında eski durumun buluta geri yazılması engellendi. Silme geri alınamaz; ekonomi değeri değiştirmez | Uygulandı (1.63.3) |
| K44 | **Şahin r014 ve Yük Devi r015 kokpitleri oyunda.** Mehmet Kapı 1 onayı ("Kapı 1 Onaylıyorum", Yük r015 "Onaylıyorum"). Şahin: r012 GLB'si r014 ile değişti (ekran köşeleri ve sırt aynı; yan anahtarlar azaltıldı, ışıksız, koltuk, derinlik). Yük: `CK3.yuk` yeniden eklendi (RADAR 1,73:1; orta dikme yok; sırt r015 alfa maskesinden). Teslim paketi: `tools/asset_factory/deliveries/{sahin_cockpit/r014,yuk_cockpit/r015}`. Ekonomiye dokunmaz | Uygulandı (1.64.0) |
| K45 | **Hayalet 3B kokpit r001 oyunda.** Mehmet konsept ve önizleme yönünü onayladı ("dürüst eksikleri tamamla"); production teslimi oyuna `CK3.hayalet` ile eklendi. RADAR 2,80:1, HUD %9,0. Kapı 1 görsel kararı sabaha bekliyor; beğenilmezse tek commit geri alınır. Ekonomiye dokunmaz | Uygulandı (1.64.1) |
| K46 | **Başarım rozet çizimleri oyunda** (Asset Factory, 10 rozet × 3 kademe). Başarımlar listesinde her satırın başında kademeye göre rozet; kilitliyken soluk gri; yalnız görünüm, sayaç ve ödül yok. Çevrimdışı paket listesi düzeltildi (Hayalet GLB'leri eksikti; liste `git ls-files` kullandığı için yeni dosyalar önce `git add` edilmeli) | Uygulandı (1.65.0) |
| K47 | **Hayalet r003 oyunda (r001 yerine).** Mehmet r001'i görünce: sorunları çöz, derinlik hissi yok, ekran yerleşimini beğenmedi; tur hakkı açık kararıyla genişletildi. r003: büyük/içe açılı ekranlar (RADAR 2,66:1), 3 kademeli konsol, oluklu kemerler, koyu altıgen, HUD %7,5. `CK3.hayalet` q ve sırt yeni teslimden. Kapı 1 görsel kararı sabaha bekliyor. Ekonomiye dokunmaz | Uygulandı (1.65.1) |
| K48 | **Kaşif ekranları %7 büyütüldü** (Mehmet: "çerçevesine göre ufak kaldı"). `CK3.kasif.qS = 1.07`, canlı ekran dörtgenleri merkezden ölçeklenir; model değişmedi. Hayalet r004 (sırt hafif, katmanlı derinlik, ekranlar bir tık küçük) Asset Factory'de. Ekonomiye dokunmaz | Uygulandı (1.65.2) |
| K49 | **Hayalet r004 oyunda (r003 yerine).** Mehmet'in 2. geri bildirimi: sırt hafif, Kaşif kadar katmanlı derinlik, ekranlar bir tık küçük, neon hizası. r004: sade sırt, 3 katlı panel, ekran+çerçeve %7 küçük, ekran altı neon oturdu, HUD %7,3. Direk ve kemer neonları hâlâ kopuk. Ekonomiye dokunmaz | Uygulandı (1.65.3) |
| K50 | **Ölüm bedeli yenilemeyle atlatılamaz** (ROADMAP B-11; Mehmet: "onay bekleyen işlere başla"). Gemi parçalanınca kayıtta `dp` bayrağı yazılır; "Canlan" ödenince silinir. Ekran açıkken sayfa yenilenirse açılışta bedel (aynı kural: %10, en az 50, en fazla 2000) alınır ve bildirim gösterilir. **EKONOMİ:** ölümden kaçınma yolu kapandı; normal oyuncuya etkisi yok, yalnız yenileyerek bedeli atlayanlara | Uygulandı (1.66.0) |
| K51 | **`game.js` modülerleştirme, 1. adım: veri ayırma** (B-09; Mehmet: "onay bekleyen işlere başla"). 300 KB ses verisi (`js/data_ses.js`) ve gemi/istasyon şekil tabloları (`js/data_gemi.js`) `game.js`'ten ayrıldı (1,50 → 1,14 MB). Veri birebir aynı (karşılaştırma betiğiyle doğrulandı); yükleme sırası: veri dosyaları, sonra `game.js`. Oyun mantığı ayrılmadı; daha ileri bölme yüksek risklidir ve ayrı onay ister. Ekonomiye dokunmaz | Uygulandı (1.66.1) |
| K52 | **Hayalet r006 oyunda (r004 yerine; Hayalet kapandı).** Mehmet: "sorunları çöz" (neon hizası, koyu altıgen). r006: neonlar kenar eğrisini izliyor (probe: 12 parça, sorunlu 0), sade koyu dikiş, altıgen daha koyu ve alçak, HUD %7,3. Altıgen hâlâ seçilebiliyor. Ekonomiye dokunmaz | Uygulandı (1.66.2) |
| K53 | **Hayalet Kapı 1 ONAY + varlık programı.** Mehmet Hayalet r006'yı kabul etti (tek istek: dikmeleri biraz daha gerçekçi, r007). Aynı mesajda oyun içi TÜM diğer varlıkların (NPC gemileri, evrenler, gökyüzü, kapılar vb.) kokpitler kadar gerçekçi yenilenmesini istedi. Önce denetim ve program (`docs/ASSET_PROGRAMI.md`), üretim Mehmet öncelik onayından sonra. Ekonomiye dokunmaz | Onaylandı / denetim başladı |
| K54 | **Kaşif yan ekranlar bir tık daha büyük** (Mehmet: "çok küçük duruyor"). `CK3.kasif.qS = [1.15, 1.07, 1.15]` (sol, orta, sağ; önce hepsi 1,07 idi). Model değişmedi. Ekonomiye dokunmaz | Uygulandı (1.66.3) |
| K55 | **Hayalet r007 oyunda (Kapı 1 onaylı, dikme gerçekçiliği).** r006'nın üstüne yalnız direk malzemesi/pahı/cıvata/derz. `CK3.hayalet` q aynı, sırt 4 noktada 3 px farklı (pah yüzünden). Ekonomiye dokunmaz | Uygulandı (1.66.4) |
| K56 | **Varlık yenileme: sanat dili korunur, Dengeli Geliştirme, kontrollü prototip.** Mevcut gemi/istasyon/çevre çizimlerinin palet, siluet ve karakteristik detayları değişmez. Aşama 1 (asteroit + en sık 4 NPC + Ankora, 19 derleme) prensipte onaylı ama önce prototip (1 NPC, 1 asteroit türü, Ankora) ve gerçek iPhone/iPad ölçümü; kalan Aşama 1 ve Aşama 2+ ayrı onay bekliyor. Üretim henüz başlamadı. Ekonomiye dokunmaz | Onaylandı (planlama) |

## 2026-11-21 → 2026-11-28 (oturum özeti: varlık yenileme, GLB entegrasyonu, sanat yönü)

Not: K57–K66 bu oturumda Mehmet'in söylediklerinin özetidir; ayrıntı ve tarihler `DURUM_DEVAM.md` ve PR geçmişinde.

| ID | Karar | Kapsam / kısıt | Ajan |
|---|---|---|---|
| K57 | **Geliştirme duraklatıldı, öncelik varlık çizimleri** (11-21). 11-27'de Mehmet: "oyun kodu geliştirmesine devam et". | Çizim işleri (Şahin, NPC, hangar) öncelikli; kod işleri onaylı ve risksiz olanlarla sınırlı | Lead Developer |
| K58 | **3B model yükleyici varsayılan AÇIK** (1.68.0); iPad ve bağlam kaybı olan cihazda otomatik kapalı. Eksik/bozuk model → prosedürel kabuğa düşer. | Yalnız görünüm; ekonomi yok | Lead Developer |
| K59 | **Yük Devi ve Hayalet yeni dış modelleri oyunda (PR #63, #68).** Şahin bu PR'lardan çıkarıldı (eski kalır). Yük/Hayalet için sonra yalnız cila; **Kaşif kesinlikle değişmeyecek.** | Mehmet: "güzel duruyorlar, yükleyelim" | Lead Developer, Asset Factory |
| K60 | **Global sanat yönü reseti ONAYLANDI** (11-27): premium sinematik hard sci-fi; oyuncak/low-poly blok/jenerik uçak/rastgele parça kabul edilmez; her gemi ayrı silüet, mühendislik mantığı, malzeme kimliği; 50–150 m okunabilirlik. Üretim sırası: Şahin, Akbaba (raider), Kurt (brute), Yağmacı (reaver), korvet+ticaret, diğer NPC/özel, lider/patron. | Önce görsel sunum, sonra onay, sonra üretim; Mehmet'in dört başarısız görseli yalnız NEGATİF referans; olumlu referans panosu onaya sunulur | Asset Factory |
| K61 | **Teknik standart:** gemi başına GPU belleği ≤ 40 MB; **STD kademesi (≈12 MB: base 1024/normal 1024/ORM 512/emissive 256) oyun içi varsayılan** (mobil+masaüstü), HD (≈33 MB) yalnız hangar; `_m` sürümü kalkar. Mevcut AF teknik standartları ve QC korunur. | AF mevcut onaylı GLB, oyun kodu ve main'e dokunmaz; entegrasyon Lead Developer'da | Asset Factory, Lead Developer |
| K62 | **Şahin için konsept B (Çatal) seçildi** (A Mızrak, C Binici elendi). Şahin r005 (kanopi gömülü, ölçek ipuçları) üretildi; Mehmet 11-28: **"Şahin daha iyi, oyuna koyalım."** | `claude/stardrift-sahin-r005` (1.69.0) toplu merge sırasında; kırmızı kimlik/kanopi iç karanlığı küçük cila sonra | Lead Developer |
| K63 | **NPC'lerde onay sormadan ilerleme:** referansa (Starfield tarzı endüstriyel modüler gemi) en uygun konsepti AF seçer; Akbaba için konsept A (Çalıntı Çekirdek). AF revize ve üretimi yapıp gönderir; oyun içi kıyası Lead Developer yapar. NPC için gerçekçilik kontrol listesi (a–g) puanı zorunlu. | Oyuna alma kararı yine Mehmet'te (Kurt ve Yağmacı önerildi) | Asset Factory |
| K64 | **Hangar r7 yönü onaylı:** gri-çelik sade koridor, 6 istasyon paleti; eski iç donanım yeni koridor yüklenince gizlenir; modeller önyüklenir. **"Toplu merge yapacağız"**: #69 → sonda → ışık → Şahin. | PR'ları Mehmet birleştirir | Lead Developer |
| K65 | **Oyun içi gemi ışığı ve yüzey detayı denemesi** (Mehmet: "d'deki maddeleri deneyelim"): hangar gemisi gölge + üç noktalı ışık + ortam yansıması (yalnız masaüstü), normal harita/AO/anizotropi artışı. Dokunmatikte eski sade ışık. | Gerçek masaüstünde kare hızı ölçülmedi; kötü çıkarsa `window.__hgLux = 0` ile kapanır | Lead Developer |
| K66 | **Ekonomi:** hiçbir değer değişmedi (ölçüm ve belge aşaması). iPad hızı işi sona bırakıldı (#60 geçici). | Ekonomi değişikliği ölçüm ve onay ister | Lead Developer |
| K67 | **Geliştirme aracı: `@gltf-transform/cli` 4.5.1** Mehmet'in açık komutuyla `tools/asset_factory` içine kuruldu. Yalnız `devDependencies` eklendi; `three` 0.128.0 ve `gltf-validator` değişmedi. Oyun kodu (`js/`) ve `models/` etkilenmedi. | Aracın gerçek kullanımı (sıkıştırma, tekilleştirme) ayrı iş; Mehmet onayıyla yapılacak | Lead Developer |
| K68 | **Geliştirme aracı: Playwright (tarayıcı testi)** Mehmet'in onayıyla kök `.mcp.json` dosyasına eklendi. Oyunu tarayıcıda açıp ekran görüntüsü almak ve menülerin telefon yatay ekranına sığdığını kontrol etmek için. Oyun kodu değişmedi. Blender aracı bu dosyaya girmez (yalnız Mehmet'in bilgisayarında). | Tarayıcı indirmesi gerekirse önce Mehmet'e sorulur (diskte yer az) | Mehmet |

## Önceden geçerli olan kurallar
- Rütbeler: Çaylak 0 · Pilot 970 · Usta Pilot 2790 · Kaptan 5830 · Komodor 10780 · Efsane 18620 XP (`js/game.js` RANKS). Mehmet onayı olmadan değişmez.
- Kapı ücretleri 250 / 600 / 1200 kredi; taraf değiştirme 1200 XP + 4000 kredi + Dost itibar. Mehmet onayı olmadan değişmez.
- Asset Factory BUDGET MODE planı Mehmet tarafından onaylandı (Asset Factory'nin bildirimi).
| K69 | **Roket: güdümlü v2 alındı (Mehmet kararı 2026-11-29).** Dal `claude/lead-roket-guided-v2` (1.69.5, PR #76) esas alınır. Serbest roket eski resim (sprite) kalır. Diğer deneme PR #78 (`lead-roket-model`, 1.69.3) kapatılabilir. Birleştirme ve kapatma henüz yapılmadı. | Kayıt şeması, ekonomi etkilenmez; PR #76 main ile çakışıyor (index.html sürüm satırı beklenir), birleştirmeden önce çözülmeli | Mehmet |
| K70 | **Kayıt şeması ve ekonomi onayı (Mehmet, 2026-11-30):** oyun sonu E2 (Yeni Döngü) dahil kayıt şeması değişikliklerine ve ekonomi (rütbe, XP, kredi) değişikliklerine onay verildi. Her değişiklik kendi dalında, yedek ve geri alma yolu ile yapılır. | Bu kayıtla bir uygulama yapılmadı; ayrı iş olarak planlanır | Mehmet |
| K71 | **Roket testi (Mehmet, 2026-11-30):** Mehmet güdümlü 3B roketi test etti, "güzel" dedi. Kayıtta yalnız yazılım ekran kartı testleri var; gerçek cihaz testi yapılmadı. iPad'de 3B roket kapalı kalır. Serbest roket eski resim (K69). | Gerçek cihaz kontrolü Mehmet'te | Mehmet |
| K72 | **NPC renk paleti onayı (Mehmet, 2026-11-30):** `docs/NPC_RENK_ONERISI.md` önerisi onaylandı: düşman (Akbaba, Kurt, Yağmacı) koyu pas-kömür + koyu kırmızı; dost (devriye korveti) açık soğuk çelik + mavi; ticaret/sivil (kargo, tanker, kurye, madenci) kum-haki + kehribar. Oyuna alma ve uygulama ayrı iş. | Model renkleri AF'de, oyun tarafı (NPC_DEF) Lead'de uygulanacak | Mehmet |
| K73 | **Grafik ayarları (Mehmet, Yönetici aracılığıyla, 2026-12-04):** Telefon pil/ısınma için oyunun varsayılan davranışı DEĞİŞMEZ (kare hızı, piksel oranı, keskinleştirme, kenar yumuşatma 1.69.19'daki gibi). Bunlar Ayarlar > Grafik'te Düşük/Orta/Yüksek/Özel profilleriyle kullanıcı seçimine bırakılır. Varsayılan profil (14:45 kararı): telefon ve tablet Orta, masaüstü Yüksek; ilk açılıştan sonra kullanıcı seçimi kalıcı. Özel seçilince o anki değerlerle açılır; profil seçilince değerler profile döner. |
| K74 | **Gezegen dokuları ve atmosfer ışığı (Mehmet, Yönetici aracılığıyla, 2026-12-04):** AF gezegen dokuları v2 onaylandı: telefon/tablet 1024x512, masaüstü 2048x1024 (Veyra, Marzan, Buzay, Orrin v2; Lira ayı v1 yeni üretim). Kabartma (normal) dokusu iki tarafta da 1024 ve altı (AF önerisi). Gezegen çevresindeki yapay ışık (atmosfer kabuğu) yumuşatılacak, hacimli sis eklenecek, sahte parlama azaltılacak (1.69.26). |
| K75 | **Ekonomi önerileri kapandı (Mehmet, 2026-12-11).** Mehmet Game Designer'ın beş ekonomi önerisine onay verdi; kodda kontrol edildi, dördü zaten oyunda: üs geliri tavanlı (500/1200/2500, S1-06), görev ödülleri evren tehlikesine göre (S1-06), yetenek sıfırlama (300 + harcanan puan başına 100), ölüm bedeli %10, en az 50, en fazla 2000 (K38, K50). Kozmetik dükkan için kayda yeni alan gerekiyordu; Mehmet "dükkanı şimdilik yapma" seçti. | Kod, kayıt ve ekonomi değişmedi. Kozmetik dükkan ileride oyun sonu (E1) ile birlikte yeniden önerilebilir | Mehmet |
| K76 | **Oyun mekanikleri paketi (Mehmet, Yönetici aracılığıyla, 2027-01-01).** İlk paket onaylandı: 9 ateş öncesi uyarı, 13 ölüm ekranında ilerleme, 14 animasyon atlama, 3 kombo göstergesi (yalnız yazı, ödül yok). Ardından 2, 15, 16, 17 ve 5 "Lead uygun görürse" şartıyla onaylandı; değerleri Lead belirler, ödül artışı kabul, PR'da kırmızı uyarıyla yazılır. Lead kararı: 2 (dolu ambar primi +%5/+%10/+%15) ve 15 (kaçak yükte sürpriz: %30 parça, %12 +3 güdümlü roket, %3 +250 kredi) eklendi; 16 (oyunda yarış yok, kayıt alanı ister), 17 (ücra kapılar olarak zaten var) ve 5 (doğal bir durma anı yok; bekleyen seçim kayıt alanı ister) dışarıda. | Rütbe, XP, ölüm bedeli, fiyat tabloları değişmez; kayıt şeması değişmez; her madde ayrı commit (tek tek geri alınabilir) | Lead Developer |
