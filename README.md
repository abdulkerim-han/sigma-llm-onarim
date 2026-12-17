# LLM ile Sigma Kuralı Üretimi ve Onarımı

Bitirme projesi · Abdulkerim Han · Danışman: Ayla Kayabaş

Yerelde çalışabilen küçük dil modellerinin (Llama 3.1 8B, Phi-4-mini, Gemma 3 4B) Windows Sysmon kayıtları için
[Sigma](https://github.com/SigmaHQ/sigma) tespit kuralı yazma ve hatalı kuralları onarma başarısını ölçer.

**Araştırma sorusu:** İnce ayarlı küçük dil modelleri, sentetik hatalardan öğrendiklerini gerçek Sigma kural hatalarına genelleyebiliyor mu?

> **Durum (17.12.2026):** Çalışma sürüyor, sonuçlar geçicidir. Etiketleri şu an bir program veriyor; iki bağımsız kişinin kontrolü henüz yapılmadı.

## İki görev
| Görev | Koşul | Modele verilen |
|---|---|---|
| Kural onarma | `amac` | Hatalı kural ve tespit amacı |
| | `geri_bildirim` | Ek olarak yanlış alarm (FP) ve kaçırma (FN) örnekleri, en fazla 3 tur |
| Sıfırdan üretme | `aciklama` | Tespit amacı ve log alanları |
| | `ornekli` | Ek olarak etiketli örnek olaylar |
| | `dongu` | Ek olarak üretilen kuralın hataları, en fazla 3 tur |

## Yöntem
```mermaid
flowchart LR
  A[Splunk Attack Data<br/>41.405 Sysmon olayı] --> B[Kaynak dosyaya göre bölme]
  B --> C[Geliştirme<br/>örnekler, geri bildirim]
  B --> D[Doğrulama<br/>aday kural seçimi]
  B --> E[Test<br/>yalnızca nihai ölçüm]
  C --> F[Dil modeli]
  F --> G[Sigma kuralı]
  G --> D
  D --> H[pySigma + SQLite ile ölçüm]
  E --> H
  H --> I[Precision, recall, F1,<br/>geçerlilik, onarım kazancı]
```
- Her olay, kuralın eşleşmesine bakılmadan "hedef" veya "kapsam dışı" olarak etiketlenir.
- Test bölümündeki hiçbir örnek modele gösterilmez.
- Karşılaştırmalar kural düzeyinde yapılır: Wilcoxon testi, bootstrap güven aralığı ve Holm düzeltmesi.

## Şu ana kadarki sonuçlar
17 kural, model başına 459 deneme. Tablo, test bölümündeki kural ortalaması F1'i gösterir. Geçersiz onarımda başlangıç kuralının F1'i, geçersiz üretimde 0 kullanılır.

| Görev | Llama | Llama-LoRA | Holm p | Phi | Phi-LoRA | Holm p |
|---|--:|--:|--:|--:|--:|--:|
| Sentetik hata, `amac` | 0,234 | **0,670** | 0,006 | 0,210 | 0,366 | 0,070 |
| Sentetik hata, `geri_bildirim` | 0,254 | **0,708** | 0,010 | 0,240 | 0,414 | 0,094 |
| Gerçek hata, `amac` | 0,865 | 0,779 | 1,000 | 0,763 | 0,789 | 1,000 |
| Gerçek hata, `geri_bildirim` | 0,506 | 0,781 | 0,875 | 0,906 | 0,644 | 0,875 |
| Üretim, `aciklama` | 0,184 | 0,340 | 0,875 | 0,000 | 0,031 | 0,875 |
| Üretim, `ornekli` | 0,196 | **0,528** | 0,007 | 0,000 | **0,399** | 0,003 |
| Üretim, `dongu` | 0,313 | 0,470 | 0,875 | 0,000 | **0,516** | 0,001 |

Kalın değerlerde fark Holm düzeltmesinden sonra anlamlıdır (p < 0,05). Kaynak: [istatistik_K44.txt](sonuclar_loglar/istatistik_K44.txt).

- İnce ayar, Llama'nın sentetik hata onarımını ve örnekle kural üretimini belirgin biçimde artırdı.
- **Gerçek hatalarda anlamlı bir fark bulunmadı.** Yalnızca 6 kural var, bu yüzden genelleme konusunda kesin bir şey söylenemez.

## Sınırlar
- Etiketler bağımsız insan kontrolünden geçmedi.
- Bazı kuralların testte yalnızca 1–4 hedef davranışı var.
- Ana ölçüm yalnızca süreç oluşturma olaylarını (Sysmon 1) kapsar.
- Veriler gerçek kurum ağlarından değil, saldırı benzetimlerinden gelir.

## Sıradaki işler
- Etiketlerin iki bağımsız kişi tarafından kontrolü
- Eğitimde görülmeyen hata türlerinde ölçüm (Colab'da sürüyor)
- Gerçek kural hatalarıyla eğitim ve ölçüm
- Registry, ağ, dosya ve servis olaylarına genişletme

## Klasörler
| Yol | İçerik |
|---|---|
| [kodlar/](kodlar) | Deney, etiketleme, ince ayar, analiz ve denetim betikleri |
| [veriler/](veriler/BENIOKU.md) | Olaylar, etiketler, görevler; kaynaklar ve lisanslar |
| [sonuclar_loglar/](sonuclar_loglar/BENIOKU.md) | Ham model çıktıları ve analiz sonuçları |
| [colab/](colab/BENIOKU.md) | Google Colab'da koşmak için hazır defter |
| [belgeler/](belgeler) | Yöntem kararları, denetim kayıtları, ölçüt tanımları |

## Nereden başlanır
- **Kurulum ve çalıştırma:** [KURULUM.md](KURULUM.md)
- **Ölçütlerin tanımı:** [Olcut_Tanimlari.md](belgeler/Olcut_Tanimlari.md)
- **Yöntem kararları ve gerekçeleri:** [KARARLAR.md](belgeler/KARARLAR.md)
- **Sayıların denetimi:** [DENETIM.md](belgeler/DENETIM.md)
- **Sürümler, ayarlar, veri özetleri:** [Tekrarlanabilirlik.md](belgeler/Tekrarlanabilirlik.md)

## Lisans
Depoya henüz bir lisans seçilmedi. Üçüncü taraf verilerin lisansları [veriler/BENIOKU.md](veriler/BENIOKU.md) dosyasındadır.
