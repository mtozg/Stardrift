# Hangar (Ankora) uyum önerisi — revize 2: KAPI DİLİ koridora birebir (YALNIZ ÖNERİ)
Dal: claude/af-hangar-uyum-2 (origin/main'den). Model/kod değişikliği yok, oyuna alma yok, PR yok. Önceki tur: claude/af-hangar-uyum (A+B+C; "beğenildi, birleştirilebilir").
Mehmet: "kapıda görülen istasyona özel tasarım koridorlarda da olmalı: gunmetal ton, amber lambalar, uyarı şeridi, kaburga ritmi; renk ve ışık hatları kapıyla aynı tonda."
## Kapı dilinin ölçümü (assets/img/xdoor_ankora.webp, 1600×994, küme analizi)
Gövde: sıcak koyu gunmetal #1D1C18 (%28), #0F0F0C (%25), #2C2A24 (%24), #3D3B35 (%13), açık #5A564D (%6); kahve-amber #583D22 (%3); pirinç #9E8961 (%1); amber lamba ≈ #D7B258; uyarı sarısı ≈ #B58A41. Yani kapı SICAK koyu gunmetal + amber/pirinç; mevcut r7 koridor ise SOĞUK açık gri (uyumsuz).
## Öneri D (A + B + C zemin işaretleri, kapı paletiyle)
- Duvar kaplaması #2C2A24 (gunmetal), panel dolgusu iki ton (#2C2A24/#3D3B35), kaburgalar #1D1C18; kaburga ritmi: segment başına 4 (7,6 m / 4 = 1,9 m) — kapıdaki 4'lü panel modülünü izler (yaklaşık; kapı panelini ölçerek birebir hizalamak onay sonrası).
- Işık hatları: kapıdaki gibi amber (#D7B258) küçük lambalar her kaburga arasında iki sıra; pirinç (#9E8961) üst ve alt şerit çizgisi; camgöbeği çizgiler KALDIRILDI (kapıda yok).
- Uyarı şeridi: tavan-duvar birleşiminde sarı (#B58A41) / koyu (#1D1C18) bloklar (kapı başlığındaki şerit gibi); zemin iniş pedi işaretleri aynı sarı/koyu.
- Ölçek ipuçları (B): numaralı bakım kapakları (pirinç rakam), pirinç korkuluk, zemin kablo kanalı.
Dosyalar: karsilastirma_2.png (sol üst mevcut koridor, sağ üst Öneri D; sol alt mevcut kapı yakın plan = referans dil, sağ alt D duvar yakın planı; alt şeritte ölçülen palet), before_/D_ {corridor,door,wall}.png, hangar_prop2.py (taslak üretici).
## Dürüst sınırlar
- Görüntüler Blender önizlemesi (nötr ışık, mevcut koridor+kapı GLB'si üstüne taslak geometri); oyun içi sinema karesi tetiklenemedi (test kancası sineması atlıyor).
- Taslakta amber lambalar fazla parlak ve kare; gerçek çözümde kapıdaki gibi ince yarık lamba + yumuşak emissive olmalı.
- Kapı yıpranmış pirinç/pas dokulu; taslak düz renk. Gerçek işlemede duvar dokusu da kapıdaki kadar yıpranmış gunmetal olmalı (ince panel/perçin/çizik, bakır çizgi/lif yok kuralı korunur).
- Diğer 5 istasyonda aynı yöntem: o istasyonun kapı çiziminden palet ölçülüp koridora uygulanır.
- Uygulama maliyeti: koridor dokusu yeniden renklendirme + ≈+2 000 üçgen küçük parça; bütçe değişmez.
