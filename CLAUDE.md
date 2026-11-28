# Stardrift: Claude için proje hafızası

Bu dosyayı Claude Code her oturumda kendiliğinden okur. Kısa tut; ayrıntı aşağıdaki belgelerde.

## Nerede kaldık? (işe başlamadan oku)
1. `docs/DURUM_DEVAM.md`: son durum, açık PR'lar, sıradaki işler. **Önce bunu oku.**
2. `docs/ROADMAP.md`: görev listesi, ekip ve çalışma kuralları.
3. `docs/DECISIONS.md`: Mehmet'in kararları (K numaralı). Kararla çelişen bir şey yapma.
4. Konuya göre ayrıntılı belgeler `docs/` altında (ekonomi, oyun sonu, asset programı, QA).

## Yönetici modu
Mehmet "Yönetici olarak çalış" derse `docs/YONETICI.md`'yi izle: işi kendin yapma, Lead Developer ve Asset Factory alt ajanlarına ver. Mehmet bir rol söylemeden doğrudan bir iş verirse ilgili rolde çalış; rol belli değilse kısaca sor.

## İş bitince (zorunlu)
- `docs/DURUM_DEVAM.md`'yi güncelle: ne yapıldı, hangi dal/PR, sıradaki adım, Mehmet'ten beklenen karar.
- Görev ROADMAP'te varsa durumunu güncelle. Yeni bir karar alındıysa `DECISIONS.md`'ye ekle.
- Bir sonraki oturum sohbeti göremeyecek; ona lazım olan her şey bu dosyalarda olmalı.

## Değişmez kurallar
- Her iş ayrı dal; `main`'e doğrudan yazma. Merge ve force-push yok, birleştirme kararı Mehmet'te.
- Rütbe, XP ve kredi ekonomisi Mehmet'in açık onayı olmadan değişmez.
- Kayıt şemasını değiştiren her iş Mehmet onayı, yedek ve geri alma yolu ister.
- Her kod değişikliğinde `index.html`'deki sürüm numarası artar.
- `tools/asset_factory/` ve `models/` Asset Factory'nin alanıdır (bulutta çalışır); oyun kodu `js/` Lead Developer'ındır.
- Mehmet oyunu telefonda yatay oynar; menüler telefon ekranına sığmalı. Tek tema ve tek yazı tipi.
- Mehmet ile Türkçe, sade ve kısa konuş; açıklanmamış İngilizce terim kullanma.
