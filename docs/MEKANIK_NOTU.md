# Oyun mekanikleri: Stardrift'e uygunluk notu

Tarih: 2027-01-01 · Hazırlayan: Lead Developer · Kaynak: Mehmet'in gönderdiği 20 mekanik görseli ("Game Mechanics That Make Games Fun").
Taban: ana dal 1.69.42. Bu not yalnız inceleme; kod değişmedi.

Sabit kurallar: rütbe, XP, kredi ve kayıt şeması Mehmet onayı olmadan değişmez; ekonomi değerleri değişmez.
"Kayıt" sütunu: oyuncu kaydına (save) yeni alan gerekir mi.

## Özet: Yönetici ön değerlendirmesinin kontrolü

- **Doğru:** 9, 3, 13, 18 ekonomiye dokunmadan yapılabilir. 15 ve 2 ekonomi onayı ister. 17, 19, 20 ve 12 tasarım işi.
- **Eksik 1:** 14 (anında yeniden başlat) da hızlı ve ekonomisiz yapılabilir. Ölüm bedeli aynı kalır, yalnız 3,6 sn'lik birleştirme animasyonu atlanır.
- **Eksik 2:** 1, 11, 15, 18 ve 20 oyunda zaten kısmen var; yeni sistem değil, var olanın güçlendirilmesi.
- **Düzeltme 1:** 18 büyük ölçüde zaten var (savaş müziği, fırtına uyarısı, sakin kuşaklar). Kazanç küçük, sıraya sonra konmalı.
- **Düzeltme 2:** 3 yalnız sayaç olarak (görsel) ekonomisiz kalır. Komboya kredi veya XP çarpanı eklenirse ekonomi onayı gerekir.
- **Önerilen ilk paket (ekonomisiz, kayıt değişmez):** 9, 13, 14, 3 (yalnız sayaç). Tahmini iş: 1–2 gün, tek dal, tek sürüm.

## 20 mekanik

