# NPC renk önerisi: dost, düşman, ticaret (2026-11-29)

Durum: **ÖNERİ.** Oyuna alınmadı; oyun kodu ve NPC modelleri değişmedi. Alma kararı Mehmet'te.
Dal: `claude/npc-renk-onerisi`. Kıyas görüntüleri: `docs/npc_renk_kiyas.jpg`, `docs/npc_renk_uzak_gri.jpg`.

## 1. Neden gerekli
AF r2 teslimindeki 8 NPC türünün hepsi aynı gri gövde ve turuncu yama boyasında. Uzaktan hangisinin dost, düşman ya da tüccar olduğu renkten anlaşılmıyor. `docs/` ve Asset Factory klasörlerinde bu konuda yazılı bir renk önerisi yoktu; bu belge sıfırdan yazıldı.

## 2. Hangi tür hangi grupta (oyun kodundan, `js/game.js` `NPC_DEF`)
| Grup | Türler (oyundaki rol) | Not |
|---|---|---|
| Düşman | Akbaba `raider`, Kurt `brute`, Yağmacı `reaver` (rol `pirate`) | Patron/lider (`leader`, korsanL) bu önerinin dışında; en sona bırakılmış iş |
| Dost | Devriye korveti `corvette` (rol `patrol`) | Oyunda "dost" yalnız devriye; Filo/Lonca tarafında korsan düşman, devriye/kargo/madenci dost (`rel()` açıklaması) |
| Ticaret / sivil | Kargo `cargo`, Tanker `tanker`, Kurye `courier` (rol `trader`) + Madenci `mining` (rol `miner`) | Madenciyi ayrı grup yapmadım: sivil, silahsız, ticaretle aynı davranış ailesi. İstenirse yalnız vurgusu değişebilir |

Bulunamayan: oyunda "dost NPC" diye ayrı bir tür yok. Dost = devriye (ve oyuncunun eskort gemileri, bunlar da aynı türlerden).

## 3. Palet (tek palet kuralı)
Tek palet: ortak bir nötr çelik ailesi + oyunun mevcut arayüz renklerinden türeyen üç vurgu ailesi. Gövde koyuluğu gruba göre kademeli (açık, orta, koyu); böylece renk yanında gri tonda da ayrım var.

| Grup | Ana renk (gövde) | Vurgu (yama, burun, tank, çerçeve) | Işık / emissive (nav, motor) | Gerekçe |
|---|---|---|---|---|
| Dost (devriye) | `#A9B7C4` açık soğuk çelik | `#2F93D8` mavi | `#7FD8FF` (Yıldız Filosu rengi, oyunda var) | En açık gövde: uzakta en çok ışık yansıtan, "düzen" izlenimi. Mavi, arayüzdeki dost işaretiyle (`#6cc4ff`) aynı aile |
| Ticaret / sivil | `#8E8672` sıcak kum-haki | `#E2A53B` kehribar | `#FFC477` (Tüccar Loncası rengi, oyunda var) | Orta parlaklık; sıcak ton "iş gemisi/tulumu" okutur. Kehribar zaten arayüzde "av/ticaret" rengi (`#ffb454`) |
| Düşman (korsan) | `#5A4E52` pas-kömür | `#C8323F` koyu kırmızı | `#FF6B8A` (Korsan Birliği rengi, oyunda var) | En koyu gövde, sert silüt; kırmızı, arayüzdeki düşman işaretiyle (`#ff5a6e`) aynı aile. Vurgu `#E0344A`'dan koyu tutuldu: parlak kırmızı blok oyuncak gibi duruyordu |
| Ortak (hepsi) | Cam/pencere `#FFEBD0` sıcak beyaz, küçük alanlı; nav lambası grup ışık rengiyle | | | Pencere vurgu renkleriyle karışmasın diye nötr |

Kural önerisi: vurgu en çok gövde yüzeyinin %15-20'si; gövde yüzeyi çizgili/aşınmış kalsın, düz boya olmasın (hard sci-fi, oyuncak değil).

## 4. Gri ton ve renk körlüğü kontrolü (ölçüm)
Yöntem: renkler CIE L* (açıklık) ve CIE Lab farkı dE ile ölçüldü; renk körlüğü Machado (2009) matrisleriyle benzetildi (protan = kırmızı körlüğü, deutan = yeşil körlüğü). dE 20'nin üstü rahat ayırt edilir sayıldı.

| Karşılaştırma | Açıklık farkı (gri) | dE normal | dE protan | dE deutan |
|---|---|---|---|---|
| Gövde: dost - ticaret | 18 | 27 | 27 | 27 |
| Gövde: dost - düşman | 39 | 41 | 40 | 39 |
| Gövde: ticaret - düşman | 22 | 26 | 24 | 24 |
| Vurgu: dost - ticaret | 13 | 106 | 101 | 108 |
| Vurgu: dost - düşman | 13 | 97 | 60 | 81 |
| Vurgu: ticaret - düşman | 26 | 62 | 55 | 35 |

