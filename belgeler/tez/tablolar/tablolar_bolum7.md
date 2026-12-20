<!-- tez_tablolari.py ile uretildi; elle degistirme. Kaynak: denetlenmis kayitlar (D-14..D-19). -->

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


Kural sayısı (test hedefi olan): 1. grup 12, 2. grup 16, 3a 6, 3b 6. Yerel modeller 3 tekrar, Claude Sonnet 5.5 1 tekrar. Ölçüt A: geçersiz düzeltmede başlangıç kuralı yerinde kalır. 1. grup eğitimde görülen, 2. grup görülmeyen bozma türleridir; 3a güncel SigmaHQ kuralının hatası, 3b SigmaHQ geçmişindeki geliştirici düzeltmeleridir. Referans satırı istatistik testlerine girmez.


**Tablo 7.2. Sıfırdan üretim: test bölümünde kural düzeyi makro-F1 (ölçüt A; geçersiz üretim = 0) ve geçerli çıktı oranı**

| Model | Üretim açıklama | Üretim örnekli | Üretim döngü |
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


16 kural (test hedefi olan). Açıklama: yalnız amaç ve alanlar; örnekli: ek olarak geliştirme bölümünden 5 hedef + 5 kapsam dışı olay; döngü: örnekli + en çok 3 tur geri bildirim.


**Tablo 7.3. Hata türüne göre onarım (geri bildirim koşulu): iyileştirilen çıktı oranı ve parantez içinde ortalama onarım kazancı**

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


"İyileştirilen": çıktının test F1'i (ölçüt A) başlangıç kuralının test F1'inden büyük. Birim çıktıdır (betimsel; test yok); görev sayısı türdeki farklı görevlerdir. 2. grupta yalnız test F1'i bozmayla düşen 80 ölçülebilir görev kullanıldı (K-46 eki). Kategori eşlemesi K-46 madde 2'deki gibidir: değer kısaltma "kapsamı aşırı genişletme", yazım hatası "kapsamı aşırı daraltma" karşılığıdır. Danışmanın önerdiği kategorilerden "yanlış operatör" ve "yanlış bağlaç" hem görülen hem görülmeyen biçimde vardır; "eksik koşul" yalnız görülen, "fazladan koşul" ve "yanlış alan" yalnız görülmeyen gruptadır. 3b satırları SigmaHQ geçmişindeki gerçek hataların el ile verilmiş kategorisidir (testte ölçülebilen 13 görev); her kategoride 1–3 görev olduğundan yalnızca örnek niteliğindedir. Yerel modeller 3 tekrar, referans 1 tekrar.


**Tablo 7.5. İkincil ölçütler, geri bildirim koşulu: B (geçersiz çıktı = 0), G (yalnız geçerli çıktılar; n = geçerli çıktısı olan kural) ve başlangıç kuralına göre kötüleştirilen kural sayısı (ölçüt A)**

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


B, uçtan uca kullanımda geçersiz bir çıktının hiçbir olayı yakalamadığını varsayar; G, modelleri farklı alt kümelerde ölçtüğü için modeller arası karşılaştırmada dikkatle okunmalıdır. "Kötüleşen": kuralın ortalama A-F1'i başlangıç kuralınınkinden düşük.