| # | Mekanik | Oyunda karşılığı | Kod etkisi | Telefon (yatay) | Ekonomi / kayıt | Öneri |
|---|---|---|---|---|---|---|
| 1 | Risk ve ödül | VAR: zengin kuşaklar, Zümrüt Sis (★★★, kristal), kaçak yük + devriye taraması, ölümde kargo kaybı ve %10 bedel | Yok | — | Yok | Var olan yeterli |
| 2 | Şansını zorla (kargo çarpanı) | YOK. Kargo doldukça satışta çarpan, ölürsen hepsi gider (kargo zaten ölümde sıfırlanıyor) | Orta: satış fiyatı (`stPrice`), HUD'da çarpan göstergesi | Kargo göstergesinin yanına küçük "x1,2" yazısı; sığar | **EKONOMİ ONAYI** (satış geliri değişir). Kayıt yok | Mehmet onayıyla, sonra |
| 3 | Kombo sayacı | YOK | Küçük: art arda kaya kırma / vuruş sayacı, HUD'da geçici yazı (~40 satır) | Nişangahın altında kısa yazı; dokunmatik düğmelerle çakışmaz | Yalnız görsel ise YOK. Ödül çarpanı eklenirse **EKONOMİ ONAYI** | İlk pakette, yalnız sayaç |
| 4 | Tam zamanlama | KISMEN: lazer ısınması var (başlıklarda `heat`) | Orta: ısınma tam soğuma anında bırakılırsa hızlı soğuma; ısı çubuğunda "tam an" bölgesi | Isı çubuğu küçük; bölge işareti ince kalmalı, yanlış dokunmayı cezalandırmamalı | Yok (savaş dengesi değişir) | Tasarım, ikinci paket |
| 5 | Üçten birini seç | KISMEN: görev panosu teklifleri, yetenek puanı | Orta: olay (`EV`) sonunda 3 seçenekli ödül kartı | 3 kart yatay ekrana sığar (~240 px genişlik) | Ödüller parça/kredi ise **EKONOMİ ONAYI**. Rütbe atlayınca seçim olursa **RÜTBE ONAYI** | Tasarım |
| 6 | Sinerji | KISMEN: 20 yetenek, lazer başlıkları, gemiler ayrı ayrı çarpan veriyor; aralarında bağ yok | Orta: yetenek çiftlerine ek bonus (ör. Soğutma + Plazma) | Yetenek ekranında küçük "bağ" simgesi | Savaş/kazı dengesi; kredi kazancını etkileyen bonuslar **EKONOMİ ONAYI** | Tasarım |
| 7 | Sert karşıtlar | KISMEN: Plazma gemiye sert, kayaya zayıf; güdümlü / serbest roket; korsan türlerinin dövüş tarzı | Orta: düşman türüne göre zayıflık (ör. kalkanlı korsana lazer zayıf, roket güçlü) + hedef kartında ipucu | Kilit kartında tek satır ipucu | Denge; kayıt yok | Tasarım |
| 8 | Tek kaynak iki kullanım | KISMEN: parçalar (enerji hücresi, devre, levha) geliştirmede kullanılıyor | Orta: enerji hücresini uçuşta harcayıp anlık kalkan/hız | Yeni düğme gerekir; telefonda düğme alanı dolu, menüden kullanım daha uygun | Parçalar ekonomi girdisi: **EKONOMİ ONAYI** | Sonra |
| 9 | Uyarılı tehlike (ateş öncesi şarj) | YOK: düşman ateşi anında geliyor (`npcShoot`, 0,45–0,55 sn arayla) | Küçük: ateşten ~0,35 sn önce burunda parlama + ekran kenarında yön oku; `npcShoot`'a bekleme | Parlama uzaktan da görünmeli (telefonda küçük gemi): sprite büyüklüğü mesafeyle ayarlanır | Yok. Zorluk hafif düşer; gerekirse isabet oranı aynı kalır | **İlk pakette** |
| 10 | Güç dalgası | KISMEN: Hızlan (boost) var; geçici güçlenme yok | Orta: anomali olayından kısa süreli "aşırı yük" (ateş hızı / kalkan) | HUD'da süre halkası; sığar | Savaş dengesi; kayıt yok | Tasarım |
| 11 | Geri dönüş yardımı | KISMEN: ölüm sonrası 30 sn ateşkes, Filo devriyelerinin yardımı, ölüm bedeline 2000 üst sınırı | Küçük: art arda ölümde daha uzun ateşkes / yakın devriye çağrısı | — | Ateşkes ekonomisiz. Bedel indirimi **EKONOMİ ONAYI** | Ekonomisiz kısmı ikinci paket |
| 12 | Daralan alan | KISMEN: Kızıl Geçit güneş fırtınası (sığınma zorunlu). Açık dünyada kalıcı daralma uymaz | Orta: yalnız olay olarak (ör. çöken anomali, 60 sn içinde çık) | Ekranda geri sayım + yön oku; sığar | Olay ödülü varsa **EKONOMİ ONAYI** | Tasarım, düşük öncelik |
| 13 | Çok yaklaştın (ölüm ekranında ilerleme) | YOK: ölüm ekranı yalnız bedeli ve canlanma yerini gösteriyor | Küçük: ölüm ekranına "kargo 14/16 doluydu", "görev 7/10", "patron canı %12 kaldı" satırları | Ölüm ekranı ortada; 2–3 kısa satır sığar, yazı tek tip | Yok | **İlk pakette** |
| 14 | Anında yeniden başlat | KISMEN: ölümden sonra düğme + 3,6 sn birleştirme animasyonu, sonra üsse kenetlenme | Küçük: "Atla" ile animasyonu kısaltma; bedel ve canlanma yeri aynı | Büyük tek düğme, başparmakla kolay | Yok (bedel aynı) | **İlk pakette** (Yönetici listesinde yoktu) |
| 15 | Sürpriz ödül (kasa) | VAR: kaçak yük konteyneri (koli, muhafızlı), olay ödülleri (parça, kredi) | Küçük–orta: kasadan rastgele içerik (parça / roket / nadir) | Açılış efekti + kısa yazı; sığar | İçerik değeri **EKONOMİ ONAYI** | Onayla |
| 16 | Hayaletle yarış | YOK; oyunda yarış yok | Büyük: rota kaydı, hayalet gemi çizimi, yeni kayıt alanı | Sığar ama içerik yok | **KAYIT ŞEMASI ONAYI** (en iyi süre) | Önerilmez (türe uymuyor) |
| 17 | Gizli kısayol | KISMEN: geçitler, hiper atlama; gizli yol yok | Orta: sis/kuşak içinde gizli geçit, bulunca haritaya eklenir | Haritada işaret; sığar | Bulunanları saklamak **KAYIT ŞEMASI ONAYI** (mevcut "görüldü" listesi kullanılırsa belki gerekmez, ayrıca bakılmalı) | Tasarım |
| 18 | Gerilim ve rahatlama | VAR: savaş müziği, fırtına öncesi uyarı, sakin kuşaklar, istasyon müziği | Küçük: savaş bitince "Tehlike geçti" + müzik yumuşak geçiş | — | Yok | Var olan büyük ölçüde yeterli; küçük ek sonra |
| 19 | Araçla açılan alan | KISMEN: Lonca/Kara haritaları itibarla açılıyor; "kapı" yeteneği var | Orta–büyük: belirli araçla girilen bölge (ör. sis tarayıcısıyla derin sis) + AF görselleri | Sığar | Yeni araç satışı **EKONOMİ ONAYI**; açık bölgeler zaten kayıtta (`open`) | Tasarım, AF ile |
| 20 | Çarpışan sistemler | VAR: Zümrüt sis korsanlardan gizler, Kızıl fırtınada kaya/gezegen arkasına sığınma, Buzul buz kuleleri çarpınca geri iter | Orta: etkileşimleri birbirine bağlama (ör. sis içinde fırtına etkisi azalır, buz kayası lazerle ısınınca kırılgan) | — | Yok (kazı hızı değişirse dolaylı ekonomi: kontrol gerekir) | Tasarım |

## Önerilen sıra

1. **İlk paket (ekonomisiz, kayıt değişmez, 1 sürüm):**
   - 9: ateş öncesi uyarı.
   - 13: ölüm ekranında ilerleme.
   - 14: animasyonu atlama.
   - 3: yalnız sayaç.
   - Her biri telefonda ve masaüstünde önce/sonra kanıtıyla, QA'dan geçecek.
2. **Mehmet onayı gerekenler:** 2 (kargo çarpanı) ve 15 (kasa içeriği) ekonomi; 16 ve 17 kayıt. Önce öneri metni, sonra karar.
3. **Tasarım (Yönetici + Mehmet):** 4, 5, 6, 7, 10, 12, 17, 19, 20. 19 için AF görseli gerekir.
4. **Önerilmeyen:** 16 (oyunda yarış yok).

## Açık sorular (Mehmet)

- İlk paket (9, 13, 14, 3) başlasın mı?
- Kombo yalnız gösterge mi kalsın, yoksa küçük bir ödül de versin mi? Ödül verirse ekonomi onayı gerekir.
- Kargo çarpanı ve kasa içerikleri için öneri hazırlayayım mı? Bu yalnız metin olur, kod değişmez.
