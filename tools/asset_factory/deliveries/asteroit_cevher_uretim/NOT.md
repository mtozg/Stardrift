# ast_demir — asteroit + cevher üretimi (ilk aday)
- `ast_demir.glb` (0,53 MB): AST_demir_1..3_LOD0 (1500 üçgen) ve _LOD1 (400 üçgen), ORE_demir_1..3 (80 üçgen, ≤300). Tek malzeme/tek atlas: base 1024 + normal 1024 (yüksek poligon bake) + ORM 256 ≈ 11 MB GPU (RGBA8+mip). Atlas karoları: 1–3 varyantlar, 4 = cevher parçaları.
- Yöntem: ikosfer (subdiv 6) + fbm kaydırma + 14 krater + elipsoid → Decimate (LOD0/LOD1) → smart UV → Cycles bake (normal + renk). Varyantlar farklı tohum/eksen oranı. `gen_ast_demir.py <çıktı>` yeniden üretir.
- Instancing: her varyant+LOD tek mesh; oyun InstancedMesh ile aynı geometriyi tekrar kullanabilir (aynı malzeme → tek draw call/varyant).
- `onizleme.png`: üst satır LOD0, alt satır LOD1, sağda cevher parçaları. `atlas_*.png`: kaynak dokular.
## Dürüst notlar
Cevher parçaları sade (80 üçgen facet kaya, turuncu-demir doku; kristal değil). Renk biraz soluk/gri-kahve, parıltı yok; asteroit ölçeği ve LOD geçiş mesafesi oyunda ayarlanmalı. Oyun içi kare yok. models/glb'ye konmadı, PR yok.

## v2 (revize) — v2/ klasörü, gen_ast_demir_v2.py, once_sonra_v1_v2.png (üst v1, alt v2)
- Renk: kahve-kızıl-gri taş + pas + metalik gri damarlar; ORM artık atlas renginden (metalik damar parlaması, 512²).
- Yüzey: rastgele kırık düzlemlerle kesilmiş bloklar (keskin kırık kenarlar), güçlü kraterler, daha pürüzlü fbm; gölgeleme açısı 75° (düz facet azaldı).
- Cevher: 80 → 260 üçgen, smart-UV + pas/metal doku (4. karo). LOD0 1500 / LOD1 400 aynı. GPU: base1024+normal1024+ORM512 ≈ 12,7 MB.
- Dürüst: cevher hâlâ yumuşak kaya gibi, beyaz metal lekeleri biraz yamalı; asteroit 3'ünde krater/kırık kesişiminde hafif sıkışma var. Oyun içi kare yok.

### v2 son: çatlaklar + oyun içi benzetim
İnce keskin çatlak ağı (geometrik oluk + koyu renk) eklendi. Benzetim: v2/oyun_yakin_11m.png ve oyun_uzak_45m.png (asteroit çapı ~5 m varsayımı, 40° FOV, lookdev ışığı; Lead'in gerçek kadrajı/ışığı farklı olabilir). Dürüst: 11 m'de yüzey hâlâ biraz yumuşak/soluk (normal harita 1024 karoda 512²); çatlaklar belirgin ama az. v1 için oyun benzetimi üretilmedi (önizleme karşılaştırması once_sonra_v1_v2.png).