Sonuç:
- **Gövde, her üç görüşte de ayrılıyor** (tüm dE 24 ve üstü). Gri sıra sabit: dost (açık) > ticaret (orta) > düşman (koyu). Görselde gerçek gemi piksellerinin ortalama parlaklığı: dost 0,67; ticaret 0,51-0,56; düşman 0,31-0,34 (önceki hâl hepsi 0,35-0,41, yani gri tonda ayrılamıyordu).
- **Vurgu gri tonda zayıf** (açıklık farkı dost-ticaret ve dost-düşman 13). Vurgu yalnız renk ipucu sayılmalı; gri/renk körü okuma gövdeye dayanıyor. Renk körlüğünde en yakın çift ticaret-düşman vurgusu (deutan dE 35): hâlâ ayrı, ama gövde farkı da işe yarıyor.
- **Risk:** düşman gövdesi koyu. 32 px (çok uzak) boyda gri tonda en sönük grup düşman; ışıklı oyun sahnesinde daha da koyulaşabilir. Önlem: nav/motor ışığı `#FF6B8A` emissive olsun ve düşman albedo'su `#5A4E52`'nin altına inmesin. Önceki NPC kıyasında (DURUM_DEVAM bölüm 3) "ticaret ve korvet uzakta koyu" bulgusu vardı; bu öneri korveti belirgin açığa, ticareti orta tona çekiyor, ama oyun içinde doğrulanmadı.

## 5. Kıyas görüntüleri ve sınırları
- `docs/npc_renk_kiyas.jpg`: AF r2 teslimindeki yan görünüş görüntüleri: solda önce, sağda önerilen palet. Soldaki hepsi gri-turuncu.
- `docs/npc_renk_uzak_gri.jpg`: aynı karma filo (sırayla Akbaba, Devriye, Kargo, Kurt, Kurye, Tanker, Yağmacı, Madenci) 150, 64 ve 32 piksel genişlikte; her boyda renk, gri ton, protan, deutan; en altta "önce" hâli (renk + gri, 64 px).

**Bunlar benzetim, oyun içi görüntü değil.** Teslimdeki hazır PNG'lerde gri gövde piksellerinin yerine grup gövde rengi, turuncu yama piksellerinin yerine grup vurgusu koyuldu (gölgeleme korundu). Gerçek malzeme (ORM, emissive, oyun ışığı, gölge) ve gerçek kamera yok. Piksel genişlikleri gerçek 50-150 m mesafeye kalibre edilmedi, yalnız "yakın/uzak" sırası içindir.

## 6. Oyuna alınırsa nasıl (yalnız not, yapılmadı)
- NPC GLB'leri henüz oyunda yok; oyunda eski resimli (sprite) NPC'ler ve korsanlarda `tint: 0xf4e8e4` çarpanı var. Gövde+vurgu rengini çarpanla vermek turuncuyu kırmızıya çeviremez; doğru yol AF'nin dokuyu (albedo atlası) üç grup için r3'te bu paletle üretmesi, ya da gövde/vurgu maskesi (ayrı malzeme) ile oyunda renk atamasıdır. Karar Lead Developer + Mehmet.
- **Çakışma:** Ziyaretçi tüccarlar (VOR `#6fe3c8`, KRB `#ff9a5a`, SYX `#b99cff`, `CIVS`/`civTint`) gemi malzemesine `uTint` çarpanı uyguluyor. Ticaret palete bu çarpan binerse kehribar/kum ton kayar (özellikle SYX mor). Ziyaretçileri öneri dışında bırakmak ya da çarpanı hafifletmek gerekir.
- Arayüz işaretleri göreli renk veriyor (`rel()`: düşman kırmızı, av kehribar, dost mavi); Korsan tarafında korsanlar "dost", ticaret "av" görünür. Gövde rengi grup kimliğidir, ilişki değil; Korsan oyuncu için "koyu kırmızı gemi = mavi işaret" olması kasıtlı ve tutarlı kabul edildi, ama Mehmet bakmalı.

## 7. Yapılamayanlar
- **Oyun içi görüntü alınamadı:** bu ortamda Playwright (tarayıcı) aracı yok; oyun açılmadı.
- `work/npc_<tür>/r005` yerelde yok; yalnız `deliveries/npc_hard_r2` (dal `claude/asset-factory-npc`, `git show`) hazır PNG'leri kullanıldı. GLB dosyaları açılıp yeniden çizilmedi.
- Gerçek cihazda ve gerçek ışıkta okunabilirlik test edilmedi.
