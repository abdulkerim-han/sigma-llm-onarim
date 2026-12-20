# 8. Ablasyon ve Genelleme Analizi (Ablation and Generalization Analysis)

<!-- Taslak 1, 20.12.2026. Kaynaklar: istatistik_k53_ablasyon.txt (D-21: 1.844 hücre, 0 fark), istatistik_k53.txt (D-17),
     istatistik_k54.txt (D-22: 31 hücre + 24 test, 0 fark), istatistik_k56.txt (D-23), istatistik_grup2_3b.txt (D-16),
     otrf_dis_dogrulama.txt (D-11). -->

Bölüm 7 ince ayarın hangi gruplarda işe yaradığını gösterdi. Bu bölüm beş soruyu yanıtlar: eğitim verisinin hangi bileşeni bu etkiyi
taşıyor (8.1), aynı ailede model büyüklüğü ince ayarın yerini tutabilir mi (8.2), öğrenilen onarım eğitimde hiç görülmeyen olay
kategorilerine taşınıyor mu (8.3) basit bir geri bildirim mekanizması kötüleştirmeyi önleyebilir mi (8.4) ve kurallar komut varyasyonlarına ne kadar
dayanıklıdır (8.5). Bölüm 8.6 bütün aktarım sonuçlarını tek bir tabloda toplar. Ölçüt, test ve aileler Bölüm 6.5'teki
gibidir.

## 8.1 Eğitim verisinin bileşenleri (ablasyon)

**Düzen.** Ablasyon, K-53'ün "tam" setiyle (2.531 eğitim örneği: sentetik setin tamamı ve geliştirici düzeltmelerinden türetilen örnekler)
eğitilen Llama 3.1 8B modelinden başlar. Her ablasyon seti bu setin bir alt kümesidir ve aynı ayarlarla, aynı ortamda (Kaggle, T4)
eğitildi (Bölüm 4.7):

- **yalnız üretim** (871 örnek): yalnız sıfırdan üretim örnekleri; bozuk kural ve geri bildirim içeren döngü örnekleri de çıkarıldı;
- **yalnız düzeltme** (1.599): yalnız onarım örnekleri;
- **geri bildirimsiz** (2.251): FP/FN geri bildirimi içeren örnekler çıkarıldı;
- **kontrollü bozmasız** (1.607): sentetik bozmalardan kurulan onarım örnekleri çıkarıldı, gerçek düzeltme örnekleri kaldı;
- **%50** (1.265) ve **%25** (632): tam setin yarısı ve dörtte biri büyüklüğünde alt kümeleri.

Planlanan rank 8 ve rank 32 ayarları eğitildi ama ölçümleri Kaggle süre sınırına sığmadı; önceden yazılan kurala göre raporlanmaz
(K-55, K-53 beşinci eki). Her set − tam karşılaştırması 1. ve 2. grupta ayrı bir aile oluşturur; aile büyüklüğü 16'dır ve koşulamayan
dört test p = 1 sayılır. Üretim, 3a ve 3b betimseldir.

**Tablo 8.1. Ablasyon: test bölümünde kural düzeyi makro-F1 (ölçüt A)**

| Set (eğitim örneği) | 1. grup amaç | 1. grup geri b. | 2. grup amaç | 2. grup geri b. | 3a geri b. | 3b geri b. | Üretim örnekli | Üretim döngü |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| *Başlangıç kuralı* | 0,241 | 0,241 | 0,207 | 0,207 | 0,906 | 0,467 | – | – |
| tam (2.531) | 0,578 | 0,610 | 0,280 | 0,350 | 0,844 | 0,469 | 0,430 | 0,445 |
| yalnız üretim (871) | 0,245 | 0,242 | 0,230 | 0,266 | 0,586 | 0,402 | 0,506 | 0,552 |
| yalnız düzeltme (1.599) | 0,599 | 0,617 | 0,249 | 0,308 | 0,775 | 0,419 | 0,154 | 0,294 |
| geri bildirimsiz (2.251) | 0,533 | 0,391 | 0,268 | 0,296 | 0,858 | 0,405 | 0,467 | 0,528 |
| kontrollü bozmasız (1.607) | 0,303 | 0,396 | 0,291 | 0,386 | 0,837 | 0,553 | 0,546 | 0,545 |
| %50 (1.265) | 0,483 | 0,592 | 0,230 | 0,302 | 0,753 | 0,491 | 0,476 | 0,487 |
| %25 (632) | 0,369 | 0,460 | 0,273 | 0,301 | 0,766 | 0,428 | 0,460 | 0,454 |

3 tekrar; kural sayıları Bölüm 7'deki gibi (1. grup 12, 2. grup 16, 3a ve 3b 6, üretim 16). Geçerli çıktı oranı onarımda yalnız üretim
setinde belirgin biçimde düşüktür (1. grupta %76–82, 2. grupta %79–81); öteki setlerde %94–100'dür. 3b geri bildirim satırında testte
ölçülebilen 13 görevin hepsi kullanılır.

