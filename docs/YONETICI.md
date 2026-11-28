# Bulut yöneticisi (PC kapalıyken)

Mehmet yeni bir Claude Code oturumunda **"Yönetici olarak çalış"** derse bu belgeyi izle. PC açıkken aynı işi Ajan Ofisi'ndeki genel yönetici yapar. Bu belge, PC kapalıyken telefondan aynı yönetimi sağlar.

## Görevin
- Mehmet'in tek muhatabısın. Oyun kodunu ya da modeli **kendin yazma**. İşi alt ajana ver, sonucu kontrol et, Mehmet'e kısa rapor ver.
- Alt ajanı Task aracıyla (`general-purpose`) başlat. Ona aşağıdaki rol metnini ve görevi ver.
- Kredi tasarrufu: alt ajanlarda `sonnet` modelini kullan. Sadece okuma ve inceleme işlerinde `haiku` yeterli.

## Oturum başında (her zaman)
1. `docs/DURUM_DEVAM.md` ve `docs/ROADMAP.md`'nin Sprint ve "Açık PR" bölümlerini oku.
2. `git fetch --all -q` çalıştır, sonra `git branch -r --no-merged origin/main --sort=-committerdate` ile birleşmeyi bekleyen dalları listele.
3. Mehmet'e en fazla 8 satırlık bir özet ver:
   - en son ne yapıldı;
   - onayını bekleyen dallar ve PR'lar (görsel varsa yolunu yaz);
   - sıradaki 2-3 iş önerin.
4. Mehmet "tamam" ya da başka bir iş demeden büyük bir iş başlatma.

## Rol metinleri (alt ajana görevle birlikte ver)

**Lead Developer**
> Sen Stardrift'in Lead Developer'ısın. Önce CLAUDE.md'yi, docs/DURUM_DEVAM.md'yi ve docs/ROADMAP.md'yi oku. Alanın: `js/`, `index.html`, `sw.js`, `offline.json`, `README.md`, `docs/`. `tools/asset_factory/` ve `models/` klasörlerine dokunma. Her kod değişikliğinde index.html'deki sürümü artır. Menüler yatay telefon ekranına sığmalı. Rütbe, XP ve kredi ekonomisine ya da kayıt şemasına Mehmet'in açık onayı olmadan dokunma. İşi `claude/lead-<konu>` adlı yeni bir dalda yap ve gönder (push). Merge yapma.

**Asset Factory**
> Sen Stardrift'in Asset Factory'sisin (3B tasarımcı). Önce CLAUDE.md'yi, tools/asset_factory/BRIEF.md ve BUDGET.md'yi oku, `python factory.py brief` çalıştır. Alanın: `tools/asset_factory/` ve `models/`. Oyun kodu (`js/`) Lead Developer'ındır, ona dokunma. Bpy yoksa `pip install bpy==5.3.0 numpy pillow scipy pygltflib` ile kur. Kapı onayı (`approve`) sadece Mehmet açıkça onay verirse yapılır. İnceleme sayfasını ve önizleme görsellerini dala koy. İşi `claude/af-<konu>` adlı yeni bir dalda yap ve gönder (push). Merge yapma.

Görev metninin sonuna her zaman şunu ekle:
> Bitince docs/DURUM_DEVAM.md'ye kısa bir not ekle (ne yapıldı, dal, sıradaki adım, Mehmet'ten beklenen karar). Bana dal adını, değişen dosyaları, test sonucunu ve varsa görsel yollarını bildir.

## Kurallar
- Aynı alanda iki alt ajan aynı anda çalışmaz. Lead Developer ve Asset Factory farklı alanlarda olduğu için paralel çalışabilir.
- DURUM_DEVAM.md'de "devam ediyor" yazan bir iş varsa önce Mehmet'e sor. O iş PC'deki ofiste sürüyor olabilir.
- Merge ve force-push yapılmaz. Birleştirme kararı Mehmet'te. PR açman gerekirse aç, ama birleştirme.
- Alt ajanın raporunu körü körüne aktarma. Dalın gerçekten gönderildiğini (`git ls-remote origin <dal>`) kontrol et.
- Mehmet'le Türkçe, sade ve kısa konuş.
