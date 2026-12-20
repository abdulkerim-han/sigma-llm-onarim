# 2. test grubu ve 3b sonuçları (18.12.2026)

Dayanak: danışman değerlendirmesi, madde 3 ve öncelikler 3, 5, 9. Yöntem sonuçlardan önce yazıldı (K-44, K-46, K-47 eki, K-50 eki).
Sayılar denetlendi (D-16). Ayrıntılı çıktı `sonuclar_loglar/istatistik_grup2_3b.txt`, 1. grup için `sonuclar_loglar/istatistik_K44.txt`.

**Etiket notu:** Etiketler yazar onaylıdır (K-49 eki 2). Bağımsız çift etiketleme dosyaları henüz gelmedi; gelince K-49'daki kurala göre ölçüm yinelenir.

## Danışmanın sorusu

> Sentetik bozmalarla eğitilen model, eğitimde görmediği hata türlerinde ve gerçek hatalarda da başarılı mı?

## Kısa cevap

Bu veride **hayır**. Llama-LoRA'nın 1. gruptaki büyük kazancı (Holm sonrası anlamlı olan tek LoRA farkı), eğitimde görmediği bozma türlerine ve
gerçek hatalara taşınmıyor. İnce ayarın görülmeyen türlerdeki belirgin etkisi, geçerli (çalıştırılabilir) kural üretme oranını yükseltmesi.

## 1. Üç test grubunda LoRA − taban (birincil ölçüt A, kural düzeyi makro-F1)

| Karşılaştırma | 1. grup: eğitimde görülen bozmalar (12 kural) | 2. grup: görülmeyen bozmalar (16 kural) | 3b: SigmaHQ geçmişinden doğal hatalar (6 kural) |
|---|---|---|---|
| Llama-LoRA − Llama, amaç | **+0,437** [+0,307; +0,579], Holm p = 0,006 | −0,008 [−0,054; +0,039], Holm p = 0,96 | −0,105 [−0,422; +0,162], betimsel |
| Llama-LoRA − Llama, geri bildirim | **+0,454** [+0,308; +0,602], Holm p = 0,010 | +0,031 [−0,022; +0,092], Holm p = 0,96 | −0,036 [−0,190; +0,108], betimsel |
| Phi-LoRA − Phi, amaç | +0,156 [+0,068; +0,256], Holm p = 0,070 | +0,019 [−0,012; +0,049], Holm p = 0,96 | +0,020 [−0,106; +0,183], betimsel |
| Phi-LoRA − Phi, geri bildirim | +0,173 [+0,063; +0,312], Holm p = 0,094 | +0,027 [−0,017; +0,070], Holm p = 0,96 | +0,106 [+0,003; +0,221], betimsel |

Köşeli parantez: kurallar üzerinden %95 bootstrap güven aralığı. Holm, her grubun kendi ailesinde (1. grup K-44, 2. grup K-46). 3b'de anlamlılık
testi yapılmaz (K-50 eki: 6 kural). Gruplar farklı görevlerden oluştuğu için 1. ve 2. grup arasındaki fark betimseldir (K-46 madde 6).

## 2. Görülmeyen bozmalarda (2. grup) ayrıntı

| Model | Koşul | Geçerlilik | Başlangıç F1 | A | Kazanç (A) | B (geçersiz = 0) |
|---|---|---|---|---|---|---|
| Llama | amaç | %52,8 | 0,207 | 0,239 | +0,032 | 0,148 |
| Llama | geri bildirim | %54,9 | 0,207 | 0,228 | +0,021 | 0,128 |
| Phi | amaç | %29,3 | 0,207 | 0,184 | −0,023 | 0,042 |
| Phi | geri bildirim | %26,8 | 0,207 | 0,193 | −0,014 | 0,028 |
| Gemma | amaç | %47,6 | 0,207 | 0,193 | −0,014 | 0,100 |
| Gemma | geri bildirim | %10,6 | 0,207 | 0,206 | −0,001 | 0,018 |
| Llama-LoRA | amaç | %100 | 0,207 | 0,232 | +0,025 | 0,232 |
| Llama-LoRA | geri bildirim | %100 | 0,207 | 0,259 | +0,052 | 0,259 |
| Phi-LoRA | amaç | %99,6 | 0,207 | 0,202 | −0,005 | 0,202 |
| Phi-LoRA | geri bildirim | %98,8 | 0,207 | 0,220 | +0,013 | 0,214 |

- **Hiçbir model bozuk kuralı güvenilir biçimde onaramıyor.** Kazançların hepsi −0,02 ile +0,05 arasında; kural düzeyi güven aralıklarının
  çoğu sıfırı içeriyor. Phi ve Gemma'nın amaç koşulunda aralık sıfırın biraz altında: bu modeller kuralı hafifçe kötüleştiriyor.
- **İnce ayarın görülmeyen türlerdeki tek açık etkisi geçerlilik.** Geçersiz çıktı sıfır sayılınca (B) LoRA − taban farklarının dördü de Holm
  sonrası anlamlı (Llama +0,084 ve +0,131; Phi +0,160 ve +0,185; Holm p ≤ 0,011). Bu fark, modelin kuralı daha iyi onarmasından değil,
  çalışan kural üretmesinden geliyor; A'da fark kalmıyor.
