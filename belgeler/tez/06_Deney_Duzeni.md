# 6. Deney Düzeni (Experimental Setup)

<!-- Taslak 1, 20.12.2026. Kaynak: Tekrarlanabilirlik.md, Model_Secimi.md, KARARLAR K-33, K-40, K-44, K-46, K-47, K-52, K-53, K-54, K-56;
     ortam_*.json kayıtları. Bu bölümde sonuç sayısı yoktur; yalnız düzen, sürüm ve sayımlar. -->

Bu bölüm hangi modellerin, hangi ayarlarla, hangi ortamda ve kaç denemeyle ölçüldüğünü, sonuçların hangi istatistik yöntemle
karşılaştırıldığını anlatır. Görevler ve veri Bölüm 3 ve 5'te, hat ve ince ayar Bölüm 4'te tanımlanmıştır. Bütün karşılaştırmalar ve
Holm aileleri ilgili ölçüm yapılmadan önce karar kaydına yazıldı; bunun istisnaları ayrıca belirtilir.

## 6.1 Modeller ve seçim gerekçesi

Ana deneyin modelleri baştan donanıma göre seçildi: 6 GB bellekli bir ekran kartında (RTX 3050) Ollama ile çalışabilen, ağırlıkları açık,
üç ayrı aileden modeller (K-33). Yerel çalışma, olay kayıtlarının kurum dışına çıkamadığı güvenlik ortamları için de gerçekçi bir
varsayımdır; Sigma-Hunter da aynı gerekçeyi kullanır (Davaslioglu ve Kompella, 2026). Literatürde benzer çalışmalar da sonucun tek bir
aileye bağlı kalmaması için birden çok aileden küçük model seçmiştir (Niloy vd., 2026; Akhtar vd., 2026). Aşağıdaki kaynaklar seçimden
sonra derlendi; seçimi destekler, seçim anındaki gerekçe değildir.

**Tablo 6.1. Ölçülen modeller**

| Model | Parametre | Ollama özeti | Rol | Ölçüldüğü yer |
|---|---:|---|---|---|
| Llama 3.1 8B Instruct (`llama3.1:8b`) | 8,0B | `46e0c10c039e` | ana taban model | Bölüm 7 |
| Phi-4-mini (`phi4-mini`) | 3,8B | `78fad5d182a7` | ikinci aile | Bölüm 7 |
| Gemma 3 4B (`gemma3:4b`) | 3,9B | `68ceab7e468a` | üçüncü aile; boyut deneyinin orta noktası | Bölüm 7, 8 |
| Llama-LoRA, sentetik (`llama3.1-sigma`) | 8,0B | `22c4d086e5d2` | kontrollü bozmalarla ince ayar | Bölüm 7 |
| Phi-LoRA, sentetik (`phi4-mini-sigma`) | 3,8B | `9ee5de82658f` | kontrollü bozmalarla ince ayar | Bölüm 7 |
| Llama-LoRA (K-53): gerçek örneksiz, gerçek örnekli, tam | 8,0B | GGUF özeti Ek A | gerçek hata örnekleriyle eğitimin etkisi | Bölüm 7 |
| Llama-LoRA ablasyon setleri (6 model) | 8,0B | GGUF özeti Ek A | eğitim verisinin bileşenleri | Bölüm 8 |
| Gemma 3 1B (`gemma3:1b`) | 1B | `97558784bdc9` | aynı ailede boyut | Bölüm 8 |
| Gemma 3 12B (`gemma3:12b`) | 12B | `b92b218582c5` | aynı ailede boyut | Bölüm 8 |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | açıklanmadı | kapalı model | güçlü referans | Bölüm 7 |

Yerel modellerin hepsi Q4_K_M nicemlemesiyle çalışır. Phi-4-mini, benzer boyuttaki modelleri geçtiği ve bazı kod ölçümlerinde iki katı
büyüklükteki modellere yaklaştığı bildirilen bir modeldir (Microsoft, 2025). Gemma 3 4B, Sigma-Hunter'ın karşılaştırma modellerinden
biridir (Davaslioglu ve Kompella, 2026). Llama 3.1 ailesi aynı raporda 8B, 70B ve 405B boyutlarıyla sunulur (Grattafiori vd., 2024);
RulePilot bu ailenin 405B modelini kullanır (Wang vd., 2026). Sentetik bozmalardan gerçek hatalara aktarım sorusu kodda hata bulma
için He vd. (2022) tarafından incelenmiştir; bu çalışma aynı soruyu Sigma kuralı onarımı için sorar (Bölüm 2.5).

