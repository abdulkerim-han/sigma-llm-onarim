# Denetim kaydı

## D-1 — Tam Llama koşusu `sonuclar_loglar/yeni_deney_20261113_000755` (13.11.2026)

Yöntem: Bağımsız betik (`deney.py` kodunu kullanmadan; yalnızca pySigma→SQLite motoru `degerlendir.py` ortak)
her geçerli kuralı ve her başlangıç kuralını olaylar üzerinde yeniden çalıştırdı, test bölümündeki TP/FP/FN/TN'yi
etiketlerden (`veriler/yeniden_olcum/etiketler.json.gz`) kendisi saydı, ortalamaları `ozet.json` ile karşılaştırdı.
Betik: oturumun geçici klasöründe `denetim.py` (gerekirse `kodlar/` altına alınabilir).

| Kontrol | Sonuç | Karar |
|---|---|---|
| 228 kayıt, 7 grup: geçerlilik, P, R, F1, başlangıç F1, onarım kazancı | 7 grubun tamamı `ozet.json` ile 3 ondalığa kadar aynı | **Onaylandı** |
| Kayıt başına test TP/FP/FN (kayıttaki değer ↔ yeniden çalıştırma) | 0 uyuşmazlık | **Onaylandı** |
| Test sızıntısı: istemlerde test bölümüne özgü komut satırı (≥20 karakter) | 0 | **Onaylandı** |
| Doğrulama sızıntısı | 2 eşleşme; ikisi de geliştirme olaylarında (CommandLine/ParentCommandLine) aynen geçen genel dizgiler (`"C:\WINDOWS\system32\cmd.exe" `, `cmd.exe /K "doskey git=…"`). Doğrulama olayı gösterilmemiş | **Onaylandı** (tesadüfi alt dizgi) |
| TN | `deney.py` yazmıyor; denetim betiği grup toplamlarını hesapladı (aşağıda) | Final raporda TN eklenmeli |

Onaylanan sayılar (test bölümü; P/R/F1 geçerli çıktılar üzerinden ortalama; TP/FP/FN/TN geçerli çıktıların toplamı):

| Görev / grup / koşul | Geçerli | P | R | F1 | Başl. F1 | Kazanç | TP | FP | FN | TN |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Düzeltme / gerçek hata / amaç | 2/6 | 1,000 | 0,969 | 0,984 | 1,000 | −0,016 | 16 | 0 | 1 | 1246 |
| Düzeltme / gerçek hata / geri bildirim | 5/6 | 0,500 | 0,013 | 0,024 | 1,000 | −0,976 | 1 | 606 | 49 | 2501 |
| Düzeltme / kontrollü bozma / amaç | 38/72 | 0,354 | 0,486 | 0,204 | 0,253 | −0,080 | 118 | 525 | 172 | 23182 |
| Düzeltme / kontrollü bozma / geri bildirim | 41/72 | 0,208 | 0,462 | 0,160 | 0,253 | −0,044 | 90 | 661 | 133 | 25011 |
| Üretim / açıklama | 10/24 | 0,291 | 0,333 | 0,163 | – | – | 4 | 207 | 20 | 6086 |
| Üretim / örnekli | 12/24 | 0,741 | 0,534 | 0,437 | – | – | 43 | 79 | 29 | 7431 |
| Üretim / döngü | 20/24 | 0,526 | 0,456 | 0,278 | – | – | 72 | 599 | 56 | 11910 |

Yorum için uyarılar (düzeltme gerektirmez, raporda belirtilmeli):
- Ortalamalar yalnızca geçerli çıktılar üzerinden; koşulların geçerlilik oranları çok farklı (ör. üretimde 10/24 – 20/24), bu yüzden F1'ler farklı alt kümeler üzerinden.
- Gerçek hata grubunda yalnız 2 iş var ve başlangıç kurallarının test F1'i 1,00; kazanç en fazla 0 olabilir.
- Kural başına test hedef sayısı küçük (regedit 1, sc stop 1, net user 2, Sysmon 0).

## D-2 — 17 kural, üç model (14.11.2026)