- **Geri bildirim** taban ve LoRA modellerinde A ölçütünde anlamlı fark yaratmıyor. Gemma'da geri bildirim geçerliliği %47,6'dan %10,6'ya
  düşürüyor (B: −0,082, Holm p < 0,001; ek aile).

### Bozma türüne göre (betimsel, ölçülebilir 80 görev; görev düzeyi ortalama kazanç, amaç / geri bildirim)

| Tür | Görev | Başlangıç | Llama | Phi | Gemma | Llama-LoRA | Phi-LoRA |
|---|---|---|---|---|---|---|---|
| Bağlaç değişimi | 8 | 0,04 | +0,23 / +0,08 | −0,01 / +0,00 | +0,00 / +0,00 | +0,00 / +0,15 | +0,08 / +0,23 |
| Değer kısaltma (aşırı genişletme) | 12 | 0,41 | −0,06 / −0,05 | −0,10 / −0,05 | −0,02 / +0,00 | +0,02 / −0,06 | −0,07 / −0,12 |
| Fazladan koşul | 16 | 0,14 | +0,07 / +0,03 | −0,05 / +0,00 | −0,02 / +0,00 | −0,04 / +0,01 | +0,00 / −0,03 |
| Yanlış alan | 14 | 0,22 | −0,02 / +0,08 | +0,05 / +0,01 | −0,03 / +0,00 | −0,01 / −0,01 | +0,01 / −0,04 |
| Yanlış operatör | 15 | 0,05 | +0,02 / +0,05 | −0,01 / −0,02 | −0,01 / −0,00 | −0,02 / +0,06 | +0,02 / +0,06 |
| Yazım hatası (aşırı daraltma) | 15 | 0,25 | +0,07 / −0,02 | −0,01 / −0,02 | +0,00 / −0,00 | **+0,21 / +0,21** | −0,02 / +0,07 |

- Llama-LoRA'nın her iki koşulda görülen kazancı **yazım hatasında** (+0,21). Geri bildirim koşulunda **bağlaç değişiminde** de iki LoRA modeli
  kazanç gösteriyor (+0,15 ve +0,23; 8 görev). *Sonradan yorum (koşudan önce yazılmadı):* yazım hatası, eğitimdeki "değer ekle" işlemiyle onarılabiliyor.
- **Fazladan koşulda** LoRA modelleri kazanç göstermiyor. K-46 ekinde koşudan önce yazılan beklentiyle uyumlu: eğitim cevaplarında silme işlemi yok,
  fazladan koşulu onarmak ise çoğunlukla silme gerektiriyor.
- **Değer kısaltmada** bütün modeller kuralı kötüleştirme eğiliminde.
- Görev sayıları küçük (8–16), anlamlılık iddiası kurulmaz.

## 3. Gerçek hatalar (3b; betimsel)

13 görev testte ölçülebiliyor (6 kural); 5 görev testte fark göstermediği için ayrı sayıldı. **Geçerlilik sütunu 18 görevin hepsinden**, F1 sütunları
yalnız testte ölçülebilen 13 görevden hesaplandı.

| Model | Koşul | Geçerlilik | Başlangıç F1 | A | Kazanç (A) |
|---|---|---|---|---|---|
| Llama | amaç / geri bildirim | %37 / %43 | 0,467 | 0,466 / 0,489 | −0,002 / +0,021 |
| Phi | amaç / geri bildirim | %11 / %30 | 0,467 | 0,401 / 0,423 | −0,067 / −0,044 |
| Gemma | amaç / geri bildirim | %59 / %13 | 0,467 | 0,467 / 0,467 | 0,000 / 0,000 |
| Llama-LoRA | amaç / geri bildirim | %100 / %96 | 0,467 | 0,361 / 0,453 | −0,107 / −0,015 |
| Phi-LoRA | amaç / geri bildirim | %100 / %98 | 0,467 | 0,421 / 0,529 | −0,047 / +0,062 |

- Gerçek hatalarda modellerin çoğu başlangıç kuralını geçemiyor. Llama-LoRA amaç koşulunda ortalama F1'i 0,467'den 0,361'e düşürüyor
  (betimsel; 6 kural, güven aralığı geniş: −0,422 ile +0,162).
- Tek olumlu işaret Phi-LoRA'nın geri bildirim koşulu (+0,062; geri bildirim − amaç +0,130 [+0,031; +0,232], geliştirmede hatası olan 11 görev,
  5 kural). Az kural ve seçim yanlılığı
  (K-50 eki) nedeniyle bu bir bulgu değil, izlenecek bir işarettir.
- **Ezber ölçüsü (K-50 eki):** Hiçbir geçerli çıktının tespit bölümü bugünkü SigmaHQ sürümüyle birebir aynı değil (0/317). Tespit değerlerinin
  Jaccard benzerliği 0,05–0,29; modele verilen eski sürümün kendisi 0,30. Modellerin bugünkü kuralı ezberden yazdığına dair bir işaret yok.