**Boyutun ayrıştırılması.** Llama (8B) ile Phi ve Gemma (yaklaşık 4B) karşılaştırması boyutla birlikte aileyi, eğitim verisini ve
sohbet şablonunu da değiştirir; bu yüzden ana deneyden "büyük model daha iyidir" sonucu çıkarılmaz. Boyutun etkisi için aynı ailenin
üç boyutu (Gemma 3 1B, 4B, 12B) ince ayarsız ve aynı ayarlarla ölçüldü (K-54). Aile içinde bile yalnız parametre sayısı değişmez: 1B
yalnız metin modelidir, 4B ve 12B görüntü de okur, eğitim belirteç sayıları farklıdır. Gemma 3 27B ve Llama 3.1 70B tek T4 kartına
sığmadığı için alınmadı.

**Güçlü referans.** Danışmanın istediği güçlü referans olarak kapalı bir model, Claude Sonnet 5.5 kullanıldı (K-52, K-52 eki). İlk
plandaki Opus 5.5, koşunun projeyi yürüten oturumla aynı abonelik kotasını paylaşması nedeniyle, hiçbir çıktı alınmadan Sonnet 5.5 ile
değiştirildi. Referans model ince ayar görmez; istemler, sözdizimi denetimi, tur sayısı, aday seçimi ve puanlama yerel modellerle
aynıdır. Her istek boş bir klasörde yeni ve belleksiz bir çağrıdır; araç, proje dosyası ya da önceki konuşma kullanılmaz.

## 6.2 Üretim ayarları ve tekrarlar

Yerel modellerin hepsi aynı ayarlarla çalıştı (Tablo 6.2). Her deneme kendi tohumuyla koşulur; tohum, iş kimliği ve tekrar numarasından
türetildiği için (`sha1(iş|tekrar)` değerinin ilk 8 onaltılık hanesi) koşullar ve modeller arasında aynıdır. Böylece iki model aynı
görevin aynı tekrarında aynı tohumla karşılaştırılır.

**Tablo 6.2. Üretim ve döngü ayarları**

| Ayar | Değer |
|---|---|
| Sıcaklık | 0,7 |
| Bağlam penceresi | 8.192 belirteç |
| En fazla çıktı | 1.500 belirteç |
| Tekrar | her iş 3 kez (referans model 1 kez) |
| Geri bildirim | en fazla 3 tur (ilk aday + 2 düzeltme) |
| Sözdizimi denemesi | geçersiz çıktıda en fazla 2 yeniden deneme |
| Geri bildirim örnekleri | FP ve FN'den en fazla 5'er olay, yalnız geliştirme bölümünden |
| Çıktı biçimi | JSON; yerel modellerde şemayla zorlanır, referans modelde istemle istenir |

Sıcaklığın 0'dan büyük seçilmesi, tekrarlar arasındaki değişkenliğin de ölçülmesini sağlar; sonuçlar tekrarların ortalamasıdır.
Referans modelde sıcaklık ve tohum ayarlanamaz, çıktı uzunluğu sınırı farklıdır ve model sürümü sonradan yeniden üretilemeyebilir.
Bu farklar referansın neden yalnız betimsel kullanıldığını da açıklar.

## 6.3 Deneme sayıları

Bir model için deneme sayısı test grubuna göre değişir (Tablo 6.3). 1. grubun deneme kaydı üretim görevlerini ve 3a'nın gerçek hata
görevlerini de içerir.

**Tablo 6.3. Model başına deneme sayısı (3 tekrar)**

| Grup | İçerik | Deneme |
|---|---|---:|
| 1. grup kaydı | 45 kontrollü bozma ve 6 gerçek hata (3a) görevi × 2 koşul + 17 kural × 3 üretim koşulu, × 3 tekrar | 459 |
| 2. grup | 82 görülmeyen bozma görevi × 2 koşul × 3 tekrar | 492 |
| 3b | 18 SigmaHQ geçmişi görevi × 2 koşul × 3 tekrar | 108 |
| Yeni kategoriler (K-56) | 5 kural; 11 kontrollü bozma ve 5 gerçek hata görevi × 2 koşul + 5 kural × 3 üretim koşulu, × 3 tekrar | 141 |

Bölüm 7'deki ana deneyde beş model (üç taban, iki sentetik LoRA) üç grubun hepsinde ölçüldü. K-53'ün üç modeli, altı ablasyon modeli ve
Gemma 1B de 1., 2. ve 3b gruplarında 459 + 492 + 108 = 1.059'ar deneme koştu; Gemma 12B 1.058 deneme koştu (aşağıya bakınız). Referans model 353 denemenin her birini bir kez
koştu (709 model çağrısı). Yeni kategorilerde Llama, Llama-LoRA, Phi ve Phi-LoRA 141'er deneme tamamladı; Gemma 3 4B'nin koşusu bir kayıt
yazım hatası nedeniyle 18/141'de durdu ve tamamlanamadı (K-56 eki 3; Bölüm 9).