Koşular:
- Llama 3.1 8B: `yeni_deney_20261113_000755` (8 kural, D-1) + `yeni_deney_20261113_044152` (9 yeni kural, 231 kayıt).
- Phi-4-mini: `yeni_deney_20261113_094924` (17 kural, 459 kayıt).
- Gemma 3 4B: `yeni_deney_20261113_195155` (17 kural, 459 kayıt).

Yöntem D-1 ile aynı; betik artık proje içinde: `kodlar/denetim/denetim.py`. Değişiklikler:
- Yeni kuralların orijinal metni `veriler/sigmahq/` klasöründen okunuyor.
- Birden fazla koşu klasörü verilebiliyor; Llama'nın iki koşusu birleştirilerek 459 kayıt elde edildi.
- Model çağrılarının bitiş nedenleri sayılıyor.

Çıktılar: her koşu klasöründe `denetim_D2.txt`, ayrıca `sonuclar_loglar/denetim_D2_llama17_birlesik.txt`.

| Kontrol | Sonuç | Karar |
|---|---|---|
| 3 koşu × 7 grup: geçerlilik, P, R, F1, başlangıç F1, kazanç ↔ `ozet.json` | 21 grubun tamamı 3 ondalığa kadar aynı | **Onaylandı** |
| Kayıt başına test TP/FP/FN | 0 uyuşmazlık (üç koşu ve birleşik Llama) | **Onaylandı** |
| Test sızıntısı | 0 | **Onaylandı** |
| Doğrulama sızıntısı | Yalnız D-1'deki genel `cmd.exe` alt dizgileri (`"C:\WINDOWS\system32\cmd.exe" `, `doskey git=…`); yeni `susp_local…__10` eşleşmesi de aynı dizgi | **Onaylandı** (tesadüfi alt dizgi) |
| K-35 (`tekrar_siniri`) ile geçersiz sayılan çağrı | 0. Gemma'daki 2 "repeat limit" hatası yeniden denemeyle geçti. `length` ile kesilen çağrı: Llama 2, Phi 67, Gemma 9 | **Onaylandı**; Phi'nin uzunluk kesmeleri raporda belirtilmeli |
| Görev kümesi eşitliği | Üç modelde de 18 gerçek hata, 135 kontrollü bozma, 51×3 üretim denemesi; başlangıç F1'leri aynı (0,906 / 0,305) | **Onaylandı** |

Onaylanan sayılar (test bölümü, 17 kural; P/R/F1 geçerli çıktılar üzerinden ortalama, kazanç = her geçerli çıktının F1'i − kendi işinin başlangıç F1'i, ortalama):

| Görev / koşul | Model | Geçerli | P | R | F1 | Başl. F1 | Kazanç |
|---|---|--:|--:|--:|--:|--:|--:|
| Gerçek hata / amaç | Llama | 6/18 | 1,000 | 0,774 | 0,799 | 0,906 | −0,124 |
| | Phi | 5/18 | 1,000 | 0,342 | 0,366 | 0,906 | −0,516 |
| | Gemma | 6/18 | 0,933 | 1,000 | 0,958 | 0,906 | 0,000 |
| Gerçek hata / geri bildirim | Llama | 12/18 | 0,678 | 0,328 | 0,301 | 0,906 | −0,600 |
| | Phi | 0/18 | – | – | – | 0,906 | – |
| | Gemma | 0/18 | – | – | – | 0,906 | – |
| Kontrollü bozma / amaç | Llama | 73/135 | 0,413 | 0,571 | 0,292 | 0,305 | −0,041 |
| | Phi | 35/135 | 0,515 | 0,436 | 0,264 | 0,305 | −0,125 |
| | Gemma | 49/135 | 0,351 | 0,614 | 0,257 | 0,305 | +0,013 |
| Kontrollü bozma / geri bildirim | Llama | 69/135 | 0,340 | 0,500 | 0,223 | 0,305 | −0,026 |
| | Phi | 31/135 | 0,367 | 0,519 | 0,255 | 0,305 | +0,001 |
| | Gemma | 5/135 | 0,127 | 0,500 | 0,104 | 0,305 | −0,236 |
| Üretim / açıklama | Llama | 32/51 | 0,389 | 0,548 | 0,276 | – | – |
| | Phi, Gemma | 0/51 | – | – | – | – | – |
| Üretim / örnekli | Llama | 21/51 | 0,700 | 0,527 | 0,449 | – | – |
| | Phi, Gemma | 0/51 | – | – | – | – | – |
| Üretim / döngü | Llama | 40/51 | 0,615 | 0,542 | 0,385 | – | – |
| | Phi, Gemma | 0/51 | – | – | – | – | – |

