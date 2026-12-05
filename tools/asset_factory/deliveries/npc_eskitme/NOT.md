# NPC eskitme turu (texture-only)
Kapsam: kurt, yagmaci, akbaba, korvet, kurye, kargo, tanker, madenci, leader (r012). Geometri/UV/node DEĞİŞMEDİ; yalnızca base/ORM/normal dokuları.
Yöntem (weather.py, seed 7): taban ton varyasyonu, kir/akıntı izleri, pas, normal-map kenarlarında boya dökülmesi (çıplak metal), kısa çizikler (1500 adet, 4-40 px),
ORM: roughness çeşitlendirildi (min 0.30), çıplak/çizik alanlarda metal (max 0.80), küçük normal sapması. Emissive bölgeler korundu.
Neden oyuncaksı: NPC ORM'leri düzdü (AO≈232, roughness≈0.86, metal≈0); oyuncu gemileri G≈153-161, B≈55-59 ve yüksek varyans.
kayaMat kontrolü: js/glb.js'te kayaMat yalnızca `ast_*` anahtarlarına uygulanır; `npc_*` yalnızca detayMat + envVer alır -> NPC malzemeleri kayaMat ile ezilmiyor (buz sorunu NPC'de yok).
Görseller: <ad>/cmp_<ad>.png (sol önce, sağ sonra; üst yakın, alt uzak). Oyun içi kare ALINMADI (Blender lookdev).
Not: korvet/tanker pas tonu belirgin; fazla gelirse weather.py K<1.0 ile hafifletilir. models/glb'ye YAZILMADI.