Gemma 3 12B'nin 3b koşusu Kaggle'ın haftalık süre sınırı nedeniyle 107/108 denemede durdu. Önceden yazılan kurala göre (K-54 eki) bu
model için 3b raporlanmaz; 12B'nin 1. ve 2. grup denemeleri tamdır, dolayısıyla boyut deneyinin onaylayıcı testleri etkilenmez.

## 6.4 Donanım ve ortamlar

Ölçümler dört ortamda yapıldı (Tablo 6.4). Ortam farkının karşılaştırmalara karışmaması için her onaylayıcı karşılaştırmanın iki tarafı
aynı ortamda ölçüldü; ortam eşitliği (Ollama sürümü, model özetleri, kod paketi özeti, tohumlar) her koşunun kaydından denetlendi (K-47 eki).

**Tablo 6.4. Ölçüm ortamları**

| Ortam | Donanım | Ölçülenler |
|---|---|---|
| Yerel | RTX 3050 Laptop 6 GB, Windows 11 | 1. grup, 3a ve üretim: üç taban model, Phi-LoRA, sentetik Llama-LoRA |
| Kaggle | Tesla T4 (oturum başına 2 kart), Ollama 0.40.22 | 2. grup ve 3b: beş ana model; K-53'ün modelleri (üç grup; rank 8 ve 32 ablasyonları tamamlanmadı); Gemma 1B, 4B, 12B (K-54); yeni kategorilerde Phi ve Phi-LoRA |
| Colab | Tesla T4 (tek kart), Ollama 0.40.22 | yeni kategorilerde Llama ve Llama-LoRA |
| API | Claude Sonnet 5.5 (19.12.2026) | referans: üretim ve üç grup, 1 tekrar |

İnce ayarlar Colab (sentetik modeller, Kasım 2026) ve Kaggle'da (K-53'ün 11 eğitimi, Unsloth 2026.12.10, T4 x2) yapıldı. Kaggle'daki
Unsloth sürümü Kasım eğitiminden farklı olduğundan, K-53'ün ana karşılaştırmasında eski veri aynı ortamda yeniden eğitildi ("gerçek
örneksiz" model); böylece gerçek örnekli ve gerçek örneksiz modeller arasındaki fark eğitim ortamına bağlanamaz.

Değerlendirme hattının yazılım sürümleri her ortamda aynıdır: Python 3.13, pySigma 2.0.1, pySigma SQLite arka ucu 2.1.1, sigma-cli 3.1.0
(Bölüm 4.5). sigma-cli 3.1.0 resmî olarak pySigma'nın 2'den küçük sürümlerini ister; bütün koşular bu desteklenmeyen bileşimle yapıldı ve
`sigma check` her ortamda çalıştı.

**Ortam farkının sınırı.** Ana deneyde 1. grup yerelde, 2. grup Kaggle'da ölçüldü; bu yüzden 1. ve 2. grubun mutlak değerleri arasındaki
fark kısmen ortamdan gelebilir. Gemma 3 4B'nin 1. grup değerleri de iki ortamda biraz farklıdır (yerel ölçüm Bölüm 7'de, Kaggle ölçümü
Bölüm 8'de). Yeni kategorilerde Llama çifti Colab'da, Phi çifti Kaggle'da ölçüldü; her LoRA − taban karşılaştırması kendi ortamı
içindedir (K-56 eki 2).

## 6.5 İstatistik çözümleme

Çözümleme yöntemi ana sonuçlar hesaplanmadan önce sabitlendi (K-44) ve bütün ailelere aynı uygulandı.

- **Birim.** Kural. Bir görevin tekrarları, sonra bir kuralın görevleri ortalanır; makro-F1 kural değerlerinin ortalamasıdır (Bölüm 3.6).
  Test bölümünde hedefi olmayan kural ortalamalara girmez.
- **Ölçüt.** Birincil ölçüt A; B ve G ek olarak verilir.
- **Test.** İki modelin ya da iki koşulun kural düzeyindeki değerleri kesin (exact) Wilcoxon işaretli sıra testiyle karşılaştırılır;
  farkı sıfır olan kurallar testten çıkar. Etki büyüklüğü olarak eşleştirilmiş sıra-iki serili korelasyon (r) verilir.
