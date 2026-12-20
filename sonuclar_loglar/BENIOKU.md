# Sonuçlar ve loglar

Her koşu klasöründe `kayit.jsonl` (her satır bir deneme: istem, model cevabı, ölçüm) ve tamamlanan koşularda `ozet.json` bulunur.

## Ana koşular (model başına 459 deneme)
| Model | Klasör |
|---|---|
| Llama | `yeni_deney_20261113_000755` ve `yeni_deney_20261113_044152` |
| Phi | `yeni_deney_20261113_094924` |
| Gemma | `yeni_deney_20261113_195155` |
| Phi-LoRA | `yeni_deney_20261128_220515` |
| Llama-LoRA | `yeni_deney_20261129_152229` |

## Analizler
| Dosya | İçerik |
|---|---|
| `istatistik_grup2_3b.txt` | 2. test grubu (görülmeyen bozmalar) ve 3b (SigmaHQ geçmişinden doğal hatalar); kaynak `kaggle_olcum_20261218/`, denetim `denetim_kaggle_olcum.txt` |
| `istatistik_K44.txt` | **Güncel istatistikler (1. grup ve 3a).** `istatistik_K36.txt` ve `istatistik_ince_ayar_*.txt` eski yöntemle hesaplandı |
| `hata_turu_onarim.txt` | Hata türüne göre onarım başarısı |
| `sizinti_benzerlik.txt` | Eğitim ve test arasındaki benzerlik |
| `varyasyon_alt_grup.txt` | Komut yazımı değişince başarı |
| `otrf_dis_dogrulama.txt` | OTRF verisinde dış doğrulama, etiketleri geçici |

## Kullanılmaması gerekenler
- Adında `BOS`, `DURDURULDU`, `kisa_deneme`, `sahte`, `kesildi` veya `v1` geçenler deneme, yarım koşu ya da eski sürümdür. Kayıt için saklanır.
- `yeni_deney_gorulmeyen_phi` yarım kaldı (290/492). Bu test grubunun ana sonucu Kaggle koşusudur (`kaggle_olcum_20261218/`); yerel `yeni_deney_gorulmeyen_llama-lora` ve `_phi-lora` yalnız ortam eşitliği kontrolüdür.
