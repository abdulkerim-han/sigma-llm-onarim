# D-25 bağımsız denetim: varyasyon_alt_grup ve sizinti_benzerlik

Yöntem: Üreten betikler kopyalanmadı. Sigma eşleştirmesi için kendi motorumu yazdım (`motor.py`). pySigma/SQLite kullanmıyor; joker, contains/startswith/endswith/all/windash/re/re|i/base64offset ve koşul ayrıştırması kendi kodumla yapılıyor. TF-IDF kosinüsü, Jaccard ve makro-F1 de kendi kodumla hesaplandı. Ekrana yalnız sayılar basıldı. Proje dosyalarının hiçbiri değiştirilmedi.
Betikler: `alt_grup_denet.py`, `sizinti_denet.py`, `txt_json.py`, `capraz.py` (tanı amaçlı). Hepsi bu klasörde.

## 1) varyasyon_alt_grup.txt / .json — GEÇTİ
- Kontrol: JSON'un 396 hücresi yeniden hesaplandı (duyarlılık ve kural sayısı; v2, v1+v2, fark, ad_degistirme, komut_gizleme). Ayrıca TXT'nin 396 hücresi JSON'la karşılaştırıldı. Olay ve kural sayıları (17 sayım), atlanan olaylar (w030, w049, w068) ve hazır kuralların kaçırdığı 9 v2 olayı da kontrol edildi.
- Fark: **0**.
- Benzer zararsız yanlış alarm oranları, ad_degistirme (11 olay, 11 kural) ve komut_gizleme (4 olay, 4 kural) değerlerinin hepsi tutuyor.
- Çapraz tanı: 925 farklı kural metninin 925'inde benim motorumun eşleşme kümesi proje Degerlendirici'siyle aynı. İlk çalıştırmada 7 kural ayrışmıştı. Sebep: bu kurallarda koşulda geçmeyen bozuk tespit öğeleri var (ör. alan adı "contains" olan öğe, kullanılmayan "Base64Payload" seçimi). pySigma bunları yok sayıyor; motorum aynı davranışa getirildi.
- Tanım notları:
  a) Yalnız geçerli çıktılar ölçülüyor; geçersiz çıktı sayılmıyor. Satırlar farklı kural kümeleri üzerinde (10–17 kural). Phi ve Gemma'nın üretim çıktılarının hiçbiri geçerli değil, bu yüzden bu satırlar tabloda yok. Sızıntı analizinde ise üretimde geçersiz çıktı 0 sayılıyor (K-44 A). İki analiz bu noktada tutarsız; tezde belirtilmeli.
  b) Etiketleyicinin üç sınırı (iç içe -EncodedCommand, d^el, adı değiştirilmiş Sysmon) üç v2 olayını dışarıda bırakıyor. Bu yüzden zincir 4 kural, kodlama 15 kural. komut_gizleme alt grubunda cmd kuralı yok, yalnız 4 PowerShell kuralı kalıyor.
  c) Benzer zararsız olaylar yalnız v1'de var (50 olay, 17 kural). Her kural yalnız kendi zararsız olaylarına karşı ölçülüyor. Kural başına olay sayısı çok az.
  d) Bu betikte eksik alanlar '' değerini alıyor, NULL değil. Sızıntı betiğinde NULL. Bu yüzden "Alan: null" seçimi burada hiç eşleşmez. Sayıları etkilediğine dair bir iz görmedim.

## 2) sizinti_benzerlik.txt / .json — GEÇTİ
- Kontrol: 436. Kapsam:
  - 17 kuralın en yakın eğitim kuralı (ad ve kosinüs; tespit ve metin), ATT&CK teknikleri ve aynı teknikli eğitim kuralı sayısı;
  - kural bazında davranış n, normalleştirilince aynı, J≥.8, ortanca J;
  - 33 grubun tam, J≥.95 hariç ve J≥.8 hariç makro-F1'i ve kural sayısı; TXT'de "aynı kurallarda tam" değeri;
  - TXT özetleri: kural sayıları 17/793/245; kosinüs ortanca ve en büyük değerler (tespit 0,28 (0,85), akraba 0,47 (0,99), eğitim→eğitim 0,42; metin 0,28 (0,48), akraba 0,50 (0,92), eğitim→eğitim 0,32); davranış 2432/632; tüm test davranışları 150, 170, 270, 341; test hedefleri n=149 için 53, 68, 108, 126 ve yüzdeleri; kaynak dosya sayıları 60/0; kayıtla uyuşmayan 0.
- Fark: **0**. Kosinüs toleransı 1e-4 (float32/float64 farkı), F1 toleransı 1e-9.
- Tanım notları:
  a) Davranış benzerliği yalnız düzeltme (geliştirme) bölümüyle ölçülüyor, doğrulama davranışları katılmıyor. Kural kosinüsünde ise "eğitim" kümesi doğrulama kurallarını da içeriyor. Doğrulama davranışları ince ayar verisine girdiyse yakın kopya oranı eksik sayılmış olabilir.
  b) "Aynı ATT&CK tekniği" etiketlerin birebir eşleşmesi demek. Alt teknik ile üst teknik eşleşmiyor (ör. t1059 ile t1059.001), bu yüzden sayı alt sınırdır.
  c) Metin kosinüsünde başlığı veya açıklaması olmayan kuralda "None" sözcüğü metne giriyor. Etkisi küçük.
  d) Yakın kopyalar çıkarılınca, hedefi kalmayan kurallar ortalamadan düşüyor; n değişiyor (ör. 16 → 13). Karşılaştırma için TXT'deki "aynı kurallarda tam" sütunu kullanılmalı.

## Genel hüküm
- varyasyon_alt_grup: 396 + 396 kontrol, 0 fark — **GEÇTİ**
- sizinti_benzerlik: 436 kontrol, 0 fark — **GEÇTİ**
