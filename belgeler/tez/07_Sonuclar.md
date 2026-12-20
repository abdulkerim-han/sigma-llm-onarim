# 7. Bulgular (Results)

<!-- Taslak 1, 19.12.2026. Bütün sayılar denetlenmiş çıktılardan: istatistik_K44.txt (D-8), istatistik_grup2_3b.txt (D-16),
     istatistik_k53.txt (D-17), otrf_dis_dogrulama.txt (D-11), denetim_referans_tablo.json (D-19). Tablo 7.1–7.3 ve Şekil 7.1–7.3
     kodlar/analiz/tez_tablolari.py ile üretildi; betik her makro-F1 hücresini (202 hücre) denetlenmiş özetlerle karşılaştırır.
     Ablasyon (K-53), boyut (K-54) ve yeni kategori (K-56) sonuçları Bölüm 8'dedir. -->

Bu bölüm, önceden sabitlenen ölçütlerle (Bölüm 3.6) elde edilen sonuçları verir. Bütün değerler test bölümündendir; birincil ölçüt kural
düzeyi makro-F1'in A tanımıdır (geçersiz düzeltmede başlangıç kuralı yerinde kalır, geçersiz üretim 0 sayılır). İstatistik testleri kural
düzeyinde kesin Wilcoxon işaretli sıra testidir; çoklu karşılaştırma için Holm düzeltmesi, belirsizlik için 10.000 örneklemli bootstrap
güven aralığı (GA) verilir. Claude Sonnet 5.5 bir referans noktasıdır: tek tekrarla koşulmuştur ve hiçbir teste girmez. Bütün F1 değerleri
yazar onaylı etiketlere dayanır; bağımsız çift etiketleme sonuçlanınca etiketi değişen görevler yeniden ölçülür (K-49 eki).

## 7.1 Genel tablo

Tablo 7.1 onarım görevinin, Tablo 7.2 sıfırdan üretimin bütün sonuçlarını bir arada verir. Şekil 7.1 aynı sonuçların özünü, en iyi
yerel modeller ve referans modelle, üç test grubu boyunca gösterir.

![Şekil 7.1](sekiller/sekil_7_1_aktarim.png)

*Şekil 7.1. Geri bildirim koşulunda onarım başarısı. Kesikli çizgi, modele verilen bozuk kuralın kendi test F1'idir; çizginin üstü
iyileşme, altı kötüleşmedir. Görülen bozmalarda ince ayarın getirdiği büyük artış, görülmeyen bozmalarda ve gerçek hatalarda
küçülür; 3a'da LoRA modelleri başlangıç kuralının altına düşer. Güçlü referans model dört grupta da yüksek kalır.*

**Tablo 7.1. Onarım görevi: test bölümünde kural düzeyi makro-F1 (ölçüt A) ve parantez içinde geçerli çıktı oranı**

| Model | 1. grup amaç | 1. grup geri b. | 2. grup amaç | 2. grup geri b. | 3a amaç | 3a geri b. | 3b amaç | 3b geri b. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| *Başlangıç kuralı* | 0,241 | 0,241 | 0,207 | 0,207 | 0,906 | 0,906 | 0,467 | 0,467 |
| Llama 3.1 8B | 0,234 (%54) | 0,254 (%51) | 0,239 (%53) | 0,228 (%55) | 0,865 (%33) | 0,506 (%67) | 0,466 (%38) | 0,489 (%41) |
| Phi-4-mini | 0,210 (%26) | 0,240 (%23) | 0,184 (%29) | 0,193 (%27) | 0,763 (%28) | 0,906 (%0) | 0,401 (%13) | 0,423 (%21) |
| Gemma 3 4B | 0,254 (%36) | 0,232 (%4) | 0,193 (%48) | 0,206 (%11) | 0,906 (%33) | 0,906 (%0) | 0,467 (%72) | 0,467 (%18) |
| Phi-LoRA | 0,366 (%99) | 0,414 (%98) | 0,202 (%100) | 0,220 (%99) | 0,789 (%100) | 0,644 (%94) | 0,421 (%100) | 0,529 (%97) |
| Llama-LoRA (sentetik) | 0,670 (%100) | 0,708 (%100) | 0,232 (%100) | 0,259 (%100) | 0,779 (%100) | 0,781 (%100) | 0,361 (%100) | 0,453 (%95) |
| Llama-LoRA (K-53, gerçek örneksiz) | 0,659 (%100) | 0,625 (%100) | 0,218 (%100) | 0,236 (%100) | 0,830 (%100) | 0,858 (%100) | 0,319 (%100) | 0,422 (%100) |
| Llama-LoRA (K-53, gerçek örnekli) | 0,529 (%100) | 0,610 (%100) | 0,309 (%100) | 0,333 (%97) | 0,798 (%100) | 0,726 (%100) | 0,470 (%97) | 0,522 (%100) |
| Llama-LoRA (K-53, tam) | 0,578 (%98) | 0,610 (%100) | 0,280 (%99) | 0,350 (%98) | 0,906 (%100) | 0,844 (%94) | 0,442 (%100) | 0,469 (%100) |
| **Claude Sonnet 5.5 (referans)** | 0,861 (%89) | 0,968 (%96) | 0,931 (%95) | 0,930 (%94) | 0,906 (%83) | 1,000 (%67) | 0,932 (%92) | 0,961 (%92) |

