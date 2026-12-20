# 10. Tartışma (Discussion)

<!-- Taslak 1, 20.12.2026. Yeni sayı yok; Bölüm 7 ve 8'deki denetlenmiş sayılara atıf yapılır. -->

Bu bölüm bulguları birlikte yorumlar, literatürle karşılaştırır ve tespit mühendisliği pratiği için ne anlama geldiklerini tartışır.
Yorumlar Bölüm 9'daki tehditlerle birlikte okunmalıdır.

## 10.1 Sentetik onarım neyi öğretiyor?

Bulguların ortak çizgisi şudur: küçük modeller kontrollü bozmalarla ince ayar yapıldığında bu bozmaları güvenilir biçimde onarmayı
öğrenir, ama öğrendikleri şey genel bir "kuralın hatasını bulma" becerisinden çok belirli düzenleme kalıplarıdır. Bunu üç bulgu birlikte
gösterir. Birincisi, sentetik Llama-LoRA görülen bozmalarda makro-F1'i yaklaşık üç katına çıkarırken (0,254 → 0,708) görülmeyen
bozmalarda tabandan ayrışmadı (Bölüm 7.3). İkincisi, aynı hata kategorisinin görülen ve görülmeyen biçimleri arasında büyük bir uçurum
vardır: "contains → eşit" operatör hatası çıktıların %100'ünde onarılırken başka bir operatör hatası %11'de onarıldı (Tablo 7.5).
Üçüncüsü, ablasyonda kontrollü bozma örnekleri çıkarılınca görülen gruptaki ortalamalar belirgin biçimde düştü (Holm sonrası anlamsız),
görülmeyen gruptaki ve gerçek hatalardaki değerler ise belirgin biçimde düşmedi (Bölüm 8.1). Bu gözlemler, modelin eğitimdeki bozmanın
izini tanıyıp geri almayı öğrendiği yorumuyla uyumludur.

Bu tablo, kodda hata bulma için He vd.'nin (2022) bildirdiği dağılım kaymasıyla aynı yöndedir: yapay hatalarla eğitilen modeller
yapay testte çok başarılıyken gerçek hatalarda belirgin biçimde gerilemiştir. Bizim sonucumuz bu gözlemi farklı bir göreve, Sigma
kuralı **onarımına**, ve olaylar üzerinde ölçülen tespit doğruluğuyla genişletir. Program onarımı literatüründe gösterilen testleri
geçen onarımların gösterilmeyen testlerde başarısız olabileceği de bilinmektedir (Smith vd., 2015); bizde benzeri, geliştirme bölümünün
FP/FN örnekleriyle yapılan düzeltmenin test bölümüne her zaman taşınmamasıdır.

## 10.2 Geliştirici düzeltmeleriyle eğitim aktarımı artırır mı?

Eğitim verisine SigmaHQ geçmişindeki geliştirici düzeltmelerinden türetilen örnekler eklemek, görülmeyen sentetik türlerde onarımı
anlamlı biçimde artırdı. Artışın örnek sayısından çok verinin türüne bağlı olduğu düşünülebilir: aynı boyuttaki gerçek örnekli set iki
koşulda da anlamlıdır, setin büyütülmesi ise belirgin bir fark yaratmadı (betimsel; Bölüm 7.3, 8.1). Gerçek örneklerde 2. gruptaki türlere benzeyen düzeltmeler
bulunduğu için bu sonuç "görülmemiş türe genelleme" değil, **benzer gerçek düzeltmelerden aktarım** olarak okunmalıdır. Yine de pratik
bir sonucu olabilir: bir modeli yalnız programla üretilmiş bozmalarla değil, gerçek düzeltme geçmişiyle de eğitmek, onarım becerisini
sentetik kalıpların dışındaki benzer düzeltmelere taşıyabilir.