Varyasyon seti (K-31, ikincil ölçüt): `kodlar/varyasyon/varyasyon_olc.py` ile hesaplandı. Etiketlerde niyet–ölçüt
uyuşmazlığı 0. Bağımsız ikinci bir uygulamayla yeniden hesaplanmadı; raporda "ikincil, denetimi yalnız etiket
tutarlılığı" diye belirtilmeli. Sonuçlar her koşu klasöründe `varyasyon_ozet.json`; Llama 17 için `044152` klasöründe
(birleşik). F1 (geçerli çıktılar):

| Görev / koşul | Llama | Phi | Gemma |
|---|--:|--:|--:|
| Gerçek hata / amaç | 0,68 (n=6) | 0,34 (5) | 0,92 (6) |
| Gerçek hata / geri bildirim | 0,45 (12) | – | – |
| Kontrollü bozma / amaç | 0,39 (73) | 0,36 (35) | 0,38 (49) |
| Kontrollü bozma / geri bildirim | 0,35 (69) | 0,36 (31) | 0,23 (5) |
| Üretim / açıklama, örnekli, döngü | 0,36 / 0,36 / 0,36 | – | – |

Ek kontroller (14.11.2026):
- **Hazır SigmaHQ kuralları (test, 17 kural):** Bağımsız betik TP/FP/FN değerlerini `ozet.json` ile 17/17 aynı
  buldu → **Onaylandı**. Hatalı olanlar:
  - net_user_add: F1 0,667 (2 FP)
  - sysinternals_sysmon_config_update: F1 0 (1 FP, 0 hedef)
  - susp_local_system_owner_account_discovery: F1 0,75 (2 FP)
  - cmd_del_execution: F1 0,857 (1 FN)
  - csc_susp_dynamic_compilation: F1 0,829 (26 FN)

  Diğer 12 kural F1 1,0.
- **İstatistik (K-36):** `kodlar/analiz/istatistik.py` → `sonuclar_loglar/istatistik_K36.txt`. Girdi olarak yukarıda
  onaylanan kayıtları kullanır. Analiz kodu ayrı bir uygulamayla yeniden hesaplanmadı; kesin Wilcoxon fonksiyonu
  elle yazıldı (scipy yok).
- **Hata türleri:** `kodlar/analiz/hata_turleri.py` → `sonuclar_loglar/hata_turleri.txt`. Sınıflandırma hata
  metninde anahtar sözcük aramasıyla yapıldı; yaklaşıktır, yalnız betimsel kullanılmalı.

## D-3: TÜBİTAK başvuru metni (site) denetimi (14.11.2026)

İki bağımsız ajan sitede kayıtlı metni denetledi. Biri atıfları ve kaynakları, diğeri sayıları ve iç tutarlılığı kontrol etti. Ajanların önemli bulguları kaynak sayfası ve kendi verilerimizle yeniden kontrol edildi.