Test hedefi olan kural sayısı: 1. grup 12, 2. grup 16, 3a 6, 3b 6. Yerel modeller 3 tekrar, referans 1 tekrar. 3b'nin geçerlilik
oranı testte ölçülebilen 13 görev üzerindendir (yerel modellerde 13 × 3 = 39 deneme, referansta 13). 1. grup eğitimde görülen,
2. grup görülmeyen bozma türleridir; 3a güncel SigmaHQ kuralının kendi hatası, 3b SigmaHQ geçmişinde geliştiricinin sonradan düzelttiği
eski sürümdür. "Sentetik" LoRA yalnız kontrollü bozmalarla, K-53 modelleri aynı ortamda yeniden eğitilmiş üç veri setiyle eğitildi (Bölüm 6). 1. grup, 3a ve üretimdeki taban, Phi-LoRA ve sentetik Llama-LoRA ölçümleri yerelde (RTX 3050), 2. grup, 3b ve bütün K-53 ölçümleri Kaggle T4'te yapıldı; ortam eşitliği K-47 ekinde denetlendi. Test desteği (hedef olay sayısı) 0 olan kural F1 ortalamalarına girmez (K-44 madde 2).

**Tablo 7.2. Sıfırdan üretim: test bölümünde kural düzeyi makro-F1 (ölçüt A; geçersiz üretim = 0) ve geçerli çıktı oranı**

| Model | Açıklama | Örnekli | Döngü |
|---|---:|---:|---:|
| Llama 3.1 8B | 0,184 (%63) | 0,196 (%41) | 0,313 (%78) |
| Phi-4-mini | 0,000 (%0) | 0,000 (%0) | 0,000 (%0) |
| Gemma 3 4B | 0,000 (%0) | 0,000 (%0) | 0,000 (%0) |
| Phi-LoRA | 0,031 (%22) | 0,399 (%90) | 0,516 (%100) |
| Llama-LoRA (sentetik) | 0,340 (%100) | 0,528 (%100) | 0,470 (%100) |
| Llama-LoRA (K-53, gerçek örneksiz) | 0,391 (%100) | 0,506 (%100) | 0,483 (%100) |
| Llama-LoRA (K-53, gerçek örnekli) | 0,343 (%96) | 0,533 (%100) | 0,628 (%100) |
| Llama-LoRA (K-53, tam) | 0,374 (%98) | 0,430 (%100) | 0,445 (%100) |
| **Claude Sonnet 5.5 (referans)** | 0,981 (%100) | 0,981 (%100) | 0,969 (%100) |

16 kural. Açıklama: yalnız amaç ve alanlar; örnekli: ek olarak geliştirme bölümünden 5 hedef ve 5 kapsam dışı olay; döngü: örnekli çıktıdan
başlayıp en çok 2 tur geri bildirim (toplam en çok 3 aday).

## 7.2 Eğitimde görülen bozmalar (1. grup)

LoRA ince ayarı, eğitimde kullanılan türden bozmaların onarımını belirgin biçimde iyileştirdi (Tablo 7.3). Llama'da makro-F1 amaç
koşulunda 0,234'ten 0,670'e, geri bildirim koşulunda 0,254'ten 0,708'e çıktı; iki fark da Holm düzeltmesinden sonra anlamlıdır ve
sıfır olmayan kural farklarının hepsi pozitiftir. Taban modeller bozuk kuralı neredeyse hiç iyileştiremedi: üçünün de makro-F1'i başlangıç kuralının
(0,241) çevresindedir. Phi-LoRA'da artış (+0,16 ve +0,17) aynı yöndedir ama 14 testlik ailede Holm sonrası anlamlılık sınırının üstünde
kaldı (0,070 ve 0,094).

**Tablo 7.3. Onaylayıcı testler (birincil ölçüt A; kural düzeyi; kesin Wilcoxon, Holm aile içinde)**

*Not: K-46 ve K-53 aileleri ölçümden önce yazıldı. K-44 aileleri eski (Kasım) sonuçlar görüldükten sonra, ama bu tablodaki yeniden
hesaptan önce yazıldı; bu nedenle KARARLAR'da "plandan sapma" olarak kayıtlıdır.*

