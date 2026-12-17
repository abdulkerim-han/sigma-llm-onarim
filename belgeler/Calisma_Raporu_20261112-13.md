# Çalışma raporu — 12–13 Kasım 2026

Hocanın son notundaki çerçeveyle (iki görev, kurala özgü "hedef / kapsam dışı" etiketleri, geliştirme–doğrulama–test
bölmesi, en fazla 3 geri bildirim turu) yapılan ilk tam deney ve kapsam genişletme çalışması.
Sayıların kaynağı ve denetim durumu her bölümde belirtilmiştir.

## 1. Özet

- 8 kural üzerinde Llama 3.1 8B ile **iki görevin ilk tam deneyi** tamamlandı (228 koşu, 262 dk) ve bağımsız denetimden geçti.
- **Ana bulgu:** FP/FN örnekleriyle geri bildirim, Llama'da kural düzeltmeyi iyileştirmedi; çoğu durumda kötüleştirdi.
  Sıfırdan üretimde etiketli örnek vermek işe yaradı; geri bildirim döngüsü geçerliliği artırdı ama F1'i düşürdü.
- Kapsam **17 kurala** genişletildi; danışmanın istediği **varyasyon test seti** ve **ikinci kişi kontrol listesi** hazırlandı.
- 9 yeni kuralın Llama koşusu başlatıldı ancak 7/231 koşuda kesildi; sürdürülecek.

## 2. Deney düzeni (değişiklikler)

| Karar | Ne | Neden |
|---|---|---|
| K-29 | Model çıktısında yinelenen YAML anahtarı geçersiz sayılır | YAML okuyucu sonuncuyu alıp öncekini sessizce atıyordu; ölçülen kural modelin kuralı olmuyordu ve geçerlilik şişiyordu |
| K-30 | Kapsam 8 → 17 kural | Hocanın "5–10 kuralla doğrula, sonra genişlet" önerisi |
| K-31 | Ayrı varyasyon test seti (101 sentetik olay) | Hocanın "testte komut varyasyonları ve benzer normal davranışlar olmalı" isteği; sentetik veri ana teste karıştırılmadı |
| K-32 | İkinci kişi kontrol listesi (268 satır, kör) | Etiketlerin %10'unun ikinci kişi kontrolü |

Ayrıntılar: `belgeler/KARARLAR.md`.

## 3. 8 kurallık Llama deneyinin sonuçları

Kaynak: `sonuclar_loglar/yeni_deney_20261113_000755/`. **Denetim: onaylandı** (`belgeler/DENETIM.md`, D-1:
sayılar kayıtlardan bağımsız yeniden hesaplandı, 0 uyuşmazlık, test sızıntısı yok).

Test bölümü; P/R/F1 geçerli çıktılar üzerinden ortalama.

| Görev / grup / koşul | Geçerli | P | R | F1 | Başl. F1 | Onarım kazancı |
|---|--:|--:|--:|--:|--:|--:|
| Düzeltme / gerçek hata / amaç | 2/6 | 1,00 | 0,97 | 0,98 | 1,00 | −0,02 |
| Düzeltme / gerçek hata / geri bildirim | 5/6 | 0,50 | 0,01 | 0,02 | 1,00 | −0,98 |
| Düzeltme / kontrollü bozma / amaç | 38/72 | 0,35 | 0,49 | 0,20 | 0,25 | −0,08 |
| Düzeltme / kontrollü bozma / geri bildirim | 41/72 | 0,21 | 0,46 | 0,16 | 0,25 | −0,04 |
| Üretim / açıklama | 10/24 | 0,29 | 0,33 | 0,16 | – | – |
| Üretim / örnekli | 12/24 | 0,74 | 0,53 | 0,44 | – | – |
| Üretim / döngü (3 tur) | 20/24 | 0,53 | 0,46 | 0,28 | – | – |

Hazır SigmaHQ kuralları testte: 6/8 hatasız; net user (F1 0,67) ve Sysmon (testte hedef yok) hariç.

**Yorum için sınırlar**
- Geçerlilik oranları koşullar arasında çok farklı; F1 ortalamaları farklı alt kümeler üzerinden.
- Gerçek hata grubunda yalnız 2 iş var ve başlangıç kuralları testte zaten F1 = 1,00; kazanç en fazla 0 olabilir.
- Bazı kuralların testte 1–2 hedefi var; kural bazında sonuçlar oynak.

## 4. Kapsam genişletme (17 kural)

Eklenen 9 kural (SigmaHQ adları): susp_local_system_owner_account_discovery, powershell_download_iex,
cmd_del_execution, sc_create_service, certutil_download, bitsadmin_download, csc_susp_dynamic_compilation,
hostname_execution, reg_dumping_sensitive_hives.

- Hedef tanımları yalnız SigmaHQ başlık/açıklamasından yazıldı; etiketleme kural eşleşmesini kullanmaz.
- Eski 8 kuralın etiketleri bayt düzeyinde değişmedi.
- Seçim ölçütü: Image + CommandLine ile tanımlanabilir olmak, geliştirmede ve testte en az 1 hedef. Bu ölçütle 20'ye
  ulaşılamadı; elenenler ve nedenleri K-30'da.
- 4 kuralın SigmaHQ metni projede yok (certutil_download, bitsadmin_download, hostname_execution,
  reg_dumping_sensitive_hives): bunlarda şimdilik yalnız üretim görevi var. İndirme onayı bekliyor.

## 5. Varyasyon test seti (ikincil ölçüm)

101 sentetik olay (`kodlar/varyasyon/`), kural başına hedef varyasyonları ve hedefe benzeyen kapsam dışı olaylar.
8 kurallık deneyin seçilmiş kuralları bu sette ölçüldü (`varyasyon_ozet.json`). **Denetim: henüz yapılmadı.**

| Koşul | n | F1 (varyasyon) | F1 (gerçek test) |
|---|--:|--:|--:|
| Düzeltme / kontrollü bozma / amaç | 38 | 0,28 | 0,20 |
| Düzeltme / kontrollü bozma / geri bildirim | 41 | 0,29 | 0,16 |
| Üretim / açıklama | 10 | 0,26 | 0,16 |
| Üretim / örnekli | 12 | 0,30 | 0,44 |
| Üretim / döngü | 20 | 0,17 | 0,28 |

Döngü koşulunun varyasyon setinde en düşük F1'i alması, geri bildirimle modelin gösterilen örneklere uyup
genellemeyi kaybettiği yorumuyla uyumludur (henüz istatistiksel olarak sınanmadı). Hazır SigmaHQ kuralları da bu
sette kusursuz değil (ör. schtasks, base64_invoke, cmd_del'de kaçırma); set SigmaHQ'ya göre kolaylaştırılmamış.

## 6. Açık işler

1. 9 yeni kuralın Llama koşusunu `--devam` ile sürdürmek (kesildi: 7/231).
2. Denetim: genişletme koşusu ve varyasyon ölçümü.
3. İkinci kişi kontrolü: `veriler/yeniden_olcum/ikinci_kisi/kontrol_listesi.csv` doldurulmalı (insan işi).
4. Onay bekleyen indirmeler: 4 SigmaHQ kural dosyası, Gemma modeli.
5. Phi (ve onay gelirse Gemma) koşuları; final rapor ve TÜBİTAK metinlerinin güncellenmesi.
6. Geçerlilik farkını hesaba katan ek analiz (geçersiz çıktıyı F1 = 0 sayan tablo) — sonuçlar görüldükten sonra
   eklenecekse "plandan sapma" olarak kaydedilmeli.
