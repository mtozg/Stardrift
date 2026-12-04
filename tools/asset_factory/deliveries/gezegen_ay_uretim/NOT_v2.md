# Gezegen dokuları v2 (Veyra, Marzan, Buzay, Orrin) — Lira yöntemi, ressam haritası bozulmadan
Eski dosyalar (tex/, once_sonra_<ad>.png, NOT.md) yerinde; yeni çıktı `tex_v2/*_v2.webp`, karşılaştırma `once_sonra_<ad>_v2.png` (üst: uzaktan, alt: yakından; sol önce, sağ sonra), kaynak `gen_v2.py`, `render_body.py` (after2 / NEAR=1).
## Yöntem
Oyundaki ressam haritası (renk/kıta düzeni aynen) 2048x1024'e taşındı, keskinleştirildi ve gövdeye özgü prosedürel ayrıntıyla zenginleştirildi (3B gürültü: dikişsiz); kabartma için ayrıca normal haritası türetildi.
- **Marzan:** ince kum/kaya grenî, kanyon yakınında toz çizgileri, 700+ krater (parlak ejecta halkaları), normal haritası → belirgin iyileşme (Lira düzeyine en yakın).
- **Buzay:** ince çatlak ağı (koyu-mavi), buz tanesi dokusu, kraterler, yumuşak don lekeleri; normal haritası. İlk sürüm çok sert/benekliydi, çatlak koyuluğu ve normal şiddeti düşürüldü.
- **Veyra:** kara yüzeyine kaya/bitki ayrıntısı + dağ gölgesi, deniz dalgalanması, kıyı keskinleşti. İlk sürümde kıyıda koyu halo (normal) vardı; yükseklik bulanıklaştırılıp şiddet düşürüldü. Etki Marzan/Buzay'dan daha ince.
- **Orrin (gaz devi):** ressam haritası zaten çok güçlü; yalnız ince bant türbülansı + küçük girdap lekeleri eklendi, **fark küçük** (dürüst: Lira düzeyi iyileşme beklenmemeli; normal haritası yok).
## Bütçe (GPU RGBA8 + mip ×1,333)
| Tier | Parça | MB |
|---|---|---|
| **Mobil (STD)** | albedo 1024x512 ×5 (Veyra, Marzan, Buzay, Orrin, Lira) | 14,0 |
| | normal: Veyra 1024x512 + Lira 1024x512 + Marzan 512x256 + Buzay 512x256 | 7,0 |
| | **Toplam** | **21,0 (≤25)** |
| Masaüstü HD | albedo 2048x1024 ×5 | 56,0 |
| | normal HD 2048x1024 (Veyra, Marzan, Buzay) ×11,2 + Lira 1024 (2,8) | 36,4 |
| | **Toplam (5 gövde, hepsi aynı anda)** | **92,4** |
Gezegenler sistem başına yüklendiği için aynı anda hepsi bellekte olmaz; gövde başına HD ≈ 22,4 MB (albedo+normal HD), normal STD ile ≈ 12–14 MB. Masaüstü için öneri: albedo HD + normal STD (toplam ≈ 63 MB, 5 gövde).
Dosya boyutları (WebP): albedo HD 0,29–0,61 MB, STD 0,09–0,20 MB, normal HD 0,12–0,76 MB, STD ≈0,06 MB.
## Sınırlar
Oyun içi kare yok (Blender Cycles önizleme, atmosfer kabuğu kapalı); `models/glb` ve oyun koduna dokunulmadı; Orrin ve Veyra'da iyileşme ince.