| Aile | Karşılaştırma | Grup / koşul | n kural (≠0) | Ortalamalar | Fark [%95 GA] | r | p | Holm p |
|---|---|---|---:|---|---|---:|---:|---:|
| K-44 | Llama-LoRA − Llama | 1. grup / amaç | 12 (12) | 0,234 → 0,670 | +0,437 [+0,307; +0,579] | +1,00 | 0,0005 | **0,006** |
| K-44 | Llama-LoRA − Llama | 1. grup / geri bildirim | 12 (11) | 0,254 → 0,708 | +0,454 [+0,308; +0,602] | +1,00 | 0,0010 | **0,010** |
| K-44 | Phi-LoRA − Phi | 1. grup / amaç | 12 (8) | 0,210 → 0,366 | +0,156 [+0,068; +0,256] | +1,00 | 0,0078 | 0,070 |
| K-44 | Phi-LoRA − Phi | 1. grup / geri bildirim | 12 (9) | 0,240 → 0,414 | +0,173 [+0,063; +0,312] | +0,91 | 0,0117 | 0,094 |
| K-44 | Llama-LoRA − Llama | 3a / amaç | 6 (4) | 0,865 → 0,779 | −0,086 [−0,213; +0,032] | −0,40 | 0,625 | 1,000 |
| K-44 | Llama-LoRA − Llama | 3a / geri bildirim | 6 (6) | 0,506 → 0,781 | +0,275 [−0,047; +0,617] | +0,57 | 0,250 | 0,875 |
| K-44 | Phi-LoRA − Phi | 3a / amaç | 6 (3) | 0,763 → 0,789 | +0,026 [−0,144; +0,180] | 0,00 | 1,000 | 1,000 |
| K-44 | Phi-LoRA − Phi | 3a / geri bildirim | 6 (4) | 0,906 → 0,644 | −0,262 [−0,441; −0,097] | −1,00 | 0,125 | 0,875 |
| K-44 | Llama-LoRA − Llama | Üretim / açıklama | 16 (12) | 0,184 → 0,340 | +0,156 [−0,004; +0,337] | +0,49 | 0,151 | 0,875 |
| K-44 | Llama-LoRA − Llama | Üretim / örnekli | 16 (14) | 0,196 → 0,528 | +0,331 [+0,200; +0,456] | +0,94 | 0,0006 | **0,007** |
| K-44 | Llama-LoRA − Llama | Üretim / döngü | 16 (13) | 0,313 → 0,470 | +0,157 [+0,016; +0,312] | +0,49 | 0,127 | 0,875 |
| K-44 | Phi-LoRA − Phi | Üretim / açıklama | 16 (4) | 0,000 → 0,031 | +0,031 [0,000; +0,082] | +1,00 | 0,125 | 0,875 |
| K-44 | Phi-LoRA − Phi | Üretim / örnekli | 16 (13) | 0,000 → 0,399 | +0,399 [+0,278; +0,514] | +1,00 | 0,0002 | **0,003** |
| K-44 | Phi-LoRA − Phi | Üretim / döngü | 16 (15) | 0,000 → 0,516 | +0,516 [+0,393; +0,646] | +1,00 | 0,0001 | **0,001** |
| K-46 | Llama-LoRA − Llama | 2. grup / amaç | 16 (16) | 0,239 → 0,232 | −0,008 [−0,054; +0,039] | −0,10 | 0,744 | 0,965 |
| K-46 | Llama-LoRA − Llama | 2. grup / geri bildirim | 16 (16) | 0,228 → 0,259 | +0,031 [−0,022; +0,092] | +0,26 | 0,376 | 0,965 |
| K-46 | Phi-LoRA − Phi | 2. grup / amaç | 16 (14) | 0,184 → 0,202 | +0,019 [−0,012; +0,049] | +0,37 | 0,241 | 0,965 |
| K-46 | Phi-LoRA − Phi | 2. grup / geri bildirim | 16 (16) | 0,193 → 0,220 | +0,027 [−0,017; +0,070] | +0,32 | 0,274 | 0,965 |
| K-53 | gerçek örnekli − gerçek örneksiz | 1. grup / amaç | 12 (10) | 0,659 → 0,529 | −0,130 [−0,226; −0,045] | −0,85 | 0,0137 | 0,068 |
| K-53 | gerçek örnekli − gerçek örneksiz | 1. grup / geri bildirim | 12 (11) | 0,625 → 0,610 | −0,015 [−0,132; +0,107] | −0,18 | 0,638 | 1,000 |
| K-53 | gerçek örnekli − gerçek örneksiz | 2. grup / amaç | 16 (14) | 0,218 → 0,309 | +0,091 [+0,041; +0,141] | +0,87 | 0,0023 | **0,016** |
| K-53 | gerçek örnekli − gerçek örneksiz | 2. grup / geri bildirim | 16 (15) | 0,236 → 0,333 | +0,097 [+0,038; +0,153] | +0,80 | 0,0043 | **0,026** |
| K-53 | tam − gerçek örneksiz | 1. grup / amaç | 12 (9) | 0,659 → 0,578 | −0,081 [−0,150; −0,020] | −0,78 | 0,0391 | 0,117 |
| K-53 | tam − gerçek örneksiz | 1. grup / geri bildirim | 12 (10) | 0,625 → 0,610 | −0,015 [−0,107; +0,078] | −0,09 | 0,846 | 1,000 |
| K-53 | tam − gerçek örneksiz | 2. grup / amaç | 16 (16) | 0,218 → 0,280 | +0,062 [+0,018; +0,103] | +0,66 | 0,0176 | 0,070 |
| K-53 | tam − gerçek örneksiz | 2. grup / geri bildirim | 16 (16) | 0,236 → 0,350 | +0,114 [+0,063; +0,164] | +0,84 | 0,0017 | **0,013** |

