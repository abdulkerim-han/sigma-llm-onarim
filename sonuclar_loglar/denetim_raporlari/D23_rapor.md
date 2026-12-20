# D-23 — K-56 bağımsız denetim raporu (20.12.2026)

**Hüküm: GEÇTİ.** 743 kontrolde gerçek fark yok (729 hücre/alan + 14 bootstrap GA). Bootstrap uygulamasıyla ilgili bir not var.

Betikler: `d23.py` (ana yeniden hesap), `boot_np.py` (numpy bootstrap), `sizinti.py` (test sızıntısı). Hepsi scratchpad\d23 altında. Tanımlar K-44 (Olcut_Tanimlari) ve K-56 / eklerinden alındı; `istatistik_k56.py` kullanılmadı.

## 1. Kayıtlar ve tutarlılık
- Dört modelde de 141 kayıt var, (is_id, kosul, tekrar) tekil, dört deneme kümesi birebir aynı. Model adları llama3.1:8b, llama3.1-sigma, phi4-mini, phi4-mini-sigma; ayarlar.json ve ortam_0.json ile uyumlu.
- Hücre dağılımı her modelde aynı: gercek_hata 15+15, kontrollu_bozma 33+33, üretim 15×3.
- Colab ile Kaggle karşılaştırması: `hazir_kurallar.json` dört modelde (ayrıca Gemma ve Colab Phi'de) bayt düzeyinde aynı (sha256 51bc5bc72135…). ayarlar.json'da yalnız `model` ve `devam` yolu farklı (/content/... ile /kaggle/working/...). tekrar 3, tur 3, ornek 5, sozdizimi 2, motor pysigma, sahte False. Model özetleri projede kayıtlı olanlarla eşleşiyor. Colab Phi ile Kaggle Phi'nin özeti aynı (78fad5d1…).
- Destek (test hedefleri) olay verisinden sayıldı: R1 6, N1 23, F1 8, F3 6, S1 4. K-56 eki ve JSON ile aynı. 729 test ölçümünde F1 = 2TP/(2TP+FP+FN) ve TP+FN = destek tutuyor. gercek_hata başlangıcı hazir_kurallar ile aynı, onarim_kazanci tutarlı.

## 2. Hücreler (28 hücre, 3 ondalık)
- Geçerli, deneme, ls_uyumsuz, n_kural, makroA, makroB, makroS, kazancA, kötüleşen: 28 hücrenin hepsinde aynı.
- Kural düzeyi A-F1, başlangıç ve destek değerlerinin hepsi aynı.
- ls_uyumsuz bütün hücrelerde 0 (kendi logsource eşlemem K-56 madde 3'e göre yazıldı).
- LoRA − taban: n, taban, lora, fark, iyi/kötü değerlerinin 14 hücrede hepsi aynı.
- Bootstrap GA: numpy `default_rng(20261114)`, B=10000, `np.percentile` 2,5/97,5, kurallar tam ada göre sıralı. Bu uygulamayla 14/14 aynı.
  - **Not:** K-36 betiğindeki `random.Random` + sıralı-indeks yöntemiyle 5 sınır 3. ondalıkta ayrışıyor. Örnek: Llama gercek_hata/amac alt sınırı −0,181'e karşı −0,172. Llama üretim açıklama/örnekli/döngü sınırlarında 0,004–0,009 fark var.
  - Bu bir hesap hatası değil. K-44 yalnız "yüzdelik bootstrap, 10.000, tohum 20261114" diyor ve 5 kuralda GA kararsız (K-56 eki zaten "yorumlanmaz" diyor).
  - Tekrarlanabilirlik için RNG ve yüzdelik yöntemi tezde ya da KARARLAR'da bir cümleyle yazılabilir.

## 3. Test sızıntısı
- 1.742 istem tarandı ve içlerindeki 9.275 olay bloğu, 80.703 olayın aynı biçimde (alan listesi, 400 karakter kısaltma) oluşturulmuş görünümüyle eşleştirildi.
- 9.275 bloğun 9.275'i geliştirme (duzeltme) bölümüne düşüyor. Yalnız test ya da yalnız doğrulama görünümüne denk gelen blok yok, eşleşmeyen blok yok. Test görünümüyle çakışan geliştirme bloğu da yok.
- Blok sayısı her istemde fp_gosterilen+fn_gosterilen (+ örnek sayıları) ile tutuyor (uyuşmazlık 0).

## 4. Rapor dili
- istatistik_k56.txt'de "kapsandı", p değeri, Holm ya da Wilcoxon geçmiyor. Başlıkta "betimsel", LoRA bölümünde "yorumlanmaz; test yok" yazıyor, destek veriliyor.
- Gemma "eksik (18/141), raporlanmaz" diye çıkarılmış; JSON'da Gemma yok. A birincil, B ek. "Yalnız geçerli" ortalaması tek başına verilmemiş. K-56 ve eklerine uygun.
- Küçük notlar (hata değil):
  - (a) K-56 madde 6'daki P/R ve "eğitimde görülmemiş kategori" ifadesi ile S1 aday seçimi notu .txt çıktısında yok. Betik başlığında ve "yalnız process_creation ile eğitildi" satırında var; tez metninde yazılmalı.
  - (b) Betik kaynağı "en uzun kayit.jsonl" diye seçiyor. Şu an doğru dosyayı seçiyor (Colab Phi 30 < Kaggle Phi 141). Gemma Colab/Kaggle'da yeniden koşulursa kırılgan olabilir.
