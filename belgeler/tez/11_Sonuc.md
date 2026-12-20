# 11. Sonuç (Conclusion)

<!-- Taslak 1, 20.12.2026. Yeni sayı yok; Bölüm 7 ve 8'deki denetlenmiş sayılar. Danışman, s. 8: temkinli iddia dili. -->

Bu tez, küçük ve yerel çalışan dil modellerinin Sigma tespit kurallarını sıfırdan üretme ve mevcut kuralları onarma becerisini,
kuraldan bağımsız etiketlenmiş olaylar üzerinde ölçtü. Ana soru, kontrollü olarak bozulmuş kurallarla öğrenilen onarımın eğitimde
görülmeyen hata türlerine ve gerçek kural hatalarına aktarılıp aktarılmadığıydı.

## 11.1 Araştırma sorularının cevapları

- **AS1 (üretim).** Taban küçük modeller sıfırdan geçerli ve doğru kural üretmekte zorlandı; Phi-4-mini ve Gemma 3 4B hiç geçerli kural
  üretemedi, aynı ailenin 12B modeli de çoğunlukla geri bildirim döngüsünde ve sınırlı biçimde üretebildi. İnce ayar, örnek olayların verildiği
  koşullarda üretimi anlamlı biçimde iyileştirdi; örnek olay vermenin kendi etkisi yalnız Phi-LoRA'da, geri bildirim döngüsünün
  (döngü − örnekli) etkisi hiçbir modelde anlamlı değildir. Yerel modellerin hepsi güçlü referans modelin çok altında kaldı.
- **AS2 (sentetik onarım).** LoRA ince ayarı eğitimde görülen bozma türlerinin onarımını anlamlı biçimde iyileştirdi; farklı bir olay
  kaynağında da benzer bir artış görüldü (betimsel). Yalnız sentetik bozmalarla eğitilen model, eğitimde görmediği bozma türlerinde tabandan anlamlı
  biçimde ayrışmadı; bu gruplardaki katkısı büyük ölçüde geçerli çıktı üretmekle sınırlı kaldı.
- **AS3 (gerçek hatalara aktarım).** Sentetik onarım, kapısız ölçümde, gerçek kural hatalarına tutarlı biçimde aktarılmadı. Geliştirici düzeltmelerinden
  türetilen örneklerle eğitim, 2. gruptaki onarımı anlamlı biçimde artırdı; bu örnekler 2. gruptaki türlere benzeyen düzeltmeler de
  içerdiğinden sonuç "benzer gerçek düzeltmelerden aktarım" olarak okunur; gerçek hatalardaki etkisi ise karışıktır ve
  küçük örneklem nedeniyle betimsel kalmıştır.

Ek analizler bu tabloyu tamamlar. Ablasyon, onarım becerisinin onarım örneklerinden geldiğini gösterdi (onarım örnekleri çıkarılınca
kazanç kayboldu); geri bildirim ve kontrollü bozma örneklerini çıkarmanın etkisi aynı yönde ama Holm sonrası anlamsızdır. Aynı ailede
model büyüklüğü onarımı kısmen iyileştirdi (4B'den 12B'ye, iki testte); ince ayarsız 12B görülen bozmalarda ince ayarlı 8B Llama'nın
gerisinde kaldı (betimsel). Düzeltmeyi yalnız geliştirme olaylarındaki hatayı azaltıyorsa kabul eden bir geliştirme kapısı, keşifsel
analizde gerçek hatalardaki kötüleştirmeyi belirgin biçimde azalttı. Eğitimde görülmeyen dört olay kategorisinde, iki model ailesiyle
yapılan denemede,
kontrollü bozmalarda küçük bir aktarım görüldü, gerçek hatalarda görülmedi.

## 11.2 Katkılar

1. **Kuraldan bağımsız etiketlerle ölçüm.** Üretilen ve onarılan kuralların başarısı, referans kurala benzerlik ya da bir dil modeli
   hakemiyle değil, önceden tanımlanmış hedef davranışa göre etiketlenmiş olaylar üzerinde, ayrı geliştirme, doğrulama ve test
   bölümleriyle ölçüldü.
2. **Geçerlilik ile tespit doğruluğunun ayrılması.** İnce ayarlı modellerin neredeyse her zaman geçerli ama görülmeyen hatalarda çoğu zaman
   doğru olmayan kurallar ürettiği gösterildi; geçersiz çıktının sayılma biçiminin sonucu nasıl değiştirdiği üç ölçütle raporlandı.
3. **Sentetikten gerçeğe aktarımın ölçülmesi.** Aynı modeller ve aynı ölçümle, görülen bozmalardan görülmeyen bozmalara, farklı kaynağa,
   farklı kategoriye ve gerçek hatalara uzanan bir aktarım dizisi kuruldu (Tablo 8.8).
4. **Gerçek örneklerle eğitim ve ablasyon.** SigmaHQ geçmişindeki geliştirici düzeltmelerinden türetilen örneklerin etkisi, aynı ortamda
   ve aynı boyutta yeniden eğitilen modellerle ölçüldü; eğitim verisinin bileşenleri altı ablasyon setiyle ayrıştırıldı.

## 11.3 Temkinli sonuç

Bu çalışmanın bulguları şu cümleyle özetlenebilir: *LoRA ince ayarı sentetik olarak bozulmuş Sigma kurallarının onarımını anlamlı
biçimde iyileştirdi; doğal olarak ortaya çıkan kural hatalarına aktarım ise sınırlı kaldı.* Bu sonuç 17 kurallık, tek bir veri
kaynağından gelen ve yazar onaylı etiketlere dayanan bir değerlendirmeye aittir; onaylayıcı testler 12 ve 16 kurala, gerçek hata
sonuçları 6'şar kurala dayanır (Bölüm 9).

## 11.4 Açık kalanlar

Danışmanın öncelik listesindeki deneylerin hepsi, bağımsız çift etiketleme (öncelik 1) dışında, koşuldu. Üç ölçüm teknik nedenlerle tamamlanamadı ve gerekçesiyle raporlandı (rank 8 ve
32 ablasyonları, Gemma 3 12B'nin 3b koşusu, Gemma 3 4B'nin yeni kategori koşusu); K-53'te planlanan çok turlu onarım döngüsü ve OTRF'de
yeni kategori ölçümü yapılmadı (Bölüm 9.3). Sonuçları doğrudan güçlendirecek iki adım kalmıştır:

- **Bağımsız çift etiketleme.** Değerlendirici dosyaları sonuçlandığında değerlendiriciler arası uyum raporlanacak ve etiketi değişen
  görevler yeniden ölçülecektir.
- **İki aşamalı eğitim.** Bu tezde sentetik ve gerçek düzeltme örnekleri birlikte verildi. Kodda hata bulmada önerilen sıralı eğitimin
  (önce sentetik, sonra gerçek; He vd., 2022) ve "değişiklik gerekmez" örneklerinin payını artırmanın, özellikle 3a'da görülen
  kötüleştirmeyi azaltıp azaltmadığı sınanabilir.

Deney kodu, veri hazırlama betikleri, karar kayıtları ve denetim betikleri, sonuçların yeniden üretilebilmesi için kamuya açık bir GitHub
deposunda paylaşılır (Ek A).

## Bu bölümde atıf yapılan kaynaklar

- He, Beurer-Kellner ve Vechev (2022). *On Distribution Shift in Learning-based Bug Detectors.* ICML 2022. arXiv:2204.10049.
