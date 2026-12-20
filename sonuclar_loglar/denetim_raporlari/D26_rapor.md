# D-26 bağımsız denetim: K-53 geliştirme kapısı

Yöntem: kendi betiğimi yazdım (`d26.py`), kopya kullanmadım. Ham `kayit.jsonl` dosyalarından 78 hücreyi yeniden hesapladım. Veri kaynakları istatistik_v2 / grup2_3b / k53 / k54 betiklerindeki klasörlerle aynı. Gemma 1B/12B için tam uzunluktaki sürümü aldım; v1 ile v3 tam olduğunda bayt düzeyinde aynı çıktılar. 12B g2: v1'de 488, v3'te 492 kayıt; 492'lik sürüm kullanıldı. 12B g3: 107 kayıt, çıkarıldı. Destek bütün kaynaklarda birlikte hesaplandı ve kural başına tutarlı (assert geçti).

## Sonuç
- **Kontrol:** 780 alan karşılaştırması (78 hücre × 9 alan: deneme, geçerli, kabul, başlangıç, kapısız, kapılı, kötüleşen kapılı, kötüleşen kapısız, kural sayısı; JSON ile, tolerans 1e-9) ve 78 .txt satırı (3 ondalık). Toplam 858.
- **Fark:** 0.
- **Kapıda test bölümü kullanılıyor mu:** Hayır. 8.682 denemede test ve doğrulama TP/FP/FN değerleri rastgele değiştirildi, kabul kararı hiçbirinde değişmedi. Kod incelemesi de aynı sonucu veriyor: `gelistirme` = seçilen adayın `duzeltme` bölümündeki ölçümü (deney.py `aday`/`sec`), `baslangic.duzeltme` = başlangıç kuralının aynı bölümdeki ölçümü.
- **Eşitlikte:** 3.755 geçerli denemede geliştirme FP+FN eşit; hiçbiri kabul edilmedi, başlangıç kuralı kaldı.
- **Geçersiz çıktıda:** 2.777 geçersiz deneme var; hiçbiri kabul edilmedi, başlangıç kuralı kaldı.
- Saklanan test.F1 değerleri, TP/FP/FN'den hesaplananla 14.492/14.492 aynı. 95 None değeri yalnız destek 0 kurallarda çıkıyor; bunlar hesaptan zaten çıkarılıyor.

## Tanım notları (hata değil)
1. 1. grupta, test desteği 0 olan kurala ait 6 deneme her hücrede (toplam 120) deneme/geçerli/kabul sütunlarına giriyor, F1 hesabına girmiyor. Bu da 135 sayısının içinde. Tezde dipnot önerilir: "sayımlar bütün denemeler; F1 destek > 0 kurallar".
2. `turlar[i].gelistirme_fp/fn` alanı, o tura giren kuralın hatasını tutuyor; çıktının hatası değil. Kapı için doğru alan üst düzey `gelistirme` ve betik bunu kullanıyor. Kapıyı `turlar` alanından yeniden kurmaya çalışan biri yanılır.
3. Kod, tanımla (kesin küçük; test bölümü yok; geçersiz ve eşit durumda başlangıç) birebir örtüşüyor.

## Hüküm: GEÇTİ
