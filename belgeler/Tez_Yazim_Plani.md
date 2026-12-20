# Tez / makale yazım planı (18.12.2026)

Dayanak: `Değerlendirme.pdf` s. 7–11 (makale yapısı, katkılar, iddia dili, tekrarlanabilirlik listesi, stratejik öneri).
Sayılar yalnız denetlenmiş çıktılardan alınır (CLAUDE.md). Bağımsız çift etiketleme gelmeden "bağımsız etiketleme yapıldı" yazılmaz.

## Ana hikâye (hocanın stratejik önerisi, s. 11)

> LLM'ler sentetik olarak bozulan güvenlik kurallarını onarmayı öğrenebiliyor ancak bu beceriyi gerçek dünyadaki tespit hatalarına aktarmakta zorlanıyor.

Önerilen araştırma sorusu: *Can Small Fine-Tuned Language Models Generalize from Synthetic to Real-World Sigma Detection Rule Repair?*

Bugünkü kanıt (`Sonuclar_Grup2_3b.md`): Llama-LoRA'nın kazancı görülen bozmalarda +0,44 ve anlamlı; görülmeyen bozmalarda +0,03 ve anlamlı değil;
gerçek hatalarda (3b) yok. Hocanın 3. katkısı ("gerçek hata onarımını iyileştiren eğitim") K-53 ölçümüne bağlı.

**Katkılar (s. 8, literatürün sonunda açıkça yazılacak):**
1. Kuraldan bağımsız olay etiketleriyle gerçek tespit başarısının ölçülmesi.
2. Geçerlilik ile tespit doğruluğunun ayrılması.
3. Kontrollü bozmalarda öğrenilen onarımın gerçek Sigma hatalarına aktarımının incelenmesi.

## Bölümler, kaynaklar ve durum

| # | Bölüm | İçerik ve kaynak dosyalar | Şimdi yazılabilir mi? |
|---|---|---|---|
| 1 | Introduction | Problem, araştırma sorusu, 3 katkı | Evet |
| 2 | Related Work | Literatür tablosu (adım 23), SIEM / tespit mühendisliği / ATT&CK / FP yönetimi arka planı (s. 8, eksiklik 3); `Model_Secimi.md`, `Literatur_Kaynaklari.txt` | Evet (tablo henüz yok) |
| 3 | Problem Formulation | Üretim ve onarım görevleri, geçerlilik ve tespit doğruluğu tanımı; `Olcut_Tanimlari.md` | Evet |
| 4 | Proposed Framework | Hat (istem, düzenleme listesi, geri bildirim döngüsü, sigma check, pySigma/SQLite); mimari diyagram (adım 24) | Evet (diyagram çizilecek) |
| 5 | Dataset and Ground-Truth Construction | Splunk/Sysmon olayları, kuraldan bağımsız etiketleme, bölümler, üç test grubu (K-46, K-50), OTRF (K-48), eğitim verisi (K-53) | Evet; etiket güvenilirliği alt bölümü çift etiketlemeyi bekler |
| 6 | Experimental Setup | Modeller ve seçim gerekçesi (`Model_Secimi.md`), sürümler, nicemleme, tohumlar, tekrarlar, ortamlar (yerel/Colab/Kaggle), istatistik (K-44) | Evet |
| 7 | Results | 1. grup (`istatistik_K44.txt`), 2. grup ve 3b (`Sonuclar_Grup2_3b.md`), OTRF, hata türleri | Kısmen: K-53 modelleri ölçülünce tamamlanır |
| 8 | Ablation and Generalization Analysis | K-53 ablasyonları (11 model), K-54 boyut deneyi, görülen → görülmeyen → gerçek aktarım | Ölçüm bekliyor; genelleme kısmı şimdi yazılabilir |
| 9 | Threats to Validity | Etiket güvenilirliği, tek veri kaynağı, sentetik bozma, sınırlı kural kapsamı, güç, ortam farkı, 3b seçim yanlılığı, ön eğitim sızıntısı | Evet (ayrı bölüm) |
| 10 | Discussion | Aktarım sorunu, geçerlilik etkisi, He ve ark. 2022 ile karşılaştırma | Taslak şimdi, K-53 sonrası güncellenir |
| 11 | Conclusion | Temkinli iddialar (s. 8 örnek cümlesi) | En son |

## Tekrarlanabilirlik listesi (s. 9; makalede açıkça bulunacak)

| İstenen | Durum |
|---|---|
| SigmaHQ sürümü / commit | Var (HEAD `f4a212d3…`, K-50); Splunk veri commit'i açık madde |
| 17 kuralın sürümleri ve tam tanımları | Ek olarak verilecek (`veriler/sigmahq/`) |
| pySigma sürümü ve backend | pySigma 2.0.1, SQLite backend 2.1.1, sigma-cli 3.1.0 |
| Sysmon olaylarının işlenme yöntemi | Yazılacak (davranış birimi: bölüm, Image, CommandLine) |
| Model sürümleri ve nicemleme | Ollama özetleri ve q4_k_m (K-40, `ortam_*.json`) |
| Kod erişilebilirliği | GitHub deposu (son gönderimden sonraki değişiklikler gönderilmedi) |
| Tohumlar ve tekrarlar | K-44 (bootstrap 20261114), eğitim 20261128, deneme tohumları kayıtta |

## Yazımdan önce kalan deney işleri

| İş | Hocanın maddesi | Durum |
|---|---|---|
| K-53 modellerinin ölçümü (11 model) | Öncelik 5, 6 | Defter hazır; kısa deneme sonra tam koşu (~14 saat, kota) |
| Bağımsız çift etiketleme | Öncelik 1 (zorunlu) | Değerlendirici dosyaları bekleniyor |
| Claude referans koşusu | Öncelik 7 | Bağlayıcı hazır; `claude auth login` bekleniyor |
| Gemma 1B/4B/12B (K-54) | Teknik tablo 9 | Koşu bekliyor (~6–8 saat) |
| Literatür tablosu, diyagram ve grafikler | Öncelik 8, 10 | Yazım sırasında |
| Yeni kategorilerde ve OTRF'de model koşusu | Öncelik 4 (kapsam) | İsteğe bağlı; süre elverirse |