Üç aile ayrı ayrı düzeltildi: LoRA − taban için 14 test (K-44 madde 5: 1. grup, 3a ve üretim), 2. grup için 4 test (K-46 madde 6),
K-53 için 8 test. Holm p < 0,05 olanlar kalın. "≠0": farkı sıfır olmayan kural sayısı; r: eşleştirilmiş sıra-iki serili korelasyon (etki
büyüklüğü). Birim kuraldır; sıfır farklar Wilcoxon'da çıkarılır, bootstrap'te tutulur. Bu yüzden iki yöntem aynı karşılaştırmada farklı
sonuç verebilir. Örneğin Phi-LoRA − Phi 3a geri bildirim satırında GA sıfırı kapsamaz (−0,262 [−0,441; −0,097]), ama yalnız 4 kuralda
fark sıfırdan farklıdır ve 4 çiftle kesin Wilcoxon'un verebileceği en küçük p 0,125'tir. Böyle durumlarda tez yalnız Holm sonucunu
"anlamlı" sayar. K-44'ün öteki üç ailesi (taban modellerde koşul, taban modeller arası, LoRA modellerinde koşul) ve 2. grubun ek aileleri
Ek D'de verilir; bunlardan biri yorumda kullanılıyorsa metinde ayrıca belirtilir. Taban modeller arası karşılaştırmada Phi − Llama
ve Gemma − Llama üretim satırları birebir aynıdır: iki modelin de hiç geçerli üretimi olmadığından ikisinin makro-F1'i 0'dır.

Gerçek hata grubu 3a'da LoRA − taban farklarının hiçbiri anlamlı değildir (Holm p ≥ 0,875); Phi-LoRA geri bildirim koşulunda kuralı
belirgin biçimde kötüleştirmiştir.

**OTRF dış doğrulaması.** Aynı modeller, OTRF Security-Datasets olaylarında 1. grup türünden bozmalarla da ölçüldü (8 ölçülebilir kural).
Bu olaylar eğitim ve geliştirme bölümlerine girmedi; yalnız iki olay metni eski eğitim setinin istemlerinde de geçer (D-15). Llama-LoRA
burada da başlangıç kuralını (0,357) belirgin biçimde aştı: amaç 0,696, geri bildirim 0,624; taban Llama ise başlangıcın altında kaldı
(0,258 ve 0,309). Görülen bozmalardaki kazanç böylece tek bir veri kaynağına bağlı görünmemektedir. OTRF'de kuralların çoğunda 1–3 hedef
bulunduğu ve bazı hedeflerin birbirinin yakın kopyası olduğu için bu sonuç betimsel verilir (D-11).

## 7.3 Eğitimde görülmeyen bozmalar (2. grup)

Yalnız kontrollü bozmalarla eğitilen LoRA modelleri, eğitimde görmedikleri bozma türlerinde birincil ölçütte tabana göre anlamlı bir
fark yaratmadı (dört testin dördünde Holm p = 0,965). Geçerli çıktı oranları %100'e yakın olmasına karşın makro-F1 başlangıç kuralının
(0,207) çevresinde kaldı (0,202–0,259). Bu sonuç, modellerin sözdizimi bakımından doğru düzenlemeler üretmeyi öğrendiği, ama yeni bir hatanın
nerede olduğunu bulmayı öğrenmediği yorumuyla uyumludur. Uçtan uca ölçüt B'de ise dört test de anlamlıdır (ör. Llama-LoRA − Llama geri bildirim
0,128 → 0,259, Holm p = 0,006; Phi-LoRA − Phi geri bildirim 0,028 → 0,214, Holm p < 0,001). Bu fark iki ölçütün tanımından gelir:
taban modellerin geçersiz çıktıları B'de 0 sayılır, A'da başlangıç kuralıyla değiştirilir. LoRA'nın 2. gruptaki katkısı dolayısıyla
doğru onarımdan çok geçerli çıktıdır.