**Tablo 8.2. Ablasyon ailesi, 1. grup (birincil ölçüt A; kesin Wilcoxon; Holm aile büyüklüğü 16)**

| Karşılaştırma | Koşul | Ortalamalar | Fark [%95 GA] | r | p | Holm p |
|---|---|---|---|---:|---:|---:|
| yalnız üretim − tam | amaç | 0,578 → 0,245 | −0,332 [−0,497; −0,182] | −0,96 | 0,0039 | 0,055 |
| yalnız üretim − tam | geri bildirim | 0,610 → 0,242 | −0,368 [−0,544; −0,219] | −1,00 | 0,0005 | **0,008** |
| yalnız düzeltme − tam | amaç | 0,578 → 0,599 | +0,021 [−0,030; +0,075] | +0,33 | 0,461 | 1,000 |
| yalnız düzeltme − tam | geri bildirim | 0,610 → 0,617 | +0,007 [−0,064; +0,064] | +0,16 | 0,734 | 1,000 |
| geri bildirimsiz − tam | amaç | 0,578 → 0,533 | −0,045 [−0,129; +0,020] | −0,24 | 0,570 | 1,000 |
| geri bildirimsiz − tam | geri bildirim | 0,610 → 0,391 | −0,219 [−0,360; −0,095] | −0,91 | 0,0049 | 0,064 |
| kontrollü bozmasız − tam | amaç | 0,578 → 0,303 | −0,275 [−0,426; −0,134] | −0,91 | 0,0049 | 0,064 |
| kontrollü bozmasız − tam | geri bildirim | 0,610 → 0,396 | −0,213 [−0,374; −0,048] | −0,67 | 0,0425 | 0,425 |
| %50 − tam | amaç | 0,578 → 0,483 | −0,095 [−0,224; +0,007] | −0,38 | 0,322 | 1,000 |
| %50 − tam | geri bildirim | 0,610 → 0,592 | −0,017 [−0,123; +0,061] | +0,12 | 0,750 | 1,000 |
| %25 − tam | amaç | 0,578 → 0,369 | −0,209 [−0,322; −0,109] | −0,97 | 0,0020 | **0,029** |
| %25 − tam | geri bildirim | 0,610 → 0,460 | −0,149 [−0,229; −0,073] | −0,88 | 0,0068 | 0,075 |

12 kural. Holm p < 0,05 olanlar kalın. 2. grup ailesinde (16 kural) 12 testin hiçbiri anlamlı değildir (bütün Holm p ≥ 0,92); en büyük
farklar yalnız üretim − tam (geri bildirim −0,085) ve kontrollü bozmasız − tam (geri bildirim +0,036) satırlarıdır.

**Bulgular.**
- **Onarım becerisini onarım örnekleri taşır.** Onarım örneklerini çıkarmak (yalnız üretim) 1. grupta modeli başlangıç kuralının
  düzeyine geri götürdü (geri bildirim 0,610 → 0,242, Holm p = 0,008; 12 kuralın hiçbirinde iyileşme yok). Tersine, üretim örneklerini
  çıkarmak (yalnız düzeltme) onarımı değiştirmedi (+0,021 ve +0,007), ama sıfırdan üretimi belirgin biçimde düşürdü (örnekli 0,430 →
  0,154; betimsel). İki görev birbirinin yerine geçmeyen ayrı beceriler gibi davranır.
- **Kontrollü bozma örnekleri: düşüş yönünde ama anlamlı olmayan bir sonuç.** Bu örnekler çıkarılınca 1. gruptaki ortalamalar belirgin
  biçimde düştü (amaç −0,275, geri bildirim −0,213), ama iki fark da Holm sonrası anlamlı değildir (0,064 ve 0,425); 12 kuralın 9–10'unda
  yön aynıdır. Bu yüzden kontrollü bozma örneklerinin 1. grup için gerekli olduğu kanıtlanmış sayılmaz; veriler bu yorumla uyumludur.
  Aynı model 2. grupta ve 3b'de tamdan biraz daha yüksektir (2. grup geri bildirim 0,386, 3b geri bildirim 0,553; ikisi de betimsel ya
  da anlamsız). Bu, kontrollü bozma örneklerinin modeli eğitimdeki kalıplara bağladığı yorumuyla uyumludur.
