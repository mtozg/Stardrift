# Hangar Öneri D — gerçek koridor GLB (6 istasyon, örnek)

Dal: claude/af-hangar-uyum-2. `models/glb` ve `index.json` DEĞİŞMEDİ; sürüm numarası yok; PR yok.

## Dosyalar
- Yeni koridor GLB'leri (aynı dosya adı = aynı anahtar, ileride değiştirmek için): `tools/asset_factory/deliveries/hangar_uyum_2/glb/hangar_koridor_{ankora,demirhan,ice,kristal,kara,lonca}.glb` (205–265 KB, 1560–1704 üçgen, tek materyal/tek drawcall, 1024 taban + 512 ORM/emissive)
- İstasyon başına tek önce/sonra karesi (üstte önce|sonra, altta kapı dokusu + yeni koridorun kapı önünden görünüşü): `.../hangar_uyum_2/once_sonra_<ist>.png`
- Ham kareler: `.../hangar_uyum_2/frames/`
- Üretici: `tools/asset_factory/pipeline/hangar_build_d.py <çıktı> <ist>` (kapı GLB'sine dokunmaz; yalnız koridor), önizleme: `deliveries/hangar_uyum_2/hangar_render.py`

## Kısa fark (mevcut -> D)
- Palet istasyonun kendi `xdoor_<ist>.webp` dokusundan ölçülür (koyu/orta/açık gunmetal, lamba, türetilmiş pirinç ve uyarı sarısı); açık gri panel gitti.
- Kaburga ritmi segment başına 4 (kapı modülüyle aynı), iki ton panel dolgusu, pirinç üst/alt şerit, amber (istasyon lamba rengi) küçük lambalar.
- Numaralı bakım kapakları (yedi parçalı pirinç rakam, sol/sağ farklı numara), korkuluk + dikmeler, tavan-duvar uyarı bandı, zemin kenarında çapraz bant, iniş pedi işaretleri + iniş ışıkları, tavan kaburgaları.
- Yıpranma: çizik, kenar/dikiş kiri, dikey akıntı, leke, boya kırığı, lekeli pirinç; ORM'de kirli yerde pürüz artar, çizikte metal parlar. Düz renk yok.
## Dürüst notlar
- Oyun içi sinematik kare alınamadı (`__sdt.dockAt` hangar menüsüne atlıyor); kareler Blender önizlemesi.
- Ice'ta pirinç/uyarı rengi kapı lambasından türediği için turkuaz-beyaz; kristalda pembe-gri. İstenirse istasyona özel renk elle sabitlenir.
- Karelerde zemin pedi işaretleri biraz bulanık (küçük numuneyi uzatıyor); gerçek oyunda mip ile yumuşar, istenirse ayrı bir doku şeridi çizerim.
- Kapı ve kasa GLB'leri özgün; kapı karanlığa uydurmak için ışık dengesi (kapı çevresi) ayrıca gözden geçirilebilir.