Eğitim verisine SigmaHQ geçmişindeki geliştirici düzeltmelerinden türetilen örnekler eklemek (K-53) bu tabloyu kısmen değiştirdi.
Aynı ortamda ve aynı boyutta yeniden eğitilen iki model karşılaştırıldığında, gerçek örnekli model 2. grupta iki koşulda da anlamlı biçimde
daha iyidir (amaç +0,091, Holm p = 0,016; geri bildirim +0,097, Holm p = 0,026); daha büyük "tam" set de geri bildirim koşulunda anlamlıdır
(+0,114, Holm p = 0,013). Gerçek örnekli model 2. grupta 16 kuralın yalnız 2'sini başlangıç kuralından kötü bıraktı; gerçek örneksiz modelde
bu sayı 6'dır (Tablo 7.4). Buna karşılık 1. grupta, yani eğitimde görülen türlerde, amaç koşulunda bir düşüş görülür (−0,130); bu düşüş
Holm sonrası anlamlı değildir. Bu sonuç bir sınırla birlikte okunmalıdır: gerçek düzeltmelerden türetilen eğitim örnekleri arasında operatör
değişimi gibi 2. gruptaki türlere benzeyen düzenlemeler de vardır; 2. grup bu modeller için tam anlamıyla "görülmemiş" değildir (Bölüm 9).

## 7.4 Gerçek hatalar (3a ve 3b)

Gerçek hata gruplarında hiçbir model başlangıç kuralını tutarlı biçimde iyileştiremedi (Tablo 7.1). 3a'da başlangıç kuralı zaten
yüksektir (0,906); güncel SigmaHQ kuralının hatası test bölümünde az sayıda olayı etkiler ve modellerin çoğu düzenlemesiyle kuralı bozar
(LoRA − taban farkları anlamsız, Bölüm 7.2). 3b'de (başlangıç 0,467) en iyi yerel değerler Phi-LoRA'nın 0,529'u ve gerçek örnekli K-53
modelinin 0,522'sidir (geri bildirim); sentetik Llama-LoRA başlangıcın altındadır (0,453). 3b için onaylayıcı test önceden tanımlanmadı;
6 kurallık bu grup betimsel verilir.

Bu tablo, danışmanın raporunda vurgulanan soruya doğrudan bir cevap verir: modeller sentetik bozmaları onarmayı öğrenir, ama bu beceri
gerçek kural hatalarına yalnızca sınırlı biçimde aktarılır. Gerçek hata örnekleriyle eğitim, görülmeyen sentetik türlerde aktarımı
artırmış; gerçek hatalarda ise sonuç karışıktır: gerçek örnekli model gerçek örneksiz modele göre 3b'de daha iyi (0,422 → 0,522), 3a'da
daha kötüdür (0,858 → 0,726).

## 7.5 Geçerlilik ve tespit doğruluğu

![Şekil 7.2](sekiller/sekil_7_2_gecerlilik_dogruluk.png)

*Şekil 7.2. Her nokta bir modelin bir test grubundaki sonucudur (geri bildirim koşulu). Yatay eksen geçerli çıktı oranı, dikey eksen
yalnız geçerli çıktıların test makro-F1'idir (ölçüt G). Hiç geçerli çıktısı olmayan model–grup çiftleri çizilmedi.*

Şekil 7.2 çalışmanın ikinci katkısını görünür kılar: geçerlilik ve tespit doğruluğu ayrı özelliklerdir. Şekildeki üç grupta taban modellerin geçerli
çıktı oranı %4–55 arasındadır. İnce ayar geçerliliği %95–100'e taşır, ama doğruluğu her grupta taşımaz: aynı LoRA modelleri neredeyse tamamen
geçerli kurallar üretirken 2. grupta geçerli çıktıların makro-F1'i 0,22–0,35 aralığında kalır. Yalnız geçerlilik oranına ya da sözdizimi
denetimine bakan bir değerlendirme bu modelleri olduğundan çok daha başarılı gösterirdi. Referans model iki ekseni birlikte yüksek tutan
tek modeldir.

Tablo 7.4 aynı ayrımı ikincil ölçütlerle verir. Ölçüt seçimi sonucu belirgin biçimde etkiler: örneğin Phi ve Gemma 3a geri bildirim
koşulunda hiç geçerli çıktı üretmemiş, ama A ölçütünde başlangıç kuralının değerini (0,906) almıştır; B'de ikisi de 0'dır. Bu yüzden
birincil A sonuçları her zaman geçerlilik oranıyla ve B ile birlikte okunmalıdır.

**Tablo 7.4. İkincil ölçütler, geri bildirim koşulu: B (geçersiz çıktı = 0), G (yalnız geçerli çıktılar; n = geçerli çıktısı olan kural) ve başlangıç kuralına göre kötüleştirilen kural sayısı (ölçüt A)**

