# Titan — yeni model turu (eski ore3_titan_* / orep_titan dokusu yerine)
Üretim: gen_ast_titan.py titan --tur titan --m4 ; oyun paketi: oyun_paketi.py → titan/ast_titan.glb (AST_titan_1..3, PICK_titan, ORE_titan_2/3; LOD1 yok).
Şekil: demir m4 ile aynı yöntem (kırık düzlemler + sivri çıkıntılar) fakat ayrı tohum (1300+) → demirle aynı siluet değil. Bütçe: AST 3×1500, PICK/ORE 3×260; GPU (doku) ≈12,0 MB; 797.236 B. (Eski titan: AST 480, PICK 110, 118.616 B.)
Yüzey: koyu gunmetal kabuk + soğuk mavi-gri plakalar + parlak gümüş titanyum yüzeyler (fırçalı), ince dallı mor damarlar (eski titanın mor kimliği korundu), mor-lacivert cevher. Plaka ızgarası: m4 yöntemi (3 ölçek, bükülmüş), titan için en küçük hücre katmanı kapatıldı (ilk denemede kaldırım taşı gibi okuyordu).
Önce-sonra (sol eski main, sağ yeni): once_sonra_yakin_11m.png, once_sonra_uzak_45m.png. Lookdev simülasyonu; oyun içi kare yok.
Sınırlar: 45 m'de mor damarlar ve cevher soluk (gri-mavi tonda okunur); oyun metalness'i sıfırladığı için titanyum parlaklığı yalnız renk/normalle; yumuşak yüzey geçişleri yer yer bulanık.