Gerçek hatalarda ise tablo karışıktır. Gerçek örnekli model 3b'de gerçek örneksiz modelden daha iyi, 3a'da daha kötüdür; ablasyon
setlerinin hepsi 3a'da başlangıç kuralının altındadır. 3a'nın başlangıç kuralları zaten yüksek F1'e sahiptir (0,906) ve modellerin çoğu
bu kuralları düzenleyerek bozmaktadır. Bu, onarım modellerinin "değişiklik gerekmez" kararını vermekte zorlandığını gösterir; eğitim
setlerinin onarım örnekleri içinde bu tür örneklerin payı küçüktür (%7,3). He vd.'nin (2022) önerdiği iki aşamalı eğitim (önce
sentetik, sonra gerçek hata) bu tezde denenmedi; iki veri türü birlikte verildi.

## 10.3 Geçerlilik ile tespit doğruluğu ayrı özelliklerdir

İnce ayarın en tutarlı etkisi geçerli çıktı oranını %94–100'e çıkarmasıdır; bu etki görülmeyen bozmalarda ve gerçek hatalarda da sürer.
Buna karşın tespit doğruluğu yalnız görülen bozmalarda belirgin biçimde artar (Bölüm 7.5). Uçtan uca ölçüt B'de LoRA'nın 2. gruptaki
kazancı anlamlı, birincil ölçüt A'da anlamsızdır; aradaki fark tamamen geçerlilikten gelir. Aynı ayrım boyut deneyinde de görülür:
Gemma 4B'nin geri bildirim koşulundaki çok düşük geçerliliği, onu A ölçütünde başlangıç kuralının değerine, B ölçütünde 1B'nin bile
altına yerleştirir (Bölüm 8.2).

Bu bulgu değerlendirme yöntemi açısından önemlidir. Sigma kuralı üreten çalışmaların çoğu çıktıyı sözdizimi denetimi, bir dil modeli
hakemi ya da referans kurala benzerlikle değerlendirir (Bölüm 2.3). Bu çalışmadaki LoRA modelleri böyle bir değerlendirmede
neredeyse kusursuz görünürdü; oysa görülmeyen bozmalarda ürettikleri geçerli kuralların makro-F1'i geri bildirim koşulunda 0,22–0,35 aralığındadır. Bir kuralın
değeri, etiketli olaylar üzerinde hedefi yakalayıp kapsam dışını dışarıda bırakmasıyla ölçülmelidir; geçerlilik bunun gerekli ama
yeterli olmayan koşuludur.

## 10.4 Model büyüklüğü mü, ince ayar mı?

Aynı ailede boyut büyüdükçe onarım iyileşti, ama bu iyileşme 4B'den 12B'ye geçişte ve iki testte anlamlıdır; 1B'den 4B'ye geçiş fark
yaratmadı (Bölüm 8.2). İnce ayarsız 12B, görülen bozmalarda ince ayarlı 8B Llama'nın belirgin biçimde gerisindedir, görülmeyen
bozmalarda ise gerçek örnekli Llama modeline yakındır; ince ayarlı 3,8B Phi ise görülen bozmalarda 12B'ye yakın kalmıştır (0,414'e
0,446). Bu karşılaştırmalar farklı aileleri içerir ve aynı ailede ince ayarlı model ölçülmediği için test edilmedi; bu yüzden "ince ayar
büyüklükten daha etkilidir" denemez. Gözlemler yalnız şunu düşündürür: belirli hata kalıpları için ince ayar, ince ayarsız daha büyük bir
modelle en az aynı düzeyde sonuç verebilir; yeni türden hatalar için ise ne ince ayar ne de bu ölçekteki büyüklük yeterlidir. 12B 3a'da
başlangıç kuralının en çok altına düşen Gemma modelidir (betimsel, 6 görev); daha istekli düzenleme her zaman daha iyi onarım anlamına
gelmeyebilir.

Sigma-Hunter, Sigma kurallarıyla ince ayar yapılmış küçük bir modelin hakem puanlamasında daha büyük açık modellerden yüksek puan
alabildiğini bildirir (Davaslioglu ve Kompella, 2026). Bizim sonuçlarımız bu gözlemi görülen hata türleri için olaylar üzerinde ölçülen
doğrulukla destekler, görülmeyen türler ve gerçek hatalar için ise sınırlar.