| Model | 1. grup B | 1. grup G (n) | 1. grup kötüleşen | 2. grup B | 2. grup G (n) | 2. grup kötüleşen | 3a B | 3a G (n) | 3a kötüleşen | 3b B | 3b G (n) | 3b kötüleşen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Llama 3.1 8B | 0,131 | 0,217 (12) | 5/12 | 0,128 | 0,198 (16) | 7/16 | 0,201 | 0,330 (5) | 5/6 | 0,162 | 0,558 (5) | 1/6 |
| Phi-4-mini | 0,065 | 0,215 (9) | 4/12 | 0,028 | 0,114 (16) | 6/16 | 0,000 | – | 0/6 | 0,026 | 0,189 (5) | 1/6 |
| Gemma 3 4B | 0,004 | 0,074 (3) | 2/12 | 0,018 | 0,234 (10) | 2/16 | 0,000 | – | 0/6 | 0,038 | 0,157 (3) | 0/6 |
| Phi-LoRA | 0,411 | 0,414 (12) | 1/12 | 0,214 | 0,218 (16) | 5/16 | 0,589 | 0,644 (6) | 4/6 | 0,529 | 0,529 (6) | 1/6 |
| Llama-LoRA (sentetik) | 0,708 | 0,708 (12) | 0/12 | 0,259 | 0,259 (16) | 6/16 | 0,781 | 0,781 (6) | 3/6 | 0,400 | 0,400 (6) | 2/6 |
| Llama-LoRA (K-53, gerçek örneksiz) | 0,625 | 0,625 (12) | 2/12 | 0,236 | 0,236 (16) | 6/16 | 0,858 | 0,858 (6) | 1/6 | 0,422 | 0,422 (6) | 3/6 |
| Llama-LoRA (K-53, gerçek örnekli) | 0,610 | 0,610 (12) | 0/12 | 0,327 | 0,334 (16) | 2/16 | 0,726 | 0,726 (6) | 4/6 | 0,522 | 0,522 (6) | 0/6 |
| Llama-LoRA (K-53, tam) | 0,610 | 0,610 (12) | 0/12 | 0,341 | 0,354 (16) | 4/16 | 0,798 | 0,844 (6) | 2/6 | 0,469 | 0,469 (6) | 2/6 |
| Claude Sonnet 5.5 (referans) | 0,955 | 0,989 (12) | 0/12 | 0,923 | 0,982 (16) | 0/16 | 0,667 | 1,000 (4) | 0/6 | 0,950 | 0,983 (6) | 0/6 |

B, uçtan uca kullanımda geçersiz bir çıktının hiçbir olayı yakalamadığını varsayar. G, modelleri farklı kural alt kümelerinde ölçtüğü için
modeller arası karşılaştırmada dikkatle okunmalıdır. "Kötüleşen": kuralın ortalama A-F1'i başlangıç kuralınınkinden düşük. Mikro-F1
değerleri Ek C'de verilir; olayı çok olan kurallar mikro-F1'i baskıladığı için birincil sonuçlar makro-F1 ile yorumlanır.

## 7.6 Hata türlerine göre onarım

![Şekil 7.3](sekiller/sekil_7_3_hata_turu.png)

*Şekil 7.3. Hata türüne göre iyileştirilen çıktı oranı (geri bildirim koşulu). Koyu çizginin üstü eğitimde görülen, altı görülmeyen bozma
türleridir; satır adında görev sayısı yazılıdır.*

**Tablo 7.5. Hata türüne göre onarım (geri bildirim koşulu): iyileştirilen çıktı oranı ve parantez içinde ortalama onarım kazancı**

