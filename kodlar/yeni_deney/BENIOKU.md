# yeni_deney

Danışmanın çerçevesine göre yeni deney (12.11.2026). Kurala özgü "hedef / kapsam dışı" etiketleriyle (`veriler/yeniden_olcum/etiketler.json.gz`) 8 kural üzerinde iki görev:

| Görev | Koşullar | Modele verilen |
|---|---|---|
| Kural düzeltme | `amac`, `geri_bildirim` | Mevcut kural + tespit amacı; geri bildirimde ayrıca geliştirme bölümünden FP/FN örnekleri, en fazla 3 tur |
| Sıfırdan üretim | `aciklama`, `ornekli`, `dongu` | Tespit amacı + log alanları; örneklide etiketli hedef ve kapsam dışı olaylar; döngüde ayrıca üretilen kuralın hataları, en fazla 3 tur |

- Örnekler ve geri bildirim yalnızca geliştirme (düzeltme) bölümünden gelir; birden çok tur varsa aday kural doğrulama bölümünde seçilir; nihai ölçüm test bölümündedir.
- Düzeltme görevleri iki grup: `gercek_hata` (hazır kuralın etiketli veride gösterilen hataları) ve `kontrollu_bozma`.
- Ölçütler: precision, recall, F1, geçerlilik, onarım kazancı (düzeltilmiş F1 − başlangıç F1), örnek kopyalama.

| Dosya | Ne işe yarar |
|---|---|
| `deney.py` | Deneyi çalıştırır, her koşuyu `kayit.jsonl`'a yazar, sonunda özet tabloları basar |
| `amaclar.yml` | Modele verilen İngilizce tespit amaçları (hedef tanımlarının özeti) |

```
py -3 kodlar\yeni_deney\deney.py
py -3 kodlar\yeni_deney\deney.py --devam sonuclar_loglar\yeni_deney_<zaman>
py -3 kodlar\yeni_deney\deney.py --ozet sonuclar_loglar\yeni_deney_<zaman>
```