- **Kaynaklar:** 15 kaynağın 15'i birincil kaynakla aynı. Atıfların hepsinin kaynakçada karşılığı var ve kaynakçadaki her kaynağa metinde atıf var.
- **Alahmadi (2022) yanlış aktarılmış:** Metinde "yanlış alarmların çoğu" yazıyordu. Makalenin özeti ise yanlış alarm sanılan alarmların çoğunun aslında "benign trigger" olduğunu söylüyor. Cümle düzeltildi.
- **Sayılar:** Hepsi D-1/D-2 ile aynı.
- **İfade düzeltmeleri:** Sonuçtan güçlü 9 ifade, denetlenmiş sonuçların desteklediği düzeye çekildi. Ayrıntıları ve gerekçeleri:
  - **Özet:** "anlamlı iyileşme sağlamamıştır" yerine "gerçek bir iyileşme sağladığı gösterilememiştir" yazıldı. Phi'deki p = 0,008 farkı açıklandı.
  - **Gerçek hata, Llama 0,80 / 0,30:** Bu iki değer önce/sonra ölçümü değil, iki ayrı koşulun sonucu olarak yazıldı (betimsel).
  - **Üretim:** Sonuçlar nedensel olmayan bir dille yazıldı ve "anlamlı değil" notu eklendi.
  - **Varyasyon seti:** "belirgin biçimde" ifadesi kaldırıldı ve sonucun ikincil ölçüt olduğu belirtildi.
  - **Genelleme:** "yitirdiğine" ifadesi kaldırıldı. Genelleme eksikliğinin yalnız aşırı uyumla açıklanamadığı yazıldı.
  - **Onarım kazancı:** "Anlamlı biçimde pozitif değil" yerine gerçek aralık (−0,24 ile +0,01) yazıldı.
  - **Riskler:** Risk 2'nin Yöntem ile çelişen ifadesi, Risk 1'deki "5–10 kural" ifadesi ve Risk 3'ün kapsamı düzeltildi.
  - **İnce ayar:** Her yerde "süre ve donanım elverirse" koşuluyla yazıldı.
  - **Diğer:** Analiz planı cümlesi değiştirildi; test bölümünde hiç hedef olayı olmayan kural da sınırlılıklara eklendi; takvim ve Yöntem eşleşmesi düzeltildi (varyasyon seti, OTRF, ana model); veri bölme birimi "süreç ağacı" olarak yazıldı.
- **Sitedeki son durum:** Düzeltmelerden sonra site yeniden yüklendi. 14 alan (özet, 1.1, 1.2, Yöntem, 6 takvim satırı, 4 risk, kaynakça) md dosyasıyla SHA-256 ile karşılaştırıldı; hepsi aynı.

Yorum için uyarılar:
- Ortalamalar farklı büyüklükteki geçerli alt kümeler üzerinden; geçerlilik oranı düşük gruplarda (ör. Gemma
  kontrollü/geri bildirim 5/135) F1 güvenilir değil.
- Kazanç her işin kendi başlangıcına göre hesaplandığı için "F1 − Başl. F1" farkıyla aynı olmayabilir.
- Gemma'nın gerçek hata/amaç F1'i 0,958 olsa da kazancı 0: geçerli çıktılar başlangıç kuralının ölçümünü değiştirmiyor.
- Phi ve Gemma sıfırdan geçerli kural üretemedi. Hatalar: geçersiz YAML, yinelenen anahtar, `condition` eksikliği.
  Modele özel istem değişikliği yapılmadı (K-33).

## D-4: Phi-4-mini + LoRA (phi4-mini-sigma) koşusu (28.11.2026)

Koşu: `sonuclar_loglar/yeni_deney_20261128_220515` (459 deneme; ayarlar taban Phi koşusuyla aynı: 17 kural, 3 tekrar,
en fazla 3 tur, aynı tohumlar). Denetim: `kodlar/denetim/denetim.py` → `.../denetim_D4.txt`.

- **Sayılar:** 7 grubun hepsinde bağımsız yeniden hesaplanan geçerlilik, P, R, F1, başlangıç F1 ve kazanç `ozet.json` ile aynı. TP/FP/FN uyuşmazlığı 0.
- **Hazır kurallar:** 17/17 aynı (D-2 ile aynı).
- **Sızıntı:** Denetim 3 işaret verdi; üçü de doğrulama bölümünde (test değil) ve genel `cmd.exe` dizgileri. Bu dizgiler geliştirme olaylarının üst süreç komut satırında da geçiyor. Aynı işaretler taban Phi koşusunun D-2 denetiminde de çıkmıştı. Gerçek test sızıntısı 0.
- **Eğitim verisi sızıntısı:** `veri_hazirla.py` denetimi 0 test komut satırı (bkz. `veriler/ince_ayar/ozet.json`).
- **Bitiş nedenleri:** 1.005 `stop`, 23 `length` (en fazla belirteç sınırı).
- **Geçersiz üretim nedenleri (açıklama koşulu, 40/51):** 23'ü `detection` eksik; model eğitim cevaplarında olmayan bir `description:` alanı yazıp yarıda bırakıyor. Kalanlar YAML sözdizimi ve yinelenen anahtar.

