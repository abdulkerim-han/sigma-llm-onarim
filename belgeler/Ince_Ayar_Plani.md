# İnce Ayar (Fine-tuning) Aşaması: Plan

28.11.2026 · Durum: **taslak, kullanıcı kararları bekleniyor**. Kararlar verilince `KARARLAR.md`'ye K-37 olarak yazılacak.

## 1. Neden ve hangi soru

Danışmanın tablosunda kalan son madde "fine-tuning ve diğer yöntemleri karşılaştırmak". İlk talimat, üç modeli baştan eğitmeyi değil, değerlendirme düzeni kurulduktan sonra ince ayarın **ek katkısını** ölçmeyi öneriyor. Değerlendirme düzeni şu an hazır ve denetlenmiş (D-1–D-3).

Ön çalışmanın bulguları ince ayara somut bir hedef veriyor:
- Phi-4-mini ve Gemma 3 4B üretimde 153 denemenin hiçbirinde geçerli Sigma kuralı yazamadı. Hataların çoğu biçim hatası: YAML sözdizimi, eksik `condition`, yinelenen anahtar.
- Düzeltmede de en sık hata biçimle ilgili: olmayan seçim adına düzenleme önermek, bozuk JSON.

**Araştırma sorusu (AS5):** Küçük bir modelde, yalnız değerlendirmede kullanılmayan kurallarla yapılan ince ayar, istem tabanlı aynı koşullara göre
- (a) geçerlilik oranını,
- (b) modele gösterilmemiş test olaylarındaki P/R/F1'i ve onarım kazancını

artırıyor mu?

Beklenti: (a) büyük olasılıkla artar. (b) belirsiz. "Geçerli ama yanlış kural" sorunu sürebilir; bu da ölçülmesi gereken bir sonuç.

## 2. Model

**Öneri: Phi-4-mini (3,8B).**
- Üç model içinde en küçüğü.
- Üretimde 0/153 geçerli çıktı verdi; iyileşme payı en açık olan model.
- MIT lisanslı.
- Ücretsiz bir T4 GPU'da (16 GB) QLoRA ile rahatça eğitilir.

Süre kalırsa ikinci aşamada aynı veriyle Gemma 3 4B de eğitilebilir. Ana model Llama 3.1 8B de QLoRA ile T4'e sığar, ama eğitimi yaklaşık iki kat uzun sürer.

## 3. Eğitim verisi: sızıntısız tasarım

**Temel kural:** Değerlendirmede kullanılan hiçbir kural ve hiçbir test ya da doğrulama olayı eğitime girmez.

| Kaynak | Nasıl kullanılır |
|---|---|
| SigmaHQ `rules/windows/process_creation` (yaklaşık 1.000+ kural) | Değerlendirmedeki 17 kural ve önceki çalışmadaki 31 kural çıkarılır. Bu kurallarla aynı Image veya CommandLine değerlerini paylaşan "yakın akraba" kurallar da benzerlik filtresiyle çıkarılır. |
| Olay havuzu | Yalnız **geliştirme** bölümü kullanılır, o da yalnız istem içindeki örnek olaylar için. |
| Doğrulama bölümü | Yalnız eğitim sırasında hangi kontrol noktasının seçileceğine karar vermek için. |
| Test bölümü | Dokunulmaz. Değerlendirme mevcut `deney.py` ile aynı biçimde yapılır. |

**Örnek türleri.** İstem biçimleri, deneydeki istemlerle birebir aynı olur.

1. **Üretim:**
   - Girdi: tespit amacı ve log alanları. Amaç, kuralın başlık ve açıklamasından otomatik yazılır.
   - Çıktı: kuralın `title / logsource / detection` YAML'ı.
   - Bunlardan bir kısmında istemde geliştirme bölümünden örnek olaylar da yer alır.
2. **Düzeltme:**
   - Eğitim kurallarına deneydeki kontrollü bozma işlemleri uygulanır.
   - Doğru çıktı, bozmayı geri alan JSON düzenleme listesidir. Program bu listeyi uygulayıp orijinal kurala dönüldüğünü doğrular; dönmeyen örnek atılır.
   - Bu kurallar için hedef/kapsam dışı etiketi yok. Bu yüzden geri bildirim örneklerindeki FP/FN, geliştirme bölümünde bozulmuş kural ile orijinal kuralın eşleşme farkından türetilir (yalancı geri bildirim). Bu, yalnız eğitim verisi için kabul edilir: amaç modele düzenleme biçimini öğretmek. Değerlendirme yine bağımsız etiketlerle yapılır.

**Hedef boyut:** 1.500–3.000 örnek, üretim ve düzeltme yarı yarıya.

**Üretilen veri (28.11.2026, `kodlar/ince_ayar/veri_hazirla.py` → `veriler/ince_ayar/`):**

Kural sayıları:

| Adım | Kural |
|---|--:|
| SigmaHQ `process_creation` | 1.193 |
| Çıkarılan: testte kullanılan 17 kural ve önceki 31 kural (birleşimi) | 35 |
| Çıkarılan: aynı Image dışı tespit değerini ya da `related` kimliğini paylaşan kurallar | 245 |
| Çıkarılan: istemdeki alan listesi dışında bir alan kullanan kurallar (Description, Hashes vb.) | 120 |
| Kalan | **793** |

Örnek sayıları:

| Tür | Örnek |
|---|--:|
| Üretim / açıklama | 793 |
| Üretim / örnekli | 121 |
| Üretim / döngü | 65 |
| Düzeltme / amaç | 740 |
| Düzeltme / geri bildirim | 167 |
| Düzeltme / doğru (boş liste) | 71 |
| **Toplam** | **1.957** |

- Eğitim 1.863, doğrulama 94 örnek. Doğrulama örnekleri, eğitimde hiç görülmeyen %5 kuraldan geliyor.
- Sızıntı denetimi: 0 test ya da doğrulama komut satırı. Ölçüt D-1 ile aynı; geliştirme olaylarında alt dizgi olarak geçen genel dizgiler sayılmadı.
- Örnekli ve geri bildirimli örnekler az. Nedeni, olay setimizin yalnız az sayıda SigmaHQ kuralıyla eşleşmesi; raporda sınırlılık olarak yazılacak.

**Plandan sapma:** Kontrol noktası seçiminde olayların doğrulama bölümü kullanılmıyor. Bunun yerine, eğitimde görülmeyen kurallardan oluşan ayrı örneklerin kaybına (eval_loss) bakılıyor. Gerekçe: Colab'da her kontrol noktası için tam değerlendirme düzeneğini çalıştırmak pratik değil. Test bölümü bu kararda da kullanılmıyor.

## 4. Eğitim ve değerlendirme düzeni

- **Yöntem:**
  - QLoRA (4 bit taban, LoRA r = 16, α = 16, dropout 0), 1–2 epoch.
  - Öğrenme oranı 2e-4; en iyi kontrol noktası doğrulama bölümündeki geçerlilik ve F1'e göre seçilir.
  - Araç: Unsloth (Colab'da hazır defter).
- **Çıktı:** GGUF (q4_K_M, yaklaşık 2,5 GB) olarak Ollama'ya alınır (`phi4-mini-sigma`). Değerlendirme bu bilgisayarda mevcut `deney.py` ile yapılır: aynı 17 kural, aynı koşullar, aynı tohumlar, 459 deneme (yaklaşık 3 saat).
- **Karşılaştırma:** Phi-4-mini taban (mevcut ve denetlenmiş 459 deneme) ile Phi-4-mini + LoRA. Ölçütler: geçerlilik, P/R/F1, onarım kazancı, varyasyon seti. Kural düzeyinde Wilcoxon ve bootstrap (K-36 ile aynı yöntem). Analiz planı eğitimden **önce** sabitlenir.
- **Denetim:** Mevcut `kodlar/denetim/denetim.py` ile D-4.

## 5. Nerede eğitilecek

Bu bilgisayar yetmiyor: 6,6 GB boş disk, 7,7 GB RAM, 6 GB ekran kartı, kurulu eğitim kütüphanesi yok. Seçenekler:

| Seçenek | Artı | Eksi |
|---|---|---|
| **Google Colab (ücretsiz T4)** (öneri) | Hemen başlanır; Unsloth defteri hazır; 3,8B QLoRA yaklaşık 30–90 dk | Oturum süresi sınırlı; Google hesabıyla giriş ve dosya yükleme gerekir |
| EVREN (SSB) | Akademik, ücretsiz kredi | Hesap ve kredi başvurusu gerekir, başlangıç süresi belirsiz |
| Yerel | Veri dışarı çıkmaz | Disk ve RAM yetersiz; en az 20 GB yer açılmalı, yine de sınırda |

Kural metinleri açık kaynak ve olay verisi kamuya açık Splunk verisi; buluta yüklenmesinde gizlilik sorunu yok.

## 6. İş adımları

1. SigmaHQ deposunu indir; eğitim kural kümesini ve benzerlik filtresini oluştur (yerel).
2. Eğitim verisini üret ve denetle: sızıntı kontrolü, bozma geri alınınca orijinal kurala dönülüyor mu (yerel).
3. Analiz planını yaz (K-37).
4. Colab defterini hazırla; sen çalıştırırsın, GGUF dosyasını indirirsin.
5. Ollama'ya içe aktar, 459 denemeyi koş (yerel, yaklaşık 3 saat).
6. Denetim (D-4), istatistik, rapor ve TÜBİTAK metnine ekleme.

## 7. Riskler

- **Yakın kopya:** Eğitim kurallarından biri değerlendirme kuralına çok benzerse, model testte o kuralı ezberden yazabilir. Önlem: benzerlik filtresi ve hariç tutulan kuralların listesinin rapora eklenmesi.
- **Colab oturumunun kopması:** Kontrol noktaları Drive'a kaydedilir.
- **Geçerlilik artar ama F1 artmaz:** Bu da sonuçtur ve araştırma sorusu tam olarak bunu ölçüyor.