| Hata kategorisi | Eğitimde | Görev | Llama 3.1 8B | Llama-LoRA (sentetik) | Llama-LoRA (gerçek örnekli) | Claude Sonnet 5.5 |
|---|---|---:|---:|---:|---:|---:|
| Eksik değer (kapsamı daraltır) | görülen | 14 | %12 (+0,06) | %26 (+0,18) | %29 (+0,14) | %93 (+0,64) |
| Eksik "all" değeri (genişletir) | görülen | 5 | %0 (-0,15) | %53 (+0,05) | %47 (+0,07) | %80 (+0,30) |
| Yanlış operatör: contains → eşit | görülen | 8 | %17 (+0,03) | %100 (+0,81) | %83 (+0,69) | %100 (+0,88) |
| Eksik koşul | görülen | 9 | %0 (-0,07) | %22 (+0,06) | %22 (+0,04) | %78 (+0,52) |
| Yanlış bağlaç: all of → 1 of | görülen | 7 | %14 (-0,04) | %86 (+0,60) | %71 (+0,42) | %100 (+0,78) |
| Yanlış operatör | görülmeyen | 15 | %11 (+0,05) | %11 (+0,06) | %29 (+0,26) | %87 (+0,83) |
| Fazladan koşul | görülmeyen | 16 | %4 (+0,03) | %2 (+0,01) | %10 (+0,04) | %88 (+0,72) |
| Yanlış alan seçimi | görülmeyen | 14 | %14 (+0,08) | %7 (-0,01) | %21 (+0,09) | %100 (+0,75) |
| Yanlış mantıksal bağlaç | görülmeyen | 8 | %12 (+0,08) | %21 (+0,15) | %33 (+0,30) | %100 (+0,91) |
| Kapsamı aşırı genişletme (değer kısaltma) | görülmeyen | 12 | %8 (-0,05) | %33 (-0,06) | %19 (-0,05) | %92 (+0,54) |
| Kapsamı aşırı daraltma (yazım hatası) | görülmeyen | 15 | %9 (-0,02) | %31 (+0,21) | %36 (+0,23) | %100 (+0,74) |
| Eksik değer | gerçek (3b) | 3 | %0 (-0,02) | %0 (-0,12) | %33 (+0,01) | %100 (+0,48) |
| Fazla seçim + eksik değer | gerçek (3b) | 3 | %11 (-0,02) | %22 (+0,01) | %33 (-0,01) | %67 (+0,44) |
| Eksik filtre + fazla değer | gerçek (3b) | 1 | %33 (+0,02) | %0 (-0,32) | %33 (+0,02) | %100 (+0,05) |
| Eksik seçim (eksik koşul) | gerçek (3b) | 1 | %0 (+0,00) | %0 (+0,00) | %0 (+0,00) | %100 (+0,20) |
| Fazla geniş filtre + fazla değer | gerçek (3b) | 1 | %33 (+0,02) | %0 (-0,32) | %33 (+0,02) | %100 (+0,05) |
| Yanlış alan seçimi | gerçek (3b) | 1 | %33 (+0,03) | %33 (+0,02) | %33 (+0,11) | %100 (+1,00) |
| Yanlış operatör (all) | gerçek (3b) | 1 | %33 (+0,03) | %0 (+0,00) | %0 (+0,00) | %100 (+1,00) |
| Yanlış operatör (contains eksik) | gerçek (3b) | 1 | %33 (+0,27) | %100 (+0,80) | %67 (+0,53) | %100 (+0,80) |
| Yanlış operatör (endswith) | gerçek (3b) | 1 | %0 (+0,00) | %0 (+0,00) | %0 (+0,00) | %100 (+1,00) |

"İyileştirilen": çıktının test F1'i (ölçüt A) başlangıç kuralının test F1'inden büyük. Birim çıktıdır; tablo betimseldir ve test içermez.
1. grupta test desteği 0 olan kuralın 2 görevi çıkarıldığı için görev toplamı 43'tür (45 görev, 13 kural → 43 görev, 12 kural).
2. grupta yalnız test F1'i bozmayla düşen 80 ölçülebilir görev kullanıldı (K-46 eki). Kategori eşlemesi K-46 madde 2'deki gibidir: değer
kısaltma "kapsamı aşırı genişletme", yazım hatası "kapsamı aşırı daraltma" karşılığıdır. Danışmanın önerdiği kategorilerden "yanlış
operatör" ve "yanlış bağlaç" hem görülen hem görülmeyen biçimde vardır; "eksik koşul" yalnız görülen, "fazladan koşul" ve "yanlış alan"
yalnız görülmeyen gruptadır. 3b satırları SigmaHQ geçmişindeki gerçek hataların el ile verilmiş kategorisidir (testte ölçülebilen 13 görev);
her kategoride 1–3 görev olduğundan yalnızca örnek niteliğindedir.

Tablo 7.5, danışmanın önerdiği hata kategorileriyle düzenlenmiştir ve sentetik onarımın neyi öğrettiğini açıkça gösterir:
- **Kalıp olarak öğrenilen türler.** Sentetik LoRA, eğitimde gördüğü "contains → eşit" operatör hatasını çıktıların %100'ünde,
  "all of → 1 of" bağlaç hatasını %86'sında iyileştirdi. Bu iki tür tek ve yeri belli bir düzenlemeyle onarılır.
- **Aynı kategorinin görülmeyen biçimi.** Aynı model, farklı bir operatör hatasında %11'e, farklı bir bağlaç hatasında %21'e düştü. Yani
  öğrenilen şey "operatör hatasını onarmak" değil, belirli bir düzenleme kalıbıdır.
- **İçerik bilgisi gerektiren türler.** Eksik değer, eksik koşul, fazladan koşul ve yanlış alan gibi, doğru düzeltmenin olayları ve
  amacı anlamayı gerektirdiği türlerde yerel modeller %0–29 arasında kaldı; referans model ise %78–100 arasındadır.
- **Gerçek örneklerin etkisi.** Gerçek örnekli model görülen kalıplarda bir miktar geriledi (%100 → %83, %86 → %71), görülmeyen
  türlerin çoğunda ise ilerledi (ör. yanlış operatör %11 → %29, bağlaç %21 → %33). Bu, Bölüm 7.3'teki istatistik sonucuyla tutarlıdır.
