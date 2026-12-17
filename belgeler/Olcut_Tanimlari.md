# Ölçüt tanımları (K-44, 15.12.2026; yeni hesaplardan önce yazıldı)

**Birimler.** *Davranış*: (bölüm, Image, CommandLine). *Çıktı*: bir görevin bir tekrarı. *Görev*: bir kural ile başlangıç
durumu (3 tekrar). *Kural*: istatistiğin örneklem birimi. Sarmalayıcı davranışlar hiçbir sayıma girmez.

| Ölçüt | Formül | Not |
|---|---|---|
| Precision, Recall | P = TP/(TP+FP), R = TP/(TP+FN) | Payda 0 ise tanımsız |
| Çıktı F1 | F1 = 2TP / (2TP+FP+FN) | Destek (TP+FN) = 0 ise tanımsız |
| Kural düzeyi F1 | Önce görevin tekrarları, sonra kuralın görevleri ortalanır | İstatistik testlerinin girdisi |
| Makro-F1 | Kural düzeyi F1'lerin ortalaması | Her kural eşit ağırlıkta |
| Mikro-F1 | ΣTP, ΣFP, ΣFN toplanıp tek F1 | Çok hedefli kurallar baskın (csc: testte 89 hedef) |
| Geçerlilik oranı | geçerli çıktı / tüm çıktılar | YAML, Sigma yapısı, sigma check ve SQL dönüşümü |
| Koşullu başarı | Yalnız geçerli çıktılarla makro-F1 | Modeller farklı alt kümelerde ölçülür; tek başına karşılaştırılmaz |
| Sistem başarısı (A) | Geçersiz düzeltme = başlangıç kuralı; geçersiz üretim = 0 | "Model başaramazsa eski kural yerinde kalır" |
| Uçtan uca etkinlik (B) | Geçersiz çıktı her iki görevde 0 | Geçersiz çıktıyı tam başarısızlık sayar |
| Onarım kazancı | F1(çıktı) − F1(başlangıç kuralı) | Aynı görev içinde |

- Mikro-F1'de geçersiz üretim, kuralın bütün test hedeflerini kaçırmış sayılır (TP = 0, FP = 0, FN = destek).
- Ortalama P ve R'den hesaplanan F1, ortalama F1'e eşit olmak zorunda değildir; tablolarda F1 her zaman çıktı
  düzeyinde hesaplanıp ortalanır.
- Destek sayısı (test hedefi) her kural tablosunda verilir.
