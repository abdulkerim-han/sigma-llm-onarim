# D-22 — K-54 (Gemma 3 1B/4B/12B) bağımsız yeniden hesap

Betik: `d22.py`, ek sızıntı çözümlemesi: `sizinti2.py`, çıktı: `cikti.txt` (hepsi bu klasörde). `istatistik_k54.py` kullanılmadı; tanımlar K-44, Olcut_Tanimlari.md, K-53 eki (kötüleşen kural), K-50 eki (3b), K-54 ve K-54 eki'nden alındı. Proje dosyası değiştirilmedi.

## Hüküm: GEÇTİ (sayısal fark 0)

**Kaynaklar:** 1B g1/g2/g3 ve 4B g1 sürüm 1'den; 4B g2/g3 D-16'dan (`kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_gemma`, `-g3`); 12B sürüm 3'ten. Sürüm 2 kullanılmadı.

1. **Kayıtlar (51 kontrol, hepsi tamam):** Kayıt sayıları g1 459, g2 492, g3 108. 12B g3 107 kayıt; eksik 1 deneme, 12B g3 kümesi 4B g3 kümesinin alt kümesi. Yinelenen (is_id, koşul, tekrar) yok. Model adları doğru. Ortam dosyalarının hepsinde özet, Ollama 0.40.22 ve Tesla T4 doğru: 1B 97558784bdc9, 4B 68ceab7e468a, 12B b92b218582c5. 12B g2'de iki ortam dosyası var (ortam_0, ortam_488), ikisi de aynı. Deneme kümeleri ve tohumlar üç modelde aynı. Sürüm 3'teki 1B/4B kopyaları sürüm 1 ile aynı. 12B g1 iki sürümde aynı. 12B g2'nin sürüm 1'deki 488 kaydı, sürüm 3'teki ilk 488 kayıtla aynı.
2. **Hücreler: 31 hücre (22 düzeltme + 9 üretim), fark 0.** Her düzeltme hücresinde şu alanlar 1e-9 toleransla birebir tuttu: deneme, geçerli, n_kural, n_kural_G, makro A/B/G, başlangıç F1 (makroS), kazançA, kötüleşen. Destek sözlüğü de aynı; desteği 0 olan 1 kural dışarıda. JSON'da 12B 3b hücresi yok (K-54 eki'ne uygun).
3. **Holm ailesi: 8 test × {A, B, G} = 24 test, fark 0.** Şu değerler tuttu: n, iki ortalama, fark, iyi/kötü sayısı, kesin Wilcoxon p ve Holm p (3 ondalık; 4 ondalıkta da aynı), bootstrap %95 GA (3 ondalık). Bootstrap için numpy `default_rng(20261114)` kullanıldı, B=10000, yüzdelik yöntem. İki yönlü p'nin iki tanımı (|W−μ| ve 2·min kuyruk) bu verilerde aynı sonucu verdi. Birincil (A) sonuçlar şöyle: Holm'da anlamlı çıkanlar 12B−4B 1. grup amaç (p 0,007, Holm 0,048) ve 12B−4B 2. grup geri bildirim (p 0,005, Holm 0,043); öteki 6 test anlamlı değil.
4. **Test sızıntısı: sızıntı yok.**
   - Geri bildirimin 1. turundaki FP/FN sayıları, başlangıç kuralının geliştirme sayımıyla her denemede aynı (1358/1358).
   - Gösterilen örnek hiçbir turda geliştirme sayımını aşmıyor.
   - Amaç koşulunda örnek gösterilmiyor.
   - Geliştirme ve test sayımları 1358 denemenin 1295'inde farklı; yani bu kontrol test sayımını ayırt edebiliyor.
   - Metin eşleştirmesi ayrıca yapıldı: yalnız test bölümünde geçen ≥25 karakterlik 607 komut satırı istemlerde arandı. 140 kayıtta eşleşme çıktı, ama hepsi aynı tek komut satırından geliyor. Bu satır, düzeltme bölümündeki daha uzun bir komut satırının alt dizgisi; yani yanlış pozitif. Alt dizgi durumları ayıklanınca eşleşme 0.
   - Pozitif kontrol: geri bildirim istemlerinde düzeltme bölümünden 10.288 eşleşme var.

## Not (fark değil, yöntem gözlemi)
- 3b'deki 13 ölçülebilen görevin 2'sinde geliştirmede hata yok (`gelistirmede_hata` = 0). K-50 eki'ne göre bu görevler geri bildirim karşılaştırmasına girmemeli. Oysa `istatistik_k54` 3b geri bildirim hücresinde 39/39 deneme kullanıyor; benim yeniden hesabım da aynı tanımla tuttu. 3b betimsel ve Holm dışında olduğu için testleri etkilemez. Yine de tezde ya bu iki görev 3b geri bildirimden çıkarılmalı ya da dahil edildikleri not edilmeli.