- **Kapsam yönü.** Danışmanın iki kapsam kategorisinde (değer kısaltmayla aşırı genişletme, yazım hatasıyla aşırı daraltma) sentetik
  LoRA çıktıların üçte birinde iyileştirme yaptı (%33 ve %31); ama aşırı genişletmede ortalama kazanç negatiftir (−0,06): başarısız
  düzenlemeler kuralı daha da bozmuştur. Gerçek örnekli model aşırı daraltmada sentetik LoRA'dan biraz daha başarılı (%36'ya %31), aşırı genişletmede
  daha zayıftır (%19'a %33).
- **Gerçek hatalar (3b).** Görev sayısı çok küçüktür (kategori başına 1–3). En yüksek yerel oranlar, tek bir operatör düzeltmesi
  gerektiren "contains eksik" hatasındadır (%33–100); birden çok değişiklik gerektiren karma hatalarda oranlar %0–33'tür.

## 7.7 Güçlü referans modelle karşılaştırma

Claude Sonnet 5.5, yerel modellerle aynı istemler, aynı görevler ve aynı test olaylarıyla, ince ayar olmadan koşuldu. Onarımda dört test
grubunun hepsinde geri bildirim koşulunda 0,93–1,00 (amaç koşulunda 0,86–0,93), üretimde 0,97–0,98 makro-F1'e ulaştı (Tablo 7.1, 7.2)
ve geri bildirim koşulunda hiçbir kuralı başlangıç kuralından kötü bırakmadı (Tablo 7.4). Bu sonuç iki şekilde okunur. Birincisi, güçlü bir
model, yazar onaylı etiketlerle tanımlanan hedef davranışa çok yakın sonuç vermektedir. Etiket tanımları yapay zekâ yardımıyla yazıldığı ve
referans da aynı model ailesinden geldiği için bu bir üst sınır göstergesidir; görevin çözülebilirliğinin kanıtı değildir.
İkincisi, küçük yerel modellerle aradaki fark görev türüne göre değişir: ince ayar, görülen bozmalarda farkın yaklaşık üçte ikisini
kapatırken (0,254 → 0,708; referans 0,968), görülmeyen bozmalarda ve gerçek hatalarda farkın küçük bir kısmını kapatabilmiştir.

Referans sonucu şu sınırlarla okunmalıdır (Bölüm 9; K-52): model kapalıdır ve SigmaHQ kurallarını eğitim verisinde görmüş olabilir; tek
tekrarla koşulmuştur ve istatistik testlerine girmez; projenin kodunda ve etiketlemesinde de bir Claude ajanı kullanılmıştır;
sıcaklık ve tohum ayarlanamaz, JSON çıktısı şemayla değil yalnız istemle istenir, çıktı uzunluğu sınırı farklıdır ve model sürümü sonradan
yeniden üretilemeyebilir.

## 7.8 Araştırma sorularına göre özet

- **AS1 (üretim).** Taban küçük modeller sıfırdan geçerli ve doğru kural üretmekte zorlandı (Phi ve Gemma'da hiç geçerli çıktı yok).
  İnce ayar, örnek olayların verildiği koşullarda üretimi anlamlı biçimde iyileştirdi (Llama örnekli 0,196 → 0,528; Phi örnekli 0 → 0,399,
  döngü 0 → 0,516). Örnek olay vermenin kendi etkisi yalnız Phi-LoRA'da anlamlıdır (açıklama → örnekli +0,368, Holm p = 0,007; Ek D); geri bildirim
  döngüsünün örnekli üretime katkısı hiçbir modelde anlamlı değildir (ör. Llama +0,117, Holm p = 0,234; Ek D).
  Yerel modellerin hepsi referans modelin (0,97–0,98) çok altında kaldı.
- **AS2 (sentetik onarım).** LoRA ince ayarı eğitimde görülen bozma türlerinde onarımı anlamlı biçimde iyileştirdi (Llama +0,44 ve
  +0,45); görülmeyen türlerde yalnız sentetik bozmalarla eğitilen model birincil ölçütte tabandan ayrışmadı, katkısı çoğunlukla geçerli
  çıktı üretmekle sınırlı kaldı.
- **AS3 (gerçek hatalara aktarım).** Gerçek hata örnekleriyle eğitim, görülmeyen sentetik türlerdeki onarımı anlamlı biçimde artırdı
  (eğitim örneklerinde 2. gruba benzeyen operatör değişimleri de bulunduğundan bu grup tam anlamıyla görülmemiş değildir);
  gerçek hatalardaki (3a, 3b) etki ise karışıktır ve küçük örneklem nedeniyle betimsel verilmiştir.

Bu bulgular, danışmanın önerdiği temkinli ifadeyle uyumludur: *LoRA ince ayarı sentetik olarak bozulmuş Sigma kurallarının onarımını
anlamlı biçimde iyileştirdi; doğal olarak ortaya çıkan kural hatalarına aktarım ise sınırlı kaldı.*