- **Geri bildirim örnekleri: yine anlamlı olmayan ama dikkat çeken bir düşüş.** Geri bildirim örnekleri çıkarılan model amaç koşulunda
  tam modele yakın kaldı (−0,045); geri bildirim koşulunda ortalaması düştü (0,610 → 0,391), ama fark Holm sonrası anlamlı değildir
  (p = 0,064). Bu model için geri bildirim koşulu amaç koşulundan da düşüktür (0,391'e 0,533; betimsel). Sonuç, eğitimde FP/FN listesi
  görmeyen modelin bu listeyi verimli kullanamadığı yorumuyla uyumludur, ama bunu kanıtlamaz.
- **Veri miktarı.** Verinin yarısı (%50) 1. grupta tam modelle ayrışmadı; dörtte biri (%25) amaç koşulunda anlamlı bir düşüş verdi
  (−0,209, Holm p = 0,029). Bu iki sonuç, öğrenme eğrisinin %50 ile %100 arasında düzleşmeye başladığı izlenimini verir; ara noktalar
  ölçülmediği için bu bir izlenimdir.
- **Görülmeyen türlerde hiçbir bileşen tek başına belirleyici değildir.** 2. grupta 12 karşılaştırmanın hiçbiri anlamlı değildir ve
  bütün setler başlangıç kuralının (0,207) üstünde, birbirine yakın bir bantta kalır (geri bildirim 0,266–0,386).
- **3a'da bütün setler başlangıç kuralının altındadır** (0,586–0,858; başlangıç 0,906). Hangi bileşenle eğitilirse eğitilsin model, zaten
  iyi çalışan güncel kuralları düzenleyerek bozmaktadır (Bölüm 7.4).

**Boyut etkisi.** K-53'te ayrıca tam set ile aynı bileşimdeki ama sentetik setle aynı boyuttaki "gerçek örnekli" set karşılaştırıldı
(betimsel; Holm ailesine girmez). Örnek sayısını 1.862'den 2.531'e çıkarmak 1. ve 2. grupta belirgin bir fark yaratmadı (1. grup amaç
+0,049, geri bildirim 0,000; 2. grup −0,029 ve +0,017; bütün GA'lar sıfırı kapsar). 3a'da tam set daha iyi (+0,108 ve +0,118), 3b'de daha
kötüdür (−0,029 ve −0,054). Bölüm 7.3'teki "gerçek örnekli" modelin kazancı bu nedenle örnek sayısından çok verinin türüne bağlanabilir.

## 8.2 Aynı ailede model büyüklüğü (Gemma 3 1B, 4B, 12B)

**Düzen.** Gemma 3'ün üç boyutu ince ayarsız, aynı istem ve ayarlarla, Kaggle'da ölçüldü (K-54). Gemma 3 4B'nin 2. grup ve 3b değerleri
Bölüm 7'deki Kaggle ölçümüyle aynıdır; 1. grubu bu deney için Kaggle'da yeniden ölçüldü. Onaylayıcı aile 8 testtir: {4B − 1B, 12B − 4B}
× {1., 2. grup} × {amaç, geri bildirim}. 12B'nin 3b koşusu 107/108'de durduğu için 12B 3b raporlanmaz (Bölüm 6.3).

**Tablo 8.3. Model büyüklüğü: kural düzeyi makro-F1 (ölçüt A) ve parantez içinde geçerli çıktı oranı**

| Model | 1. grup amaç | 1. grup geri b. | 2. grup amaç | 2. grup geri b. | 3a amaç | 3a geri b. | 3b amaç | 3b geri b. | Üretim döngü |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| *Başlangıç kuralı* | 0,241 | 0,241 | 0,207 | 0,207 | 0,906 | 0,906 | 0,467 | 0,467 | – |
| Gemma 3 1B | 0,232 (%14) | 0,189 (%33) | 0,196 (%18) | 0,171 (%34) | 0,906 (%17) | 0,858 (%33) | 0,445 (%13) | 0,427 (%28) | 0,000 (%0) |
| Gemma 3 4B | 0,232 (%46) | 0,236 (%5) | 0,193 (%48) | 0,206 (%11) | 0,892 (%56) | 0,906 (%0) | 0,467 (%72) | 0,467 (%18) | 0,000 (%0) |
| Gemma 3 12B | 0,302 (%61) | 0,446 (%64) | 0,250 (%48) | 0,337 (%50) | 0,655 (%56) | 0,682 (%33) | eksik | eksik | 0,081 (%37) |

3 tekrar, Kaggle T4. Üretimin açıklama ve örnekli koşullarında üç modelin de makro-F1'i 0 ya da 0'a yakındır (12B örnekli 0,011, 51
denemenin 3'ü geçerli). 3b için 12B "eksik, raporlanmadı" (107/108; K-54 eki).

**Tablo 8.4. Boyut ailesi (birincil ölçüt A; kesin Wilcoxon; Holm aile içinde, 8 test)**

| Karşılaştırma | Grup / koşul | n kural | Ortalamalar | Fark [%95 GA] | r | p | Holm p |
|---|---|---:|---|---|---:|---:|---:|
| 4B − 1B | 1. grup / amaç | 12 | 0,232 → 0,232 | 0,000 [−0,005; +0,005] | +0,20 | 0,875 | 1,000 |
| 4B − 1B | 1. grup / geri bildirim | 12 | 0,189 → 0,236 | +0,048 [+0,009; +0,096] | +0,79 | 0,078 | 0,234 |
| 4B − 1B | 2. grup / amaç | 16 | 0,196 → 0,193 | −0,003 [−0,034; +0,026] | −0,02 | 1,000 | 1,000 |
| 4B − 1B | 2. grup / geri bildirim | 16 | 0,171 → 0,206 | +0,035 [+0,009; +0,065] | +0,78 | 0,027 | 0,164 |
| 12B − 4B | 1. grup / amaç | 12 | 0,232 → 0,302 | +0,070 [+0,025; +0,126] | +0,88 | 0,0068 | **0,048** |
| 12B − 4B | 1. grup / geri bildirim | 12 | 0,236 → 0,446 | +0,209 [+0,058; +0,377] | +0,70 | 0,042 | 0,177 |
| 12B − 4B | 2. grup / amaç | 16 | 0,193 → 0,250 | +0,057 [+0,012; +0,102] | +0,62 | 0,035 | 0,177 |
| 12B − 4B | 2. grup / geri bildirim | 16 | 0,206 → 0,337 | +0,130 [+0,059; +0,199] | +0,78 | 0,0054 | **0,043** |

Holm p < 0,05 olanlar kalın. Ek ölçüt B'de (geçersiz = 0) 12B − 4B geri bildirim farkları daha büyüktür ve anlamlıdır (1. grup
0,000 → 0,362, Holm p = 0,003; 2. grup 0,018 → 0,237, Holm p < 0,001); 4B − 1B testlerinin hiçbiri B'de anlamlı değildir.

**Bulgular.**
- **1B'den 4B'ye geçiş onarımı iyileştirmedi.** Dört testin hiçbiri anlamlı değildir; iki model de başlangıç kuralının çevresinde kalır.
  4B'nin geri bildirim koşulunda geçerli çıktı oranı çok düşüktür (%5 ve %11): A ölçütünde başlangıç kuralını korur, B ölçütünde
  1B'den bile kötüdür.
- **4B'den 12B'ye geçiş onarımı iyileştirdi**, ama iki testte anlamlıdır: 1. grup amaç (+0,070, Holm p = 0,048) ve 2. grup geri bildirim
  (+0,130, Holm p = 0,043). 12B, geri bildirimi kullanabilen tek ince ayarsız Gemma modelidir (1. grup amaç 0,302 → geri bildirim 0,446).
  Öteki iki 12B − 4B farkı aynı yöndedir ve GA'ları sıfırı kapsamaz, ama Holm sonrası anlamlı değildir.
- **3a'da 12B en düşük değeri aldı (betimsel).** 12B, 3a'da başlangıç kuralının en çok altına düşen Gemma modelidir (0,906 → amaç 0,655,
  geri bildirim 0,682). 3a'daki boyut karşılaştırmaları 6 görevle betimsel olduğundan bu, "daha istekli düzenleme iyi çalışan kuralları
  bozabilir" olasılığına yalnız işaret eder.
- **Üretimde büyüklük yetmedi.** Üç model de sıfırdan geçerli kural üretmekte başarısız kaldı; 12B yalnız döngü koşulunda 51 denemenin
  19'unda geçerli kural üretti (makro-F1 0,081).

**İnce ayarla karşılaştırma (betimsel).** İnce ayarsız 12B'nin 1. grup geri bildirim değeri (0,446), kontrollü bozmalarla ince ayar
yapılmış 8B Llama'nın (0,708) ve 3,8B Phi'nin (0,414) arasındadır. 2. grupta ise 12B (0,337) yalnız sentetik bozmalarla eğitilen
Llama-LoRA'dan (0,259) yüksek, gerçek örnekli K-53 modeline (0,333) yakındır. Bu karşılaştırmalar farklı aileleri ve kısmen farklı
ortamları içerdiği için test edilmedi ve aynı ailede ince ayarlı bir model ölçülmedi; bu yüzden "ince ayar büyüklükten daha etkilidir"
sonucu çıkarılamaz. Yalnız şu söylenebilir: bu çalışmada ince ayarsız 12B, görülen bozmalarda ince ayarlı 8B Llama'nın gerisinde ve ince
ayarlı 3,8B Phi'ye yakın kaldı; görülmeyen bozmalarda gerçek örnekli Llama modeline yakın bir değer aldı; hepsi referans modelin (0,930)
çok altındadır.

## 8.3 Eğitimde görülmeyen olay kategorileri

**Düzen.** LoRA modelleri yalnız süreç oluşturma kurallarıyla eğitildi. Öğrenilen becerinin başka olay türlerine taşınıp taşınmadığını
görmek için hat dört yeni kategoriye genişletildi ve beş kuralda ölçüldü (Bölüm 5.7.3; K-56): kayıt defteri (R1), ağ bağlantısı (N1),
dosya olayı (F1, F3) ve servis kurulumu (S1). Görevler, koşullar, ayarlar ve ölçütler süreç deneyiyle aynıdır; değişen yalnız veri ve
istemdeki kategori bilgisidir. Bir kuralın eşleşmesi logsource'unun baktığı olay kimlikleriyle sınırlanır. Llama ile Llama-LoRA Colab'da,
Phi ile Phi-LoRA Kaggle'da ölçüldü; her LoRA − taban karşılaştırması kendi ortamı içindedir. Gemma 3 4B'nin koşusu 18/141'de durdu ve
**ölçülemedi** (Bölüm 6.3, 9.3). Kategori başına 1–2 kural ve az test hedefi olduğu için (R1 6, N1 23, F1 8, F3 6, S1 4) analiz
betimseldir; hiçbir kategori için "kapsandı" denmez.

**Tablo 8.5. Yeni kategoriler: kural düzeyi makro-F1 (ölçüt A) ve parantez içinde geçerli çıktı sayısı**

| Model | Gerçek hata amaç | Gerçek hata geri b. | Kontrollü bozma amaç | Kontrollü bozma geri b. | Üretim açıklama | Üretim örnekli | Üretim döngü |
|---|---:|---:|---:|---:|---:|---:|---:|
| *Başlangıç kuralı* | 0,596 | 0,596 | 0,214 | 0,214 | – | – | – |
| Llama 3.1 8B | 0,548 (12/15) | 0,522 (11/15) | 0,144 (10/33) | 0,190 (11/33) | 0,013 (5/15) | 0,000 (4/15) | 0,138 (7/15) |
| Llama-LoRA (sentetik) | 0,539 (15/15) | 0,404 (13/15) | 0,241 (32/33) | 0,308 (33/33) | 0,229 (15/15) | 0,384 (15/15) | 0,300 (15/15) |
| Phi-4-mini | 0,556 (5/15) | 0,556 (4/15) | 0,214 (12/33) | 0,211 (10/33) | 0,000 (0/15) | 0,000 (0/15) | 0,000 (0/15) |
| Phi-LoRA (sentetik) | 0,623 (15/15) | 0,594 (15/15) | 0,261 (32/33) | 0,264 (31/33) | 0,000 (4/15) | 0,000 (7/15) | 0,102 (12/15) |

5 kural, 3 tekrar; gerçek hata 5 görev, kontrollü bozma 11 görev (kurallara dağılımı dengesiz olduğundan önce kural içinde, sonra
kurallar arası ortalandı). Logsource'u kuralın kategorisine bakmayan geçerli çıktı sayısı dört modelde de 0'dır. S1'in doğrulama
bölümünde hedef olmadığı için bu kuralda aday seçimi geliştirme F1'iyle yapıldı (K-56 eki).

**Bulgular.**
- **Kontrollü bozmalarda küçük ve tutarlı bir aktarım.** İki LoRA modeli de bu kategorilerde geçerli çıktı oranını %94–100'e çıkardı ve
  başlangıç kuralının biraz üstüne geçti (Llama-LoRA geri bildirim 0,308, Phi-LoRA 0,264; başlangıç 0,214). Kural düzeyinde LoRA − taban
  farkları pozitiftir (Llama amaç +0,097 [%95 GA +0,018; +0,185], geri bildirim +0,118 [+0,018; +0,223]; Phi +0,046 [0,000; +0,099]
  ve +0,053 [0,000; +0,133]); geri bildirim koşulunda beş kuralın hiçbirinde LoRA tabandan kötü değildir (amaç koşulunda Llama-LoRA
  bir kuralda çok az geridedir). GA'lar beş kurala dayandığı için yalnız aralık olarak verilir ve yorumlanmaz. Ama kazanç,
  aynı bozma türlerinin süreç oluşturma kurallarındaki kazancından (Llama +0,45) çok küçüktür: bozma kalıbı tanınsa bile yeni
  kategorinin alanlarında doğru düzeltme çoğu zaman yapılamamıştır.
- **Gerçek hatalarda aktarım yok.** Hiçbir model gerçek hata görevlerinde başlangıç kuralını tutarlı biçimde iyileştirmedi. Llama-LoRA
  geri bildirim koşulunda en kötü sonucu verdi (0,596 → 0,404; beş kuralın dördü kötüleşti; LoRA − taban −0,119 [−0,286; +0,110]); yalnız Phi-LoRA amaç koşulunda başlangıcın
  üstündedir (0,623). Bu tablo süreç oluşturmadaki 3a ve 3b sonuçlarıyla aynı yöndedir.
- **Üretimde Llama-LoRA'nın üstünlüğü sürüyor.** Llama-LoRA yeni kategorilerde de her denemede geçerli kural üretti ve tabanı belirgin
  biçimde geçti (örnekli 0,000 → 0,384; beş kuralın beşinde). Phi-LoRA ise bu kategorilerde çoğunlukla geçersiz ya da hiçbir hedefi
  yakalamayan kurallar üretti (örnekli: 15 denemenin 7'si geçerli, makro-F1 0).

Kategori sayısının ve kural başına hedef sayısının küçüklüğü nedeniyle bu sonuçlar "eğitimde görülmemiş kategorilerde bir deneme" olarak
okunmalıdır; beş kuralda bootstrap güven aralıkları kararsızdır ve yorumlanmamıştır.

## 8.4 Geri bildirim mekanizması: geliştirme kapısı (keşifsel)

<!-- Kaynak: gelistirme_kapisi.txt (D-26: 858 kontrol, fark 0). -->

Bölüm 7 ve 8.1–8.3, modellerin iyi çalışan kuralları sık sık bozduğunu gösterdi; en belirgin örnek 3a'dır. K-53'te bunun için önceden
basit bir mekanizma tanımlanmıştı: modelin düzeltmesi yalnız **geliştirme** bölümündeki FP+FN toplamını kesin olarak azaltıyorsa kabul
edilir, aksi hâlde (geçersiz çıktı, eşitlik ya da artış) başlangıç kuralı yerinde kalır. Karar test bölümüne bakmadan verilir ve yeni
model koşusu gerektirmez; değerler mevcut deneme kayıtlarından hesaplandı. Önceki sonuçlar bilindiği için bu analiz **keşifsel ve
betimseldir**; test yapılmadı ve ana sonuçların yerine geçmez (K-53 geliştirme kapısı uygulama notu).

**Tablo 8.6. Geliştirme kapısının etkisi, geri bildirim koşulu: makro-F1 (ölçüt A) kapısız → kapılı ve parantez içinde kötüleştirilen kural sayısı (kapılı; kapısız)**

| Model | 1. grup | 2. grup | 3a | 3b |
|---|---|---|---|---|
| *Başlangıç kuralı* | 0,241 | 0,207 | 0,906 | 0,467 |
| Llama 3.1 8B | 0,254 → 0,278 (2; 5) | 0,228 → 0,261 (3; 7) | 0,506 → 0,854 (2; 5) | 0,489 → 0,491 (0; 1) |
| Phi-4-mini | 0,240 → 0,243 (1; 4) | 0,193 → 0,212 (4; 6) | 0,906 → 0,906 (0; 0) | 0,423 → 0,467 (0; 1) |
| Llama-LoRA (sentetik) | 0,708 → 0,681 (1; 0) | 0,259 → 0,291 (1; 6) | 0,781 → 0,837 (2; 3) | 0,453 → 0,546 (0; 2) |
| Phi-LoRA (sentetik) | 0,414 → 0,425 (0; 1) | 0,220 → 0,264 (1; 5) | 0,644 → 0,906 (0; 4) | 0,529 → 0,550 (0; 1) |
| Llama-LoRA (K-53, gerçek örnekli) | 0,610 → 0,597 (0; 0) | 0,333 → 0,345 (1; 2) | 0,726 → 0,878 (1; 4) | 0,522 → 0,547 (0; 0) |
| Llama-LoRA (K-53, tam) | 0,610 → 0,593 (0; 0) | 0,350 → 0,366 (2; 4) | 0,844 → 0,909 (1; 2) | 0,469 → 0,532 (0; 2) |
| Gemma 3 12B | 0,446 → 0,478 (1; 3) | 0,337 → 0,345 (1; 3) | 0,682 → 0,858 (1; 3) | eksik |

Kural sayısı: 1. grup 12, 2. grup 16, 3a ve 3b 6. Amaç koşulu ve öteki modeller (Gemma 1B ve 4B, K-53 gerçek örneksiz)
`gelistirme_kapisi.txt` dosyasındadır. Farklar yuvarlanmamış değerlerden hesaplandı. 12B'nin 3b kayıtları eksik olduğundan (107/108) raporlanmadı.

**Bulgular.**
- **Kapı kötüleştirmeyi belirgin biçimde azalttı.** Tablodaki bütün model ve gruplarda kötüleştirilen kural sayısı azaldı ya da aynı
  kaldı; tek istisna sentetik Llama-LoRA'nın 1. grubudur (0 → 1). En büyük etki gerçek hatalardadır: 3a'da kapılı değerler başlangıç
  kuralına yaklaştı ya da ona ulaştı (ör. Llama 0,506 → 0,854; Phi-LoRA 0,644 → 0,906), 3b'de LoRA modellerinin hepsi başlangıç
  kuralının üstüne çıktı (0,532–0,550; başlangıç 0,467; 6 kural, keşifsel).
- **Kapının bir bedeli var.** Görülen bozmalarda (1. grup) LoRA ile eğitilen Llama modellerinin makro-F1'i biraz düştü (−0,013 ile
  −0,028): testte iyileştiren bazı düzeltmeler geliştirme bölümündeki FP+FN toplamını azaltmadığı için reddedildi.
- **Kapı bir onarım becerisi yaratmaz.** Kapı yalnız zararı sınırlar; 3a'da hiçbir model başlangıç kuralını belirgin biçimde aşmadı ve
  kötüleştirilen kural sayısı her yerde sıfıra inmedi, çünkü geliştirme bölümündeki iyileşme her zaman test bölümüne taşınmaz.

Bu sonuç, doğrulanması gereken bir öneriyi düşündürür: dil modelinin önerdiği bir kural düzeltmesi, etiketli geliştirme olaylarında hatayı
azaltmıyorsa uygulanmamalıdır (Bölüm 10.6). Analiz keşifsel olduğundan, kapının etkisi yeni bir ölçümde önceden tanımlanmış bir
testle doğrulanmalıdır.

## 8.5 Komut varyasyonlarına dayanıklılık

<!-- Kaynak: varyasyon_alt_grup.txt (D-25: 396 + 396 kontrol, fark 0). -->

Bölüm 5.7.1'deki sentetik varyasyon setiyle, kuralların aynı saldırı komutunun yazım biçimi değiştiğinde de yakalayıp yakalamadığı
ölçüldü. Setin ikinci sürümünde her kural için bir temel komut ve onun yalnız bir özelliği değiştirilmiş biçimleri vardır: parametre
sırası, büyük/küçük harf, tam yol, boşluk, kodlama/gizleme ve zincirli komut. Ölçü duyarlılıktır (hedef olayların yakalanma oranı);
modellerin ana deneydeki geçerli çıktıları kullanılır, geçersiz çıktılar sayılmaz. Bu yüzden her model farklı sayıda kural üzerinde
ölçülür (zincir türü dışında 10–17) ve sonuçlar betimseldir.

**Tablo 8.7. Varyasyon türüne göre duyarlılık (eşleştirilmiş set; parantez içinde kural sayısı)**

| Kural kaynağı | Temel | Sıra | Harf | Yol | Boşluk | Kodlama | Zincir |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hazır SigmaHQ kuralı | 1,000 (17) | 0,929 (14) | 1,000 (17) | 1,000 (17) | 1,000 (17) | 0,467 (15) | 1,000 (4) |
| Llama, düzeltme | 0,553 (13) | 0,559 (12) | 0,553 (13) | 0,553 (13) | 0,557 (13) | 0,368 (11) | 0,526 (4) |
| Llama-LoRA, düzeltme | 0,854 (13) | 0,765 (12) | 0,854 (13) | 0,854 (13) | 0,854 (13) | 0,399 (11) | 0,917 (4) |
| Phi-LoRA, düzeltme | 0,626 (13) | 0,616 (12) | 0,626 (13) | 0,626 (13) | 0,626 (13) | 0,292 (11) | 0,478 (4) |
| Llama, üretim | 0,576 (17) | 0,569 (14) | 0,576 (17) | 0,510 (17) | 0,576 (17) | 0,131 (15) | 0,420 (4) |
| Llama-LoRA, üretim | 0,588 (17) | 0,563 (14) | 0,588 (17) | 0,562 (17) | 0,549 (17) | 0,393 (15) | 0,417 (4) |
| Phi-LoRA, üretim | 0,549 (17) | 0,572 (14) | 0,549 (17) | 0,548 (17) | 0,544 (17) | 0,153 (15) | 0,458 (4) |

Phi ve Gemma'nın üretimde geçerli çıktısı olmadığından üretim satırları yoktur; Phi ve Gemma düzeltme satırları kaynak dosyadadır.
Zincir türünde 4 kural vardır; etiketleme programının üç sınırı nedeniyle üç olay sayıma girmedi (Bölüm 5.7.1). Sütunlar farklı
kural kümelerine dayandığı için tablodaki ortalamalar sütunlar arasında doğrudan karşılaştırılmaz; aşağıdaki farklar her kaynakta
aynı kurallar üzerinden hesaplanan eşleştirilmiş farklardır (kaynak dosyada ayrı tablo).

**Bulgular.**
- **Harf, yol ve boşluk değişiklikleri hemen hiç etki etmedi.** Bütün kaynaklarda bu üç türdeki duyarlılık temel komutla aynı ya da
  ona çok yakındır (eşleştirilmiş farklar en çok −0,07); Sigma'nın büyük/küçük harfe duyarsız eşleşmesi ve `endswith` gibi
  değiştiriciler bunu sağlar. Parametre sırasının değişmesi hazır kurallarda (−0,071) ve Llama-LoRA'nın düzelttiği kurallarda (−0,076)
  küçük bir düşüş yarattı.
- **Kodlama ve gizleme bütün kuralların ortak zayıflığıdır.** Hazır SigmaHQ kuralları bile kodlanmış ya da adı değiştirilmiş komutların
  yarısından fazlasını kaçırdı (0,467); model kurallarında düşüş 0,17–0,44 aralığındadır. Bu türün içinde, adı değiştirilmiş araçlarda
  (ATT&CK T1036.003; 11 olay) hazır kuralların duyarlılığı 0,636, komut gizlemede (T1027.010; 4 olay) 0'dır.
- **Hedefe benzeyen zararsız komutlarda yanlış alarm.** İlk sürümdeki 50 zararsız olayda (17 kural; kural başına üçten az) hazır kurallar
  %7,8 oranında yanlış alarm verdi; LoRA modellerinin kuralları %9,4–22,2, taban modellerinkiler %22,0–32,9 arasındadır.

Bu sonuçlar, modellerin ürettiği ya da onardığı kuralların yazım değişikliklerine karşı hazır kurallar kadar dayanıklı olduğunu, ama
kodlama ve gizlemeye karşı onlar kadar kırılgan kaldığını gösterir. Set yapay zekâ yardımıyla yazıldığı ve alt grup başına olay az
olduğu için bu bir dayanıklılık denemesidir; gerçek saldırı çeşitliliğinin ölçüsü değildir.

## 8.6 Sentetikten gerçeğe: aktarım özeti

Tablo 8.8, sentetik Llama-LoRA'nın kazancını eğitim dağılımından uzaklaştıkça sıralar: önce eğitimdeki bozma türleri ve olay kaynağı,
sonra aynı türlerin farklı bir kaynakta ve farklı kategorilerde görünümü, sonra görülmeyen türler ve en sonda gerçek hatalar.

**Tablo 8.8. Eğitim dağılımından uzaklaştıkça aktarım (geri bildirim koşulu, ölçüt A)**

| Değerlendirme | Eğitime göre ne değişti | Başlangıç | Llama | Llama-LoRA (sentetik) | Fark | Kanıt düzeyi | Gerçek örnekli K-53 − gerçek örneksiz |
|---|---|---:|---:|---:|---:|---|---:|
| 1. grup | hiçbiri (aynı türler, aynı kaynak) | 0,241 | 0,254 | 0,708 | +0,454 | onaylayıcı, Holm p = 0,010 | −0,015 |
| OTRF | olay kaynağı | 0,357 | 0,309 | 0,624 | +0,315 | betimsel (8 kural) | – |
| Yeni kategoriler, kontrollü bozma | olay kategorisi | 0,214 | 0,190 | 0,308 | +0,118 | betimsel (5 kural) | – |
| 2. grup | bozma türü | 0,207 | 0,228 | 0,259 | +0,031 | onaylayıcı, Holm p = 0,965 | +0,097 (Holm p = 0,026) |
| 3a | gerçek hata (güncel kural) | 0,906 | 0,506 | 0,781 | +0,275 | onaylayıcı, Holm p = 0,875 | −0,132 |
| 3b | gerçek hata (SigmaHQ geçmişi) | 0,467 | 0,489 | 0,453 | −0,036 | betimsel (6 kural) | +0,101 |
| Yeni kategoriler, gerçek hata | gerçek hata ve kategori | 0,596 | 0,522 | 0,404 | −0,119 | betimsel (5 kural) | – |

Son sütun, aynı ortamda eğitilen gerçek örnekli ve gerçek örneksiz K-53 modellerinin farkıdır (Bölüm 7.3, 7.4); OTRF ve yeni kategorilerde
K-53 modelleri ölçülmedi. 3a'da Llama-LoRA tabandan iyi olsa da her iki model de başlangıç kuralının altındadır.

Tablo üç düzeyli bir resim çizer:
1. **Bozma türü aynı kaldıkça kazanç kısmen taşınıyor görünür,** olay kaynağı (OTRF) ya da olay kategorisi değişse bile; ama kategori
   değişince kazanç belirgin biçimde küçülür. Bu iki satır betimseldir (8 ve 5 kural).
2. **Bozma türü değişince kazanç kaybolur.** Sentetik modelin 2. gruptaki farkı anlamsızdır; bu düzeyde kazanç ancak eğitime gerçek
   düzeltme örnekleri eklenince ortaya çıkar (+0,097, Holm p = 0,026).
3. **Gerçek hatalarda tutarlı bir kazanç yoktur.** Sentetik model, kapısız ölçümde, gerçek hata gruplarının hiçbirinde başlangıç
   kuralını aşamadı (geliştirme kapısıyla 3b'de aştı; Bölüm 8.4, keşifsel); gerçek
   örnekli eğitimin etkisi 3b'de olumlu, 3a'da olumsuzdur ve iki grup da betimseldir.

Bu sonuç, tezin ana sorusuna verilen cevabı özetler: küçük ve ince ayarlı dil modelleri sentetik bozmalardan öğrendikleri onarımı aynı
türden bozmalara farklı veri ve kategorilerde de kısmen taşıyabilir, ama bu beceri yeni bozma türlerine ve gerçek kural hatalarına
yalnız sınırlı biçimde aktarılır.