İstatistik: `kodlar/analiz/istatistik_ince_ayar.py` → `sonuclar_loglar/istatistik_ince_ayar_phi.txt`. Yöntem K-36 ile aynı (fonksiyonlar `istatistik.py`'den alınır); ek olarak kural düzeyinde geçerlilik oranı karşılaştırması.

## D-5: Llama 3.1 8B + LoRA (llama3.1-sigma) koşusu (29.11.2026)

Koşu: `sonuclar_loglar/yeni_deney_20261129_152229` (459 deneme, 169 dk). `ayarlar.json` taban Llama koşularıyla
(`yeni_deney_20261113_000755` + `..._044152`) yalnız `model` alanında farklı (aynı 17 kural, 3 tekrar, en fazla 3 tur,
aynı tohumlar). Denetim: `kodlar/denetim/denetim.py` → `.../denetim_D5.txt`.

- **Sayılar:** 7 grubun hepsinde bağımsız yeniden hesaplanan geçerlilik, P, R, F1, başlangıç F1 ve kazanç `ozet.json` ile aynı. TP/FP/FN uyuşmazlığı 0.
- **Geçerlilik:** 459/459 (tüm gruplarda %100).
- **Hazır kurallar:** 17/17 aynı (D-2, D-4 ile aynı).
- **Sızıntı:** 3 işaret. Üçü de doğrulama bölümünde ve D-2/D-4'teki genel `cmd.exe` dizgileriyle aynı. Gerçek test sızıntısı 0.
- **Eğitim verisi sızıntısı:** Phi ile aynı eğitim verisi (`veriler/ince_ayar/ozet.json`, 0 test komut satırı).
- **Bitiş nedenleri:** 764 `stop`, 5 `length`.
- **Model dosyası:** Ollama model deposu 29.11.2026'da `D:\.ollama\models`'e alındı; `llama3.1-sigma` oradan aynı Modelfile ile yeniden oluşturuldu ve kimliği (22c4d086e5d2) koşudaki modelle aynı.

İstatistik (K-41): `kodlar/analiz/istatistik_ince_ayar_llama.py` → `sonuclar_loglar/istatistik_ince_ayar_llama.txt`. Yöntem K-39 ile aynı; kayıt sayıları 459/459/459.

## D-6 (05.12.2026): Nihai_Rapor_20261205.md, ince ayar bölümü
- §8.3–8.7 sayıları kaynaklarla karşılaştırıldı: `denetim_D4.txt`, `denetim_D5.txt`, `ince_ayar_ek_tablolar.txt`,
  `varyasyon_konsol.txt`, `istatistik_ince_ayar_phi.txt`, `istatistik_ince_ayar_llama.txt`. Uyuşmazlık yok.
- §4.1 (etiket kontrolü) boş; kontrol tamamlanınca ayrıca denetlenecek.

## D-7 (05.12.2026): Etiket kontrolü
- `kontrol_karsilastir.py` çıktısı `sonuclar_loglar/ikinci_kisi_kontrol.txt`: 268/268 etiketli, emin_degilim 0;
  üç sınıf uyum %85,8, kappa 0,735 [0,655; 0,808]; iki sınıf kappa 0,719 [0,633; 0,799]; 38 uyuşmazlık
  (kapsam dışı→hedef 25, sarmalayıcı→hedef 7, hedef→kapsam dışı 5, hedef→sarmalayıcı 1).
- Girdi: `kontrol_listesi_elle dolduruldu.xlsx`; raporlama biçimi K-43'te.

## D-8 (15.12.2026): İş listesi 6–9. adımların analizleri
**Denetlenenler**
- **İstatistik (K-44):** `istatistik_v2.py`, F1'leri ham TP/FP/FN'den hesaplar. Eski tanımla üretilen sonuçlar eski çıktıların 56 F1 satırıyla karşılaştırıldı: 42'si fark ve p olarak aynı. Kalan 14 satır LoRA modelini başka bir modelle (Phi-LoRA − Llama, Llama-LoRA − Phi-LoRA) karşılaştırıyor; K-44 ailelerinde yok, bu yüzden eşleri yok.
- **Sızıntı analizi:** 5 modelin geçerli çıktılarının test TP/FP/FN değerleri yeniden hesaplandı; kayıtla uyuşmayan 0.
- **Kaynak dosyalar:** Geliştirme, doğrulama ve test arasında ortak kaynak dosya 0.

**Henüz ikinci bir betikle denetlenmeyenler:** `hata_turu_onarim.txt`, `varyasyon_alt_grup.txt`, kural benzerliği (kosinüs) değerleri. Rapora girmeden önce 22. adımda denetlenecek.

**Analiz sırasında yapılan düzeltme:** Hata türü betiğinde "ölçülebilir görev" ilk çalıştırmada TP/FP/FN'si değişen görevdi; "test F1'i düşen görev" olarak değiştirildi (42 → 41 görev). Metin karşılaştırmasında liste değerlerinin sırası da önemsiz sayıldı. İki değişiklik de ilk çıktı görüldükten sonra yapıldı.

**Bulunan sınırlar**
- `etiketle.py`, tırnak içindeki iç içe `powershell -EncodedCommand` satırını ve `d^el` yazımını hedef saymıyor; adı değiştirilmiş Sysmon'u da tanımıyor. Ölçütler değiştirilmedi.
- Alt grup sonuçları sentetik olaylara dayanır; kural başına alt grupta çoğunlukla 1 olay var.

## D-9 (16.12.2026): 2. test grubunun denetimi (K-46)
`kodlar/denetim/denetim_gorulmeyen.py` → `sonuclar_loglar/denetim_gorulmeyen.txt`.
- 82 görev, 82 benzersiz kimlik, kural ve tür başına en çok 1 görev.
- 1. gruptaki bir görevle aynı bozuk kural 0; bozuk kuralın metni eğitim verisinde 0.
- Test F1 ortalaması (görev üzerinden), bozuk → hazır: yanlış operatör 0,114 → 0,944; yanlış alan 0,218 → 0,936; fazladan
  koşul 0,143 → 0,944; değer kısaltma 0,459 → 0,931; yazım hatası 0,253 → 0,950; bağlaç 0,040 → 0,947.
- `deney.py` yeni `--gorevler` seçeneğini aldı; önceki sürüm `deney_v1_20261216.py`. Eski kipte aynı iş listesi kuruluyor.

## D-10 (16.12.2026): Colab paketi (K-47)
Paket temiz bir Ubuntu 24.04'te (WSL, Python 3.12) sahte modelle denendi; Colab'ın kendisinde ve gerçek modelle henüz denenmedi.
- 17 hazır kuralın test sonucu Windows ile aynı. Ortak 8 kayıtta başlangıç, test sonucu ve tohum aynı.
- Koşu yarıda kesildi, yerel klasör silindi, Drive kopyasının sonuna bozuk satır eklendi: 11/24'ten sürdü, 24 benzersiz kayıtla bitti.
- Bulunan sorun: sigma-cli 3.1.0 ile pySigma 2.0.1 normal kurulumda çakışıyor. Defter, yereldeki bileşimi `--no-deps` ile kurup sürümleri denetliyor.

## D-11 (16.12.2026): OTRF dış doğrulama (K-48)
`kodlar/denetim/denetim_otrf.py` eşleştirmeyi pySigma ve SQLite kullanmadan, ayrı yazılmış bir motorla yaptı.
- Davranış sayısı (866), kural başına hedef sayıları ve hazır kuralların TP/FP/FN'leri aynı.
- 90 makro F1 hücresinin 88'i aynı. 2 hücre (Phi-LoRA üretim/döngü, A ve B) karşılaştırılamadı: bir kural anahtar kelime araması kullanıyor.
- **Sınır:** Etiket ölçütleri iki betikte ortak; etiketlerin doğruluğunu bu denetim göstermez. Yakın kopya analizi ikinci betikle denetlenmedi.
- **Yazım koşulu:** 10 kuralın 6'sında 1–3 hedef var. `susp_local` hedeflerinin 6/9'u, `csc` hedeflerinin 4/11'i yakın kopya.
  OTRF artışı sentetik bozmalardadır; gerçek hata onarımı kanıtı olarak sunulmaz (gerçek hatada 3 kural, sonuç karışık).

## D-12 (16.12.2026): 3b görevleri (K-50)
- 18 görev, 7 kural; testte ölçülebilen 13 görev, geliştirmede hatası olan 16 görev. 18 ve 13, hoca denetçisinin ayrı sayımıyla aynı.
- Modele gösterilecek metin (kimlik ve açıklama çıkarılmış hâl) eski sürümle aynı olayları yakalıyor. Görev metinlerinin hiçbiri mevcut LoRA eğitim verisinde yok.
- Çalıştırılamayan eski sürümler görev yapılmadı; `gercek_hata_gorevler.txt` içindeki sayı aynı sürümü iki kez sayabilir.
- Görevler henüz hiçbir modelde koşulmadı. Eğitim aday havuzu (`egitim_adaylari.json.gz`) ikinci betikle denetlenmedi.

## D-13 (16.12.2026): Hoca denetimi 3. tur düzeltmeleri
- **Bölme (K-51 ek 2):** Denetçinin "klasörün bölümü belli" ifadesi kısmen doğru: eski bölme olay düzeyinde, 215 klasörün 68'inde karışık.
  Geliştirmede tek olayı olan klasör artık geliştirmede kalır.
- **Önceki 9 kurallık aday listesi geçersizdir.** Kuraldan bağımsız tanımlarla, 50 MB altı veride 10 davranışın 4'ü kabul ölçütünü sağladı
  (R1, N1, F1, S1; `yeni_kategori_destek_50mb_alti.txt`). Büyük dosyalar okununca sayım yinelenir; tanımlar ve ölçüt değişmez.
- **3b görevleri:** 18 göreve hata kategorisi ve kapsam işareti eklendi (7'si işaretli); görev içerikleri değişmedi.
- **K-45:** "kodlama" ikiye ayrıldı. Hazır kurallar ad değiştirmede 0,636 (11 kural), komut gizlemede 0,000 (4 kural). Önceki sayılar aynı kaldı.
  4 kural az olduğu için genelleme yapılmaz. Bu ayrım ikinci betikle denetlenmedi.
- Açık: gerçek hata eğitiminde geri bildirimli örnek yalnız 94 çiftten üretilebilir (raporda yazılacak); OTRF kör listesine `net use` örneği.

## D-14 (16.12.2026): Yeni kategori destek sayımı
- `kodlar/denetim/denetim_destek.py` bölmeyi, tanımları ve sadeleştirmeyi yeniden yazdı. R1, N1, F1, F3'ün altı sayısı da birebir aynı.
  S1'de geliştirme 23 yerine 24: karışık eğik çizgili tek yol (`...\Downloads/dbutil...`) ilk betikte kaçmış. Doğrulama, test ve kabul sonucu aynı.
- Keşif sayılan 5 davranış ikinci betikle sayılmadı.
- 35 büyük dosyanın tamamı sha256 ile doğrulandı, hata yok.
- **Koşu olayı:** 21:12'de Ollama model sunucusu bellek darlığında kapandı (500), yeniden başladı; istek K-34'e göre aynı tohumla tekrarlandı.
  Ekran kartındaki katman sayısı aynı (23/33). Model koşarken bellek isteyen analiz çalıştırılmayacak.