## 10.5 Referans modelle aradaki fark

Güçlü referans model (Claude Sonnet 5.5) bütün gruplarda yüksek kaldı ve geri bildirim koşulunda hiçbir kuralı kötüleştirmedi (Bölüm 7.7). Yerel modellerle
aradaki fark görülen bozmalarda ince ayarla büyük ölçüde kapanırken, görülmeyen bozmalarda ve gerçek hatalarda büyük kalır. Tablo 7.5
bu farkın nereden geldiğini gösterir: eksik değer, eksik koşul ya da yanlış alan gibi doğru düzeltmenin olayları ve amacı anlamayı
gerektirdiği türlerde referans model çıktıların %78–100'ünü iyileştirirken yerel modeller %0–29 arasında kalmıştır. Bu sonuç, referans
modelin SigmaHQ kurallarını ön eğitimde görmüş olabileceği ve etiket tanımlarıyla aynı model ailesinden geldiği için (Bölüm 9.1) bir üst
sınır olarak okunmalıdır.

Pratikte bu, iki yol arasında bir seçim anlamına gelir. Olay kayıtlarını kurum dışına gönderemeyen bir güvenlik ekibi için yerel, ince
ayarlı küçük bir model, bilinen hata kalıplarında güvenilir ve geçerli düzeltmeler önerebilir; ama yeni türden hatalarda başarısı
sınırlıdır. Kapalı ve büyük bir model çok daha başarılıdır, ama veri gizliliği, maliyet ve tekrarlanabilirlik (sürüm, tohum) açısından
ayrı bedeller taşır.

## 10.6 Tespit mühendisliği için çıkarımlar

- **Düzeltme önerisi doğrudan uygulanmamalıdır.** Yerel modellerin hepsi bazı kuralları kötüleştirmiştir; en iyi yerel modeller bile gerçek
  hatalarda kuralların bir kısmını başlangıç kuralından kötü bırakır. Önerilen düzenleme, insan onayından ve geliştirme olaylarında bir
  denetimden geçmelidir. Yalnız geliştirme bölümündeki FP+FN toplamını azaltan düzeltmeleri kabul eden bir kapı, keşifsel analizde
  gerçek hatalardaki kötüleştirmeyi belirgin biçimde azalttı; görülen bozmalardaki bedeli küçüktü (Bölüm 8.4).
- **Geri bildirim, modelin onu kullanmayı öğrenmesine bağlı olabilir.** Geri bildirim örnekleri olmadan eğitilen model FP/FN listesi
  verildiğinde, verilmediğinden daha düşük sonuç verdi (Bölüm 8.1; tam modelle farkı Holm sonrası anlamsız). Geri bildirim döngüsü
  kurulacaksa eğitim verisinin bu biçimi içermesi önerilir.
- **Değerlendirme iki eksende raporlanmalıdır.** Geçerlilik oranı ve olaylar üzerinde tespit doğruluğu ayrı ayrı verilmelidir; geçersiz
  çıktının nasıl sayıldığı da açıkça yazılmalıdır (Bölüm 3.6).
- **Eğitim verisinde gerçek düzeltme geçmişi kullanılmalıdır.** Programla üretilen bozmalar belirli kalıpları öğretir; sürüm denetim
  geçmişindeki gerçek düzeltmeler, onarım becerisini bu kalıpların dışına taşımaya yardım eder (Bölüm 10.2).

## Bu bölümde atıf yapılan kaynaklar

- Davaslioglu ve Kompella (2026). *Sigma-Hunter.* arXiv:2610.09007.
- He, Beurer-Kellner ve Vechev (2022). *On Distribution Shift in Learning-based Bug Detectors.* ICML 2022. arXiv:2204.10049.
- Smith vd. (2015). *Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair.* ESEC/FSE 2015.