### 3a: mevcut 6 gerçek hata görevi (yerel koşu, `istatistik_K44.txt`)

| Karşılaştırma | Fark (A) | %95 GA | Holm p |
|---|---|---|---|
| Llama-LoRA − Llama, amaç | −0,086 | [−0,213; +0,032] | 1,00 |
| Llama-LoRA − Llama, geri bildirim | +0,275 | [−0,047; +0,617] | 0,88 |
| Phi-LoRA − Phi, amaç | +0,026 | [−0,144; +0,180] | 1,00 |
| Phi-LoRA − Phi, geri bildirim | −0,262 | [−0,441; −0,097] | 0,88 |

3a'da da tutarlı bir yön yok; 6 kural ve 1. gruptan farklı bir ortamla (yerel) ölçüldü.

### 3b hata kategorisine göre (betimsel; testte ölçülebilen 13 görev; görev düzeyi kazanç A, amaç / geri bildirim)

Kategorilerin çoğunda 1 görev var; hücreler tek göreve dayanıyor. Dikkat çeken: "yanlış operatör (contains yok)" görevinde Llama-LoRA +0,80 / +0,80;
"eksik değer" (3 görev) ve "eksik filtre + fazla değer" (1 görev) görevlerinde Llama-LoRA −0,30 / −0,12 ve −0,32 / −0,32. Tam tablo
`sonuclar_loglar/istatistik_grup2_3b.txt` sonunda. Anlamlılık iddiası kurulmaz.

## 4. Ortam eşitliği (K-47 eki)

2. grup ve 3b koşularının hepsi Tesla T4'te yapıldı. Llama'nın 2. grup denemelerinin 418'i Colab T4'te, kalan 74'ü Kaggle T4'te koşuldu (aynı Ollama
sürümü ve model özeti; Colab kayıtları aynen taşındı, D-16). Öteki dört model ve bütün 3b koşuları Kaggle'da.

Yerelde (RTX 3050) ve Kaggle'da (T4) aynı LoRA modelleri: Llama-LoRA'da makro-F1 farkı −0,001 ve −0,004. Phi-LoRA'da +0,015 [−0,004; +0,040] ve
+0,022 [+0,000; +0,043]. Phi-LoRA'da küçük bir ortam farkı dışlanamıyor. 2. grubun beş modeli aynı tür ekran kartında ve aynı yazılımla koşulduğu için ana
karşılaştırmanın bundan etkilenmesi beklenmez; ama 1. grup (yerel) ile 2. grup (Kaggle) arasındaki fark yorumlanırken bu belirsizlik akılda tutulmalı.

## 5. Literatürle ilişki

He ve ark. (ICML 2022, arXiv 2204.10049) kodda aynı soruyu sordu: sentetik hatalarla eğitilen hata bulucu, gerçek hatalarla sınanınca belirgin
biçimde kötüleşti. Önerileri, önce sentetik sonra gerçek hatalarla eğitmek. Bizim 2. grup ve 3b sonuçlarımız Sigma kurallarında aynı yönde.
K-53'te gerçek hatalarla eğitilen modellerin ölçümü bu öneriyi doğrudan sınayacak.

## 6. Sınırlılıklar (Geçerlilik Tehditleri bölümüne)

- **Güç:** 2. grup 16 kural, 3b 6 kural. "Anlamlı değil" sonucu "etki yok" demek değildir; güven aralıkları ±0,05–0,10 düzeyinde etkiyi dışlayamıyor.
- **3b seçim yanlılığı:** Görevler, bugünkü sürümün daha iyi olduğu eski sürümlerden seçildi; gerçek hataların temsilî örneklemi değil (K-50 eki).
- **Sentetik bozma:** 2. grubun türleri de insan eliyle tanımlanmış sentetik bozmalardır; gerçek hataların yerine geçmez (K-46).
- **Bu sonuçlardaki LoRA modelleri**, Kasım'da eski 1.957 örnekle eğitilen adaptörlerdir. K-53'ün 11 yeni modeli henüz ölçülmedi; onlar için
  2. grup tam anlamıyla "görülmeyen" sayılmaz (K-53 eki).
- **Etiketler** yazar onaylıdır; bağımsız çift etiketleme bekleniyor.
- **Ortam:** 1. grup yerelde, 2. grup ve 3b Kaggle'da koşuldu (bkz. 4. bölüm).

## Raporda kullanılabilecek temkinli cümle

"Sentetik bozmalarla yapılan ince ayar, Llama modelinde eğitimde görülen bozma türlerindeki onarım başarısını belirgin biçimde artırdı (Phi'de artış
Holm düzeltmesi sonrası anlamlı değildi). Ancak bu artış, eğitimde
görülmeyen bozma türlerine ve SigmaHQ geçmişinden alınan doğal hatalara taşınmadı. Görülmeyen türlerde ince ayarın tek belirgin etkisi geçerli kural
üretme oranının yükselmesiydi. Küçük kural sayısı nedeniyle bu sonuç, gerçek hatalarla yapılacak eğitim deneyleriyle sınanması gereken bir bulgu olarak
değerlendirilmelidir."
