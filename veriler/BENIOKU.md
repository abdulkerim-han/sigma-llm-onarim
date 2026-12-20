# Veriler

| Yol | İçerik |
|---|---|
| `havuz.jsonl.gz` | 41.405 süreç oluşturma olayı (Sysmon 1) |
| `kahin/` | Veri bölmesi, ölçüm olayları ve onarım görevleri |
| `yeniden_olcum/` | Program etiketleri |
| `ince_ayar/` | LoRA eğitim ve doğrulama örnekleri |
| `ince_ayar_v2/` | Aynı örnekler + gerçek hata onarımı örnekleri; `setler.json` ablasyon setlerini tanımlar |
| `varyasyon/` | Komut yazımı değiştirilmiş sentetik olaylar |
| `gercek_hata/` | SigmaHQ geçmişinden çıkarılan eski ve düzeltilmiş kural sürümleri |
| `otrf/` | Dış doğrulama olayları |
| `yeni_kategori/` | Registry, ağ, dosya ve servis olayları (ön çalışma) |
| `sigmahq/` | Kullanılan bazı hazır kuralların metinleri |

## Kaynaklar ve lisanslar
| Kaynak | Lisans | Değişiklik |
|---|---|---|
| [Splunk Attack Data](https://github.com/splunk/attack_data) | Apache 2.0 | Olaylar ayrıştırıldı, alanları seçildi, bölündü ve etiketlendi |
| [OTRF Security Datasets](https://github.com/OTRF/Security-Datasets), sürüm `d9d40ef` | MIT | Olaylar ayrıştırıldı ve etiketlendi |
| [SigmaHQ kuralları](https://github.com/SigmaHQ/sigma) | [DRL 1.1](https://github.com/SigmaHQ/Detection-Rule-License) | Kurallardan görev ve eğitim örneği türetildi; bir kısmı bilerek bozuldu |

Kuralların yazar bilgisi özgün SigmaHQ dosyalarındadır. Bozulmuş kurallar bu proje için üretildi, özgün yazarlarına ait değildir.

## Dikkat
- Olaylar zararlı komut satırları içerir. Bunlar yalnızca metindir, **çalıştırmayın**. Virüs programı bazı dosyalara uyarı verebilir.
- Bilerek bozulmuş kuralları gerçek sistemlerde kullanmayın.
- Değerlendirici listeleri ve cevap anahtarları, bağımsız etiketleme bitene kadar depoya eklenmez. Program etiketleri (`yeniden_olcum/`, `otrf/`) ise buradadır; **değerlendiriciler o zamana kadar depoyu görmemelidir.**