- **Çoklu karşılaştırma.** Holm düzeltmesi, her önceden tanımlı aile içinde ayrı uygulanır. Holm p < 0,05 olan sonuç "anlamlı" sayılır;
  düzeltmesiz p ya da güven aralığı tek başına anlamlılık iddiasına dayanak olmaz.
- **Belirsizlik.** Farkın %95 güven aralığı, kurallar yeniden örneklenerek 10.000 örneklemli yüzdelik bootstrap ile hesaplanır
  (numpy `default_rng`, tohum 20261114; kurallar adlarına göre sıralı). Sıfır farklar bootstrap'te tutulduğu için bootstrap ve Wilcoxon aynı karşılaştırmada farklı sonuç verebilir.

**Tablo 6.5. Önceden tanımlı test aileleri**

| Aile | Karşılaştırmalar | Test sayısı | Bölüm |
|---|---|---:|---|
| K-44 | LoRA − taban (Llama, Phi) × {1. grup, 3a} × {amaç, geri bildirim} + × 3 üretim koşulu | 14 | 7.2 |
| K-46 | LoRA − taban (Llama, Phi), 2. grup × {amaç, geri bildirim} | 4 | 7.3 |
| K-53 ana | {gerçek örnekli, tam} − gerçek örneksiz × {1., 2. grup} × {amaç, geri bildirim} | 8 | 7.3 |
| K-53 ablasyon | 8 set/ayar − tam × {amaç, geri bildirim}; 1. ve 2. grup ayrı aile | 16 + 16 | 8.1 |
| K-54 | {4B − 1B, 12B − 4B} × {1., 2. grup} × {amaç, geri bildirim} | 8 | 8.2 |

K-44'ün aileleri, eski (Kasım) sonuçlar görüldükten sonra ama bu tezdeki yeniden hesaptan önce yazıldığı için karar kaydında "plandan
sapma" olarak işaretlidir. K-53 ablasyon ailesinde koşulamayan iki ayarın (rank 8 ve rank 32) dört testi p = 1 sayılır ve aile büyüklüğü
16'da tutulur; yapılan 12 test üzerinden Holm ek olarak verilir (K-53 beşinci eki).

**Betimsel kalan karşılaştırmalar.** 3b ve K-44 ailesi dışındaki 3a karşılaştırmaları (6'şar ölçülebilir kural), OTRF dış doğrulaması (8 kural), yeni kategoriler (5 kural),
hata türü tablosu (birim çıktı), referans model (tek tekrar), K-53 ile K-54'ün üretim, 3a ve 3b karşılaştırmaları, geliştirme kapısı
(Bölüm 8.4), komut varyasyonları (8.5) ve yakın kopya analizi (9.2) için anlamlılık testi yapılmaz. Bu karşılaştırmalarda yalnız ortalamalar, kötüleştirilen kural sayısı ve bootstrap güven aralığı verilir; güven aralığı az
sayıda kuralda kararsız olduğundan yorumlanmadan, aralık olarak okunur.

## 6.6 Sayıların denetimi

Her koşunun sayıları, deney kodunu kullanmayan ayrı denetim betikleriyle deneme kayıtlarından bağımsız olarak yeniden hesaplandı
(karar kaydında D-1 … D-26). Denetimler kayıt sayısını, deneme tekilliğini, model özetlerini, her tablo hücresini, her testin p değerini
ve güven aralığını ve test sızıntısını (test bölümü olaylarının istemlerde geçmemesi) kapsar. Tezdeki bütün sayılar denetimden geçmiş
çıktılardan alınmıştır; tablolar bir betikle üretilir ve her hücre denetlenmiş özetlerle karşılaştırılır.

## Bu bölümde atıf yapılan kaynaklar

- Akhtar, Khan ve Parkinson (2026). *Fine-Tuning Small Language Models for Solution-Oriented Windows Event Log Analysis.* arXiv:2605.06330.
- Davaslioglu ve Kompella (2026). *Sigma-Hunter.* arXiv:2610.09007.
- Grattafiori vd. (2024). *The Llama 3 Herd of Models.* arXiv:2407.21783.
- He, Beurer-Kellner ve Vechev (2022). *On Distribution Shift in Learning-based Bug Detectors.* ICML 2022. arXiv:2204.10049.
- Microsoft (2025). *Phi-4-Mini Technical Report.* arXiv:2503.01743.
- Niloy vd. (2026). *Multi-Source Cybersecurity Logs: An ATT&CK-Labeled Dataset and SLM Evaluation.* arXiv:2606.18190.
- Wang vd. (2026). *RulePilot: An LLM-Powered Agent for Security Rule Generation.* arXiv:2511.12224.
