# Yöntem kararları (yeni deney, hocanın son notundaki çerçeve)

Numaralar `arka_plan/KARAR_KAYDI.md` (K-01 … K-28) ile çakışmasın diye K-29'dan devam eder.

## K-29 — Yinelenen YAML anahtarı geçersiz sayılır (13.11.2026)

**Karar:** `kodlar/yeni_deney/deney.py` içindeki `denetle()`, model çıktısında aynı eşlemede yinelenen bir anahtar
varsa (ör. bir seçimde iki kez `Image|contains`) çıktıyı geçersiz sayar. Model, hata mesajıyla birlikte normal
sözdizimi yeniden denemesine (`--sozdizimi`, en fazla 2) girer.

**Gerekçe:** `yaml.safe_load` ve pySigma yinelenen anahtarda sonuncusunu alıp öncekini sessizce atar. Böylece
modelin yazdığından farklı (koşulu eksik) bir kural ölçülür ve "geçerli" sayılır. Kısa denemede
(`sonuclar_loglar/yeni_deney_20261112_235212`, net user, örnekli/döngü) bu durum görüldü. YAML 1.2 belirtimine göre
eşleme anahtarları benzersiz olmalıdır; dolayısıyla bu çıktı zaten geçerli bir Sigma/YAML belgesi değildir.

**Reddedilen alternatifler:**
- Olduğu gibi bırakmak: geçerlilik oranını şişirir, ölçülen kural modelin kuralı olmaz.
- Yinelenen değerleri programla birleştirmek: modelin niyetini (VE mi VEYA mı) tahmin etmek gerekir; ölçülen kural
  yine modelinki olmaz.

**Zamanlama:** Tam deney sonuçları görülmeden, kısa denemeden sonra ve tam koşudan önce alındı (plandan sapma değil).
Kısa deneme bu kontrolden önce koştuğu için sayıları tam deneyle karşılaştırılmaz.

## K-30 — Kapsam 8 → 17 kurala genişletildi (13.11.2026)

**Karar:** 9 SigmaHQ process_creation kuralı eklendi: susp_local_system_owner_account_discovery,
powershell_download_iex, cmd_del_execution, sc_create_service, certutil_download, bitsadmin_download,
csc_susp_dynamic_compilation, hostname_execution, reg_dumping_sensitive_hives. Adlar SigmaHQ dosya adıdır
(`proc_creation_win_` öneki atılmış); 5 kuralın SigmaHQ metni `veriler/kahin/gorevler.json`'da zaten var
(düzeltme görevi yapılabilir), 4'ünün (certutil_download, bitsadmin_download, hostname_execution,
reg_dumping_sensitive_hives) metni yok, bunlar şimdilik yalnız üretim görevinde. Hedef tanımları `kodlar/yeniden_olcum/hedef_tanimlari.yml`,
ölçütler `kodlar/yeniden_olcum/etiketle.py`, model amaçları `kodlar/yeni_deney/amaclar.yml`. Eski 8 kuralın
etiketleri değişmedi (bayt düzeyinde aynı; yedek `veriler/yeniden_olcum_8kural_20261112/`). Kural seçimini
kullanıcı onay beklemeden yapılmasına izin verdi (13.11.2026).

**Seçim yöntemi:** `veriler/kahin/tarama2.json` (hangi SigmaHQ kuralı havuzda neyle eşleşiyor) ve program
bazında davranış sayıları tarandı. Ölçüt: (1) davranış yalnız Image + CommandLine ile tanımlanabilmeli (ölçüm birimi
(bölüm, Image, CommandLine) olduğu için ParentImage'a dayalı kurallar alınmadı), (2) etiketlemeden sonra test
bölümünde en az 1 hedef olmalı, (3) geliştirme bölümünde en az 1 hedef olmalı (örnek ve geri bildirim için).
Hedef tanımı her zaman SigmaHQ başlık ve açıklamasından yazıldı; test hedefi çıksın diye tanım genişletilmedi.

**Elenen adaylar ve nedeni:** non_interactive_powershell, susp_elevated_system_shell (ebeveyn sürece dayalı);
attrib_hiding_files, auditpol_susp_execution, bcdedit_boot_conf_tamper, certutil_decode (testte hedef 0);
powershell_malicious_cmdlets (hedef tanımı kuralın dizgi listesini kopyalamadan yazılamıyor; testte 1 belirsiz olay);
regsvr32 squiblydoo, whoami /priv (geliştirmede hedef 0).

**Sınırlar (raporda belirtilecek):** 17 kural, CLAUDE.md'deki "~20" hedefinin altında; veride bu ölçütleri
sağlayan başka kural bulunamadı. Doğrulamada hedefi 0 olan kurallar: sysmon (eski), certutil_download,
bitsadmin_download, reg_dumping_sensitive_hives — bunlarda aday seçimi F1 yerine en erken tura düşer.
csc_susp_dynamic_compilation'da verideki tüm csc.exe olayları hedef (kapsam dışı csc yok); kolay bir kontrol kuralıdır.

**Reddedilen alternatif (K-30):** Test hedefi olmayan kuralları da almak (recall hesaplanamaz); 20'ye tamamlamak için
tanımları gevşetmek (etiketin kuraldan bağımsızlığını bozar).

## K-31 — Ayrı "varyasyon test seti" (13.11.2026)

**Karar:** Danışmanın "test bölümünde farklı komut varyasyonları ve hedefe benzeyen normal davranışlar
bulunmalı" isteği için 17 kuralın her birine elle yazılmış 101 sentetik olay (`kodlar/varyasyon/olaylar.py` →
`veriler/varyasyon/olaylar.json`): kural başına 2–6 hedef varyasyonu (büyük/küçük harf, anahtar sırası, tire
biçimleri, tam yol, tırnak, uzak sunucu, gizleme) ve 3 hedefe benzeyen kapsam dışı olay. Etiketler tüm kurallar
için `etiketle.py` ölçütleriyle verilir; yazarın niyetiyle 101/101 uyuştu. Kaydedilmiş (seçilmiş) kurallar bu sette
ayrıca ölçülür (`kodlar/varyasyon/varyasyon_olc.py`, çıktı `<koşu>/varyasyon_ozet.json`).

**Neden ayrı:** Danışmanın ilk talimatı sentetik normal logların ana test verisi yapılmamasını öneriyor. Bu yüzden
gerçek test bölümü değişmedi; varyasyon seti ikincil ölçüm olarak ayrı raporlanır. Model bu olayları hiçbir
aşamada görmez ve aday seçiminde kullanılmaz; bu yüzden geçmiş koşulara da sonradan uygulanabilir.

**Sınır:** Olayları ve etiket ölçütlerini aynı kişi (yürütücü ajan) yazdı; niyet–ölçüt uyumu bağımsız doğrulama
değildir. İkinci kişi kontrol listesine varyasyon seti de eklenmeli.

**Reddedilen alternatif:** Sentetik olayları test bölümüne karıştırmak (ana sonucu sentetik veriye bağlar).

## K-32 — İkinci kişi kontrol listesi (13.11.2026)

`kodlar/yeniden_olcum/kontrol_listesi.py` her kural için hedef/sarmalayıcı satırlarının %10'unu (en az 3) ve aynı
sayıda hedefe benzeyen kapsam dışı davranışı kör olarak çıkarır (268 satır, tohum 20261113):
`veriler/yeniden_olcum/ikinci_kisi/kontrol_listesi.csv` ikinci kişi doldurur, `kontrol_anahtari.csv` verilen
etiketleri tutar. Uyum yüzde ve Cohen kappa ile raporlanacak.

## K-33 — 4 kuralın SigmaHQ metni indirildi; Gemma 3 4B üçüncü model (13.11.2026)

**Karar:** certutil_download, bitsadmin_download, hostname_execution, reg_dumping_sensitive_hives kurallarının
SigmaHQ metni `raw.githubusercontent.com/SigmaHQ/sigma/master/rules/windows/process_creation/` adresinden
indirildi (`veriler/sigmahq/<kural>.yml`, 13.11.2026). `deney.py` bu klasörü okuyor; bu 4 kuralda da düzeltme görevi
ve hazır kural ölçümü yapılabilir. Gemma ailesinden `gemma3:4b` (Ollama) seçildi. Kullanıcı ikisinin indirilmesini
onayladı.

**Sınırlar:** (1) Diğer 13 kuralın metni `veriler/kahin/gorevler.json`'daki daha eski bir SigmaHQ anlık görüntüsünden
geliyor; bu 4'ü güncel master sürümüdür (sürüm farkı raporda belirtilmeli). (2) Model boyutları eşit değil
(Llama 8B, Phi-4-mini 3,8B, Gemma 3 4B); karşılaştırma "6 GB ekran kartında çalışan modeller" olarak yorumlanmalı.
(3) Phi-4-mini 17 kural koşusu bu dosyalar inmeden başladı; bu 4 kuralın düzeltme görevleri Phi için ayrıca
koşulmalı.

**Reddedilen alternatif:** Gemma 2 9B (6 GB'a sığmıyor); Phi'ye özel istem düzeltmesi (karşılaştırmayı bozar).

## K-34 — Ollama sunucu hatasında yeniden deneme (13.11.2026)

Koşular üç kez Ollama'nın tek bir isteğe döndüğü HTTP 500 / bağlantı hatasıyla tümden durdu (bellek yetersizliği,
model yeniden yükleme). `kodlar/hat/model.py` artık aynı isteği aynı tohumla 10, 30 ve 90 sn bekleyerek en fazla 3 kez
daha gönderiyor; yine olmazsa hata eskisi gibi yukarı iletiliyor ve koşu `--devam` ile sürdürülüyor. Yöntem, istem ve
ölçüm değişmedi. Yan etki: yeniden deneme olan çağrılarda kaydedilen `sure_sn` bekleme süresini de içerir (süre analizi
yapılırsa bu çağrılar ayıklanmalı). Reddedilen alternatif: hatalı isteği "geçersiz çıktı" saymak (geçerlilik oranını
model dışı bir nedenle düşürür).

## K-35 — "Token repeat limit" hatası geçersiz çıktı sayılır (13.11.2026)

Gemma 3 4B tam koşusu 10. işte durdu; 500 yanıtının gövdesi `{"error":"prediction aborted, token repeat limit reached"}`
idi. Bu, sunucu arızası değil: model JSON şeması altında aynı belirteci döngüde üretiyor ve Ollama üretimi kesiyor, yani
bozuk model çıktısı. K-34'teki "model dışı hata" gerekçesi burada geçerli değil. Karar: yeniden denemeler (K-34) yine
uygulanır; hepsi bu hatayla biterse `model.py` boş yanıt döner (`bitis_nedeni='tekrar_siniri'`), deneme geçersiz
sayılır ve koşu sürer. Diğer 5xx hataları K-34'teki gibi koşuyu durdurur. Hata gövdesi artık konsola yazılıyor.
Not: sonuçlar görülmeden önce, koşu ortasında alınmış bir karardır; aynı koddaki Phi/Llama koşularında bu hata yalnızca
yeniden denemeyle geçilmişse etkisi yoktur (denetimde `bitis_nedeni` sayılacak). Reddedilen alternatif: hatada koşuyu
durdurup elle sürdürmek (aynı tohum tekrar aynı döngüye girebilir; koşu ilerleyemez) ve `repeat_penalty` gibi örnekleme
ayarlarını yalnızca Gemma için değiştirmek (modeller arası karşılaştırmayı bozar).

## K-36 — İstatistiksel analiz: K-17 planının yeni çerçeveye uyarlanması (14.11.2026, plandan sapma)

**Tarihli not:** Bu karar D-2'deki ortalamalar görüldükten sonra, testler çalıştırılmadan önce yazıldı. Eski plan
(K-17, `belgeler/arka_plan/KARAR_KAYDI.md`) eski çerçeve içindi; dosyası (`ANALIZ_PLANI.md`) bu klasörde yok.
K-17'nin özü korunuyor: birincil analiz birimi **kural**, iki yönlü **Wilcoxon işaretli sıralar** testi.

**Karar:**
- **Birim:** Her kural için koşul başına bir değer: önce görev düzeyinde 3 tekrarın ortalaması, sonra kuraldaki
  görevlerin ortalaması. Karşılaştırma, iki koşulun da değeri olan kurallar üzerinden eşleştirilmiş farktır.
- **Geçersiz çıktı (birincil):** Düzeltmede geçersiz çıktı = başlangıç kuralı korunur (F1 = başlangıç F1,
  kazanç 0). Pratikte de onarım başarısızsa eski kural kalır. Üretimde geçersiz çıktı = kural yok (F1 = 0).
  Böylece geçerlilik ve doğruluk tek sayıda birleşir ve tüm görevler analize girer.
- **İkincil:** Yalnız geçerli çıktılar (D-2 tablolarındaki tanım); bir koşulda geçerli çıktısı olmayan kural o
  karşılaştırmadan düşer.
- **Karşılaştırmalar (model başına):**
  - Düzeltme / kontrollü bozma: geri bildirim − amaç (F1). Gerçek hata grubunda yalnız betimsel (6 görev, 6 kural).
  - Üretim: örnekli − açıklama ve döngü − örnekli (F1).
  - Modeller: aynı kurallarda Llama − Phi ve Llama − Gemma (kontrollü/amaç, kontrollü/geri bildirim, her üretim koşulu).
- **Test:** Kesin (tam numaralandırmalı) işaret-permütasyon Wilcoxon; sıfır farklar atılır, eşit değerlerde
  ortalama sıra. Etki için kurallar üzerinden bootstrap (10.000, tohum 20261114) ortalama farkın %95 GA'sı.
- **Çoklu karşılaştırma:** Düzeltme yapılmaz, p değerleri olduğu gibi raporlanır; kural sayısı küçük (≤17)
  olduğundan sonuçlar keşif niteliğinde yorumlanır.

**Reddedilen alternatifler:**
- Görev düzeyinde test: görevler aynı kuraldan türediği için bağımsız değil.
- Geçersizi düzeltmede F1 = 0 saymak: başarısız onarım kuralı silmez, aşırı ceza olur.
- Yalnız geçerli çıktılarla birincil analiz: koşulların geçerlilik oranları çok farklı (ör. Gemma 49/135 ile
  5/135), bu yüzden farklı alt kümeler karşılaştırılmış olur.

Kod: `kodlar/analiz/istatistik.py`.

## K-37 — İnce ayar aşaması: model, ortam, veri (28.11.2026)

**Karar (kullanıcı):** İnce ayar **Llama 3.1 8B** üzerinde, **Google Colab** (ücretsiz T4) ortamında, QLoRA ile
yapılacak. Eğitim verisi için SigmaHQ deposu indirilecek (kullanıcı onayı 28.11.2026).

**Teknik karar:** Colab'dan yalnız **LoRA adaptörü** (safetensors, ~150–200 MB) alınır ve Ollama'da mevcut
`llama3.1:8b` tabanına `ADAPTER` ile eklenir. Gerekçe: tam GGUF (~4,9 GB) indirilip Ollama'ya alınması ~10 GB disk
ister, bilgisayarda 6,6 GB boş yer var. Not: adaptör tam duyarlıklı/4-bit tabanda eğitilip q4_K_M tabana eklenecek;
küçük bir uyumsuzluk etkisi olabilir, raporda belirtilecek. Reddedilen: tam GGUF (disk), yerel eğitim (disk/RAM).

**Veri ilkesi:** Değerlendirmedeki 17 kural, önceki çalışmadaki 31 kural ve bunlarla aynı Image/CommandLine
değerlerini paylaşan kurallar eğitimden çıkarılır; eğitim istemlerinde yalnız geliştirme bölümü olayları kullanılır;
doğrulama bölümü yalnız kontrol noktası seçimi için; test bölümü dokunulmaz. Ayrıntı: `belgeler/Ince_Ayar_Plani.md`.
Analiz planı (taban Llama vs Llama+LoRA, K-36 yöntemiyle) eğitimden önce ayrıca yazılacak.

## K-38 — İki model sırayla: önce Phi-4-mini, sonra Llama 3.1 8B (28.11.2026)

**Karar (kullanıcı):** İnce ayar aynı eğitim verisiyle (`veriler/ince_ayar/`, 1.957 örnek) iki modelde sırayla
yapılır: önce **Phi-4-mini** (taban üretim geçerliliği 0/153; ince ayarın biçim hatalarına etkisi en net burada
görülür, eğitim ve test daha kısa), sonra **Llama 3.1 8B** (taban 93/153; ince ayarın tespit doğruluğuna etkisi).
Gerekçe: iki model birlikte "ince ayar biçimi mi, doğruluğu mu iyileştiriyor" sorusunu ayırır.

**Dışa aktarma:** Ollama'nın güncel belgelerinde ADAPTER ile hangi mimarilerin desteklendiği yazmıyor (28.11.2026
kontrolü). Bu yüzden Phi için adaptör modele birleştirilip GGUF q4_k_m (~2,5 GB) olarak alınır ve Ollama'ya
`FROM` ile, mevcut `phi4-mini` şablonu (TEMPLATE) korunarak eklenir. Llama için önce yalnız adaptör (~150–200 MB)
denenir; kabul edilmezse birleşik GGUF yedeği kullanılır (~4,9 GB; disk açılması gerekir).

**Önlem:** Phi-4-mini için Unsloth'un sohbet şablonu ve cevap işaretleri belgelerde doğrulanamadı; defterde
eğitimden önce, kayba yalnız asistan cevabının girdiğini denetleyen bir kontrol hücresi vardır ("MASKE TAMAM").

**Değerlendirme uyarısı (önceden yazıldı):** Eğitimdeki bozmalar testteki kontrollü bozma görevleriyle aynı
işlemlerle üretildi; o grupta ince ayarlı modelin kazancı kısmen "aynı tür yapay hatayı tanıma" olabilir. Ana
yorum gerçek hata grubu ve üretim görevi üzerinden yapılacak; kontrollü bozma ayrıca raporlanacak.

## K-39 — İnce ayar karşılaştırmasının analizi (28.11.2026)

**Karar:** Phi-4-mini taban ile Phi-4-mini + LoRA, K-36 ile aynı yöntemle karşılaştırılır (kural düzeyi, kesin
Wilcoxon, bootstrap %95 GA, tohum 20261114; birincil: geçersiz düzeltme = başlangıç kuralı, geçersiz üretim = 0).
Plandaki "geçerlilik" ölçütü için aynı kural düzeyi test geçerlilik oranına da uygulanır. Llama ile karşılaştırma
betimseldir. K-38 uyarısı geçerli: kontrollü bozma grubu eğitimle aynı tür yapay hatayı içerir; ana yorum gerçek hata
(6 kural, betimsel) ve üretim grupları üzerinden yapılır.
**Reddedilen alternatif:** yalnız geçerli çıktılar üzerinden karşılaştırma (taban Phi üretimde 0 geçerli çıktı
verdiği için ortak kural kalmıyor; ikincil analiz olarak raporlandı).

## K-40 — Llama ince ayarında dışa aktarma yolu (29.11.2026)

**Karar:** Llama 3.1 8B için de Phi'deki yol izlenir: adaptör modele birleştirilir, GGUF q4_k_m (~4,9 GB) olarak
alınır ve Ollama'ya `FROM` ile, `llama3.1:8b` şablonu (TEMPLATE) korunarak eklenir. Adaptör ayrıca Drive'a
yedeklenir. Eğitim ayarları (veri, r=16, alpha=16, 2 epok, lr 2e-4, eval_loss ile kontrol noktası seçimi) Phi ile
aynıdır. Defterde Phi eğitiminde elle yapılan sürüm sabitleri (unsloth-zoo 2026.11.12 uyumu) ve GGUF klasör adı
düzeltmesi (`<ad>_gguf_gguf/`) kalıcı hâle getirildi; eski defterler `*_v1_20261128.ipynb` adıyla saklandı.
**Gerekçe:** Disk açıldı (27 GB boş). Phi yolu uçtan uca çalıştı. Ollama'da adaptör (`ADAPTER`) dörtlü nicemlenmiş
taban üzerine uygulanınca eğitimdeki ağırlıklardan farklı bir tabana binmiş olur; birleşik GGUF iki modeli aynı
biçimde karşılaştırır.
**Reddedilen alternatif:** yalnız adaptör + `ADAPTER` satırı (K-38'deki ilk tercih; daha küçük, ama Phi ile
karşılaştırılabilirliği zayıflatır ve Ollama desteği belgelerde doğrulanamadı).

## K-41 — Llama ince ayar karşılaştırmasının analizi (29.11.2026)

**Karar:** K-39 yöntemi değiştirilmeden Llama'ya uygulanır: Llama 3.1 8B taban (iki koşu birleşik, 459 kayıt) ile
Llama + LoRA (`yeni_deney_20261129_152229`) kural düzeyinde kesin Wilcoxon ve bootstrap %95 GA (tohum 20261114) ile
karşılaştırılır. Birincil: geçersiz düzeltme = başlangıç kuralı, geçersiz üretim = 0. İkincil: yalnız geçerli
çıktılar. Kural düzeyi geçerlilik oranı da karşılaştırılır. Llama-LoRA ile Phi-LoRA karşılaştırması betimseldir.
K-38 uyarısı aynen geçerli. Betik: `kodlar/analiz/istatistik_ince_ayar_llama.py` (Phi betiği değiştirilmedi).
Bu karar istatistik çalıştırılmadan önce yazıldı; `ozet.json` özet sayıları denetim sırasında görülmüştü.
**Reddedilen alternatif:** Phi betiğini parametreli hâle getirmek (Phi çıktısının yeniden üretilebilirliğini
değiştirme riski).

## K-42 — İkinci kişi kontrolünün yürütülmesi ve uyum ölçüsü (05.12.2026)

**Karar:** K-32 listesi (268 satır, kör) `kodlar/yeniden_olcum/kontrol_excel.py` ile açılır listeli Excel dosyasına
çevrildi (`veriler/yeniden_olcum/ikinci_kisi/kontrol_listesi.xlsx`, talimat: aynı klasörde `TALIMAT.md`). Kontrolü
proje sahibi yapar; etiketleri program verdiği ve kontrol kör olduğu için bu bir insan–program uyumu ölçüsüdür,
bağımsız bir ikinci kişi değildir. Raporda bu yüzden sınırlılık olarak belirtilir. Ölçüler, liste doldurulmadan
önce `kodlar/yeniden_olcum/kontrol_karsilastir.py` içinde sabitlendi:
- Ana ölçü: üç sınıf (hedef / kapsam dışı / sarmalayıcı) üzerinde yüzde uyum ve Cohen kappa.
- Ek ölçü: iki sınıf (hedef / hedef değil).
- `emin_degilim` hesaba girmez ve sayısı raporlanır. Kappa için %95 bootstrap GA (2.000 örnek, tohum 20261205).
- Uyuşmayan satırlar listelenir; etiket değişikliği ayrı karar ve yeniden hesaplama gerektirir.

**Reddedilen alternatif:** CSV'yi doğrudan doldurmak. Türkçe Excel virgüllü CSV'yi tek sütunda açıyor ve serbest
yazım yazım hatası riskini artırıyor.

## K-43 (05.12.2026): Etiket kontrolünün sonucu ve nasıl raporlanacağı
**Durum:** Doldurulmuş liste `veriler/yeniden_olcum/ikinci_kisi/kontrol_listesi_elle dolduruldu.xlsx`. Proje sahibi
listeyi elle doldurdu; teknik kavramları anlamak için bir yapay zekâ aracından yardım aldı. Daha önce gelen
`kontrol_listesi_duzenlenmis.xlsx` (%100 uyum) bir ara sürümdü ve kullanılmadı.
**Karar:** Sonuç K-42'deki ölçülerle raporlanır: "proje sahibince elle, kavramlar için yapay zekâ yardımıyla yapılmış
ikinci etiketleme". Bağımsız ikinci kişi olmadığı sınırlılığı korunur. Etiketler değiştirilmez (uyuşmazlıklar
listelendi, ayrı karar yok).
**Reddedilen:** Sonucu bağımsız ikinci kişi kontrolü olarak sunmak; hiç raporlamamak.

## K-44 — Danışman değerlendirmesine göre yeni çalışma planı ve analiz değişiklikleri (15.12.2026)

**Karar:** `Is_Listesi_Degerlendirme.md` sırası izlenir. Aşağıdaki değişiklikler **plandan sapmadır**: eski sonuçlar
(p değerleri dahil) görüldükten sonra, danışmanın isteğiyle yapılıyor. Yeni hesap çalıştırılmadan önce yazıldı.
1. **Ölçütler** `belgeler/Olcut_Tanimlari.md` dosyasında tanımlıdır.
2. **Test desteği 0 olan kural** (sysinternals_sysmon_config_update) F1 ortalamalarına ve F1 karşılaştırmalarına
   girmez (F1 tanımsız); yanlış alarmı ayrıca raporlanır. Eski tanımla (F1 = 0) sonuç yan yana verilir.
3. **Geçersiz düzeltme** iki varsayımla raporlanır: A = başlangıç kuralı korunur (K-36'daki birincil), B = 0 (uçtan uca).
4. **Testler:** Ana test iki yönlü kesin Wilcoxon kalır (sıfır farklar atılır). Ortalama farkla aynı büyüklüğü sınayan
   kesin işaret çevirme testi ek olarak verilir. Güven aralığı: kurallar üzerinden yüzdelik bootstrap, 10.000 örnek,
   tohum 20261114 (K-36 ile aynı).
5. **Holm düzeltmesi** birincil analizde dört aile içinde ayrı ayrı: (a) taban modellerde koşul karşılaştırmaları,
   (b) taban modeller arası, (c) LoRA − taban, (d) LoRA modellerinde koşul karşılaştırmaları. Gerçek hata grubu da
   ailelere dahildir. Ek olarak bütün birincil testler tek aile sayılarak da verilir. Farkların hepsi sıfırsa p = 1.
6. **Etki büyüklüğü:** ortalama fark ve eşleştirilmiş sıra-iki serili korelasyon.
7. **Bağımsız çift etiketleme:** Proje dışından iki kişi, uyuşmazlıklar için üçüncü kişi. Ana ölçü iki değerlendirici
   arasındaki Cohen kappa ve Krippendorff alfa (nominal); ek olarak her birinin program etiketleriyle uyumu.
   `emin_degilim` kappa'ya girmez, sayısı raporlanır. Değerlendiriciler yapay zekâ aracı kullanmaz.
8. **K-43'teki kontrol (kappa 0,735)** makalede etiket güvenilirliği kanıtı olarak kullanılmaz; yerine madde 7 geçer.
**Reddedilen:** Yalnız p değerlerini düzeltip eski tabloları bırakmak; anlamlı çıkan testi sonradan seçmek.

## K-45 — Varyasyon alt grupları ve v2 olayları (15.12.2026)

Bu karar, alt grup ölçümü çalıştırılmadan önce yazıldı. Dayanak: danışman değerlendirmesi, madde 9.

**Karar:**
1. v1'deki 101 olay (K-31) değişmez. Her olay bir ya da birden çok alt gruba atanır; hiçbirine uymayan olay `diger` olur.
2. Eksik alt gruplar yeni bir dosyada (v2) **eşleştirilmiş** olarak yazılır: her kural için bir temel komut ve aynı
   komutun yalnız bir özelliği değiştirilmiş biçimleri. Alt gruplar: parametre sırası, büyük/küçük harf, yol, boşluk,
   kodlama/gizleme, aynı satırda birden çok komut. Benzer ama zararsız komutlar v1'den alınır.
3. Bir değişiklik o programda anlamsızsa olay yazılmaz. Zincirli komut yalnız cmd ve PowerShell kurallarında vardır;
   diğer programlarda zincir üst kabuğun satırında kalır ve o satır `sarmalayici` sayılır.
4. Etiketi `etiketle.py` ölçütleri verir. Ölçüt ile yazar niyeti uyuşmayan olay sayıma girmez, ayrıca listelenir.
   Ölçüt değiştirilmez.
5. Ölçü: hedef alt gruplarında duyarlılık (recall), zararsız alt grupta yanlış alarm oranı. Önce kural içinde, sonra
   kurallar arasında ortalama alınır. Yalnız geçerli çıktılar girer. Sonuç betimseldir, anlamlılık testi yapılmaz.

**Reddedilen:** v1 dosyasını genişletmek (önceki sonuçlar yeniden üretilemez olurdu); alt grup başına F1 (çoğu alt
grupta yalnız hedef olay var); ölçütleri yeni olaylara göre düzeltmek (etiket tanımı değişikliği olurdu).

**Sınır:** Olaylar sentetiktir ve yapay zekâ yardımıyla yazılmıştır; alt grup başına olay azdır.

## K-46 — 2. test grubu: eğitimde görülmeyen kontrollü hata türleri (16.12.2026)

Dayanak: danışman değerlendirmesi, madde 3 ve öncelik 3. Bu karar, görevler üretilmeden ve hiçbir model koşulmadan yazıldı.

**Karar:**
1. Üç test grubu ayrı raporlanır: (1) eğitimde görülen bozmalar (mevcut 45 görev), (2) görülmeyen kontrollü bozmalar
   (bu karar), (3) gerçek hatalar.
2. Yeni türler ve danışmanın tablosundaki karşılıkları:

| Tür | İşlem | Danışmanın kategorisi |
|---|---|---|
| `yanlis_operator` | `endswith`/`contains` → `startswith`; `contains\|all` → `contains` | Yanlış operatör |
| `yanlis_alan` | `Image` → `ParentImage`, `CommandLine` → `ParentCommandLine` | Yanlış alan seçimi |
| `fazladan_kosul` | Seçime gereksiz bir VE koşulu eklenir (üst süreç ya da kullanıcı) | Fazladan koşul |
| `baglac_degisimi` | `1 of` → `all of`, `or` → `and`, `and not` → `and`, `and not` → `or not` | Yanlış mantıksal bağlaç |
| `deger_kisaltma` | Bir değer aşırı genel parçasına kısaltılır (`\sc.exe` → `.exe`) | Kapsamı aşırı genişletme |
| `yazim_hatasi` | Bir değerde komşu iki harf yer değiştirir | Kapsamı aşırı daraltma |

   "Eksik koşul" 1. grupta zaten var (`alan_sil`).
3. Eğitimde yalnız `bozma.py` içindeki 5 işlem kullanıldı. 1. grubun üretebileceği bir bozuk kuralla aynı olan aday elenir.
4. Kabul ölçütü K-11 ile aynı: bozuk kural hem geliştirme hem test bölümünde orijinalden farklı davranmalı. Ölçüt
   etiketlere bakmaz; bu yüzden etiketler değişirse görev kümesi değişmez. Testte hedefi olmayan Sysmon kuralı alınmaz.
5. Dengeli seçim: her kural ve tür için en çok 1 görev, sabit tohumla rastgele (tohum 20261216). Bir kuralda uygun
   bozma yoksa görev yazılmaz.
6. F1 analizleri K-44 ile aynı kurallarla yapılır. Ana karşılaştırma LoRA − taban (grup 2, amaç ve geri bildirim).
   Holm ailesi: grup 2'nin LoRA − taban testleri. Grup 1 ile grup 2 arasındaki fark betimsel verilir; görevler farklıdır.
7. Tür bazındaki sonuçlar betimseldir.

**Reddedilen:** 1. grubu yeni türlerle karıştırmak (danışman ayrı istiyor); bütün uygun bozmaları almak (çok değerli
kurallar sonucu domine ederdi); bozmaları bir dil modeline yazdırmak (tekrarlanabilir olmazdı).

**Sınır:** `and not` → `or not` gibi bozmalar kuralı aşırı bozar. Bunlar da insan eliyle tanımlanmış sentetik
hatalardır; gerçek hataların yerine geçmez.

**K-46 eki (16.12.2026; görevler üretildikten sonra, tam koşulardan önce):**
- Çıkan set: 82 görev, 16 kural (`veriler/kahin/gorevler_gorulmeyen.json`). Yanlış operatör 16, yanlış alan 14, fazladan
  koşul 16, değer kısaltma 13, yazım hatası 15, bağlaç 8.
- Test F1'i bozmayla düşmeyen 2 görev var (`powershell_encode` değer kısaltma, `csc` yanlış operatör). Ana analizde 82
  görevin hepsi kalır (1. grupla aynı kural); tür bazındaki tabloda yalnız ölçülebilir 80 görev kullanılır.
- `regedit_import_keys` kuralının geliştirmede hedefi yok; geri bildirimde yalnız FP gösterilebilir.
- Eğitim cevaplarında yalnız `rename_field`, `add_value`, `set_condition`, `set_field` işlemleri geçiyor; silme işlemi hiç
  yok. Fazladan koşulu onarmak ise çoğunlukla silme gerektirir. Bu tür ayrıca yorumlanacak.
- Hat denemesi: llama3.1-sigma, 5 görev, 1 tekrar (`sonuclar_loglar/deneme_llama_sigma_20261216_195247`). Analize girmez.

## K-47 — 2. test grubu koşuları Colab'da (16.12.2026)

Koşulardan önce yazıldı. Kullanıcı, hız için bütün koşuların Colab'da yapılmasına karar verdi.

**Karar:**
1. Beş modelin 2. grup koşuları (82 görev, 2 koşul, 3 tekrar) Colab T4'te yapılır. Beşi de aynı ortamda koşulur; böylece
   LoRA − taban karşılaştırması ortamdan etkilenmez.
2. Yerelle aynı tutulanlar: Ollama 0.40.22, model dosyaları (özetler defterde denetlenir; farklıysa koşu başlamaz),
   pySigma ve sigma-cli sürümleri, kod, istemler, tohumlar ve üretim ayarları.
3. **Eşitlik kontrolü:** 1. grup ve gerçek hatalar yerelde ölçüldü. Ortam etkisini görmek için Llama-LoRA'nın düzeltme
   görevleri (45 + 6 görev, 306 deneme) Colab'da da koşulur ve yerel sonuçla karşılaştırılır. Aynı tohumla bile çıktıların
   birebir aynı olması beklenmez (farklı GPU). Bakılacak ölçü: koşul başına makro-F1 farkı ve kural düzeyinde %95 GA.
4. 1. grubun ana sonuçları yerel koşudan raporlanmaya devam eder; Colab tekrarı onların yerine geçmez.

**Reddedilen:** Yalnız taban Llama'yı Colab'a almak (karşılaştırmanın iki tarafı farklı ortamda olurdu); eşitlik
kontrolünü atlamak (grup 1 ile grup 2 farkı ortam farkıyla karışırdı).

## K-48 — OTRF ile dış doğrulama (16.12.2026)

Dayanak: danışman değerlendirmesi, madde 2 ve öncelik 4. OTRF olaylarının içeriğine bakılmadan yazıldı; yalnız dosya
adları ve boyutları görülmüştü.

**Karar:**
1. **Kaynak:** OTRF/Security-Datasets, commit `d9d40ef123d2c87d5d3df28c96bcab4f0faccc87` (MIT). `datasets/atomic/windows/*/host`,
   `datasets/compound/windows/apt3` (arşivler) ve `datasets/compound/apt29` altındaki olay kaydı arşivleri. Bellek
   dökümleri ve ağ kayıtları (pcap) alınmaz.
2. **Olaylar:** Yalnız Sysmon Event ID 1. Ölçüm birimi ana deneydeki gibi benzersiz (Image, CommandLine) davranışı.
3. **Sızıntı:** Komut satırı Splunk geliştirme ya da doğrulama bölümünde aynen geçen davranışlar çıkarılır. Splunk
   testinde geçenler kalır, sayısı raporlanır.
4. **Etiketler:** `etiketle.py` ölçütleri değiştirilmeden uygulanır. Hedef etiketli bütün davranışlar ve hedefe benzeyenler
   bağımsız değerlendiricilere gidecek ek listeye konur; sonuçlar o zamana kadar geçicidir.
5. **Ölçüm:** Kayıtlı geçerli kurallar (1. grup, gerçek hata, üretim) ve hazır SigmaHQ kuralları bu olaylarda çalıştırılır;
   model yeniden koşulmaz. 2. grup çıktıları gelince eklenir. F1, OTRF'de en az 1 hedefi olan kurallarda hesaplanır
   (K-44, A ve B varsayımları). Hedefi olmayan kurallarda yalnız yanlış alarm sayısı verilir.
6. **Karşılaştırma:** OTRF F1'i, aynı kuralların Splunk test F1'iyle yan yana verilir. Hedefli kural sayısı az olacağı için
   sonuç betimseldir; anlamlılık iddiası kurulmaz.

**Reddedilen:** OTRF'den seçme dosya almak (seçim yanlılığı); ölçütleri OTRF komutlarına göre düzeltmek (etiket tanımı
değişikliği olurdu); OTRF olaylarıyla geri bildirim koşmak (dış test olma özelliğini bozardı).

## K-49 — 2. test grubu koşuları yerelde (16.12.2026; K-47'den sapma)

Hiçbir 2. grup sonucu görülmeden yazıldı (yalnız 5 görevlik teknik deneme yapılmıştı, K-46; analize girmez).

**Neden:** Colab'a dosya yükleme adımı kullanıcı olmadan yapılamadı. Kullanıcı işlemler için yetki verip bilgisayardan ayrıldı.
**Karar:** Beş modelin 2. grup koşuları bu bilgisayarda yapılır (RTX 3050 6 GB, Ollama 0.40.22). Görevler, kod, tohumlar ve
ayarlar K-47 ile aynı. Beş model de aynı ortamda kalır. 1. grup da bu bilgisayarda koşulduğu için K-47 madde 3'teki eşitlik
kontrolüne gerek kalmaz. Sıra: Llama-LoRA, Phi-LoRA, Phi, Gemma, Llama. Sonuçlar görülünce sıra ya da kapsam değişmez.
**Reddedilen:** Kullanıcıyı beklemek (koşular en az bir gün gecikirdi); modelleri iki ortama bölmek (karşılaştırma bozulurdu).

**K-49 eki (16.12.2026; hoca denetimi 1. bulgu):** 14. adım, etiketler bağımsız değerlendirmeden geçmeden koşuluyor.
Gerekçe: koşu uzun sürüyor ve değerlendiriciler henüz yok. Etiketler geri bildirimde ve aday seçiminde kullanıldığı için,
bağımsız değerlendirmede etiketi değişen kuralların etkilenen görevleri yeni etiketlerle yeniden koşulur; kalan kayıtlar yalnız
yeniden ölçülür. O zamana kadar 2. grup sonuçları "geçici etiketlerle" diye anılır.

**K-48 eki (16.12.2026):** İlk ölçümde sarmalayıcı satırlar yanlış alarm sayılmıştı; K-03'e aykırı bir kod hatasıydı, düzeltildi
(makro F1 en çok yaklaşık 0,01 değişti; eski çıktı `otrf_dis_dogrulama_v1_sarmalayici_hatasi.txt`). Sonuçlar görüldükten sonra,
hoca denetiminin isteğiyle yakın kopya duyarlılık analizi eklendi. `powershell_base64_invoke` için kodlu komutlar kör listeye
konmadı: yük kısaltıldığı için değerlendirici karar veremez; bu kuralın OTRF etiketleri bağımsız doğrulanmamış kalır.

## K-50 — Gerçek hataların kaynağı: SigmaHQ geçmişi (16.12.2026)

Dayanak: danışman değerlendirmesi, madde 3 (3. test grubu: "gerçek Sigma kurallarından elde edilen doğal hatalar") ve öncelik 5.
Bu görevlerde hiçbir model çalıştırılmadan yazıldı. Görülenler: geçmiş taraması (`sonuclar_loglar/gercek_hata_gecmis.txt`) ve
eski sürümlerin etiketli olaylardaki ölçümü (`sonuclar_loglar/gercek_hata_test_surumleri.txt`).

**Bulgu:** `rules/windows/process_creation` geçmişinde (HEAD `f4a212d3…`) tespit bölümü değişen 3.971 sürüm çifti, 1.021 kural var.
17 değerlendirme kuralının çalıştırılabilen 79 farklı eski sürümünden 26'sı (7 kural) en az bir bölümde bugünkünden düşük F1 veriyor; 18'i testte.

**Karar:**
1. **3. test grubu**, mevcut 6 gerçek hata görevine ek olarak, bugünkü sürümden en az bir bölümde düşük F1 veren eski sürümlerden
   kurulur. Aynı kuralda bütün olaylarda aynı eşleşme kümesini veren sürümlerden yalnız en yenisi alınır. Model çıktısına göre görev
   seçilmez. Testte farkı ölçülemeyen görevler ayrı sayılır.
2. **Eğitim örnekleri**, 17 kural ve K-37'de çıkarılan akrabaları dışındaki kuralların (eski, yeni) çiftlerinden kurulur. Bu dışlama
   kural adıyla ve SigmaHQ kimliğiyle yapılır; ad değişiklikleri kaçmaz. Yalnız yapı değişikliği olan çiftler alınmaz.
3. Beklenen cevap, geliştiricinin yeni sürümüdür. Yeni sürümün kusursuz olduğu varsayılmaz: csc kuralında yeni sürümler etiketli
   olaylarda eskilerden kötü (test F1 1,00 → 0,83). Bu bir sınırlılık olarak yazılır.
4. Analiz birimi kuraldır (K-44). Yeni görevler az sayıda kuralda toplandığı için görev sayısı tek başına güç göstergesi sayılmaz.
5. Uzun eğitim ve koşular, 2. grup koşuları bitince ayrı kararla planlanır.

**Sınır:** Taban modeller SigmaHQ'nun herkese açık sürümlerini ön eğitimde görmüş olabilir; bu, doğal hatalarda dışlanamaz.
**Reddedilen:** Gerçek hataları elle yazmak (yine sentetik olurdu); commit mesajında "FP" geçenlerle yetinmek (438 çift; yanlış
negatif düzeltmeleri kaçardı).

**K-50 eki (16.12.2026; hoca denetimi 2. tur; görev ya da eğitim örneği üretilmeden, model çalıştırılmadan yazıldı):**
- **Sızıntı düzeltmesi:** Madde 2'deki "ad değişiklikleri kaçmaz" ifadesi yanlıştı: 186 çiftte kimlik yok, ikisi test kurallarının
  eski hâli. Eğitim çiftlerinde K-37 akrabalık ölçütü (ortak tespit değeri, kimlik, `related`) her çiftin hem eski hem yeni
  içeriğine uygulanır. Haric imzalar, 17+ kuralın **bütün tarihî sürümlerinden** toplanır. Ayrıca git ad zinciri izlenir:
  zincirin herhangi bir halkası hariçse zincirin tamamı çıkarılır.
- **3. grup iki parçadır ve ayrı raporlanır:** 3a = bugünkü kuralın geliştirmedeki hatası (mevcut 6 görev); 3b = eski sürümler.
  3b'de her farklı eşleşme kümesinden yalnız en yeni sürüm alınır. Geliştirmede FP/FN'si olmayan görevler geri bildirim
  karşılaştırmasına girmez; testte farkı olmayanlar ayrı sayılır. Hata kategorisi koşudan önce görev dosyasına yazılır.
- **Seçim yanlılığı:** 3b, bugünkü sürümün daha iyi olduğu durumlardan seçilir; bu yüzden "gerçek hataların temsilî örneklemi"
  değildir. Eski-yeni farkı bazen hata değil kapsam tercihi olabilir; görev dosyasında işaretlenir.
- **Güç:** 3b en çok 7 kuralda toplanır; sonuç betimsel verilir, anlamlılık iddiası kurulmaz.
- **Ezber ölçüsü (önceden sabit):** Her geçerli çıktının tespit bölümü bugünkü SigmaHQ sürümüyle karşılaştırılır: birebir aynı
  oranı (anahtar ve liste sırası yok sayılarak) ve tespit değerleri kümesinin Jaccard benzerliği. Aynı ölçü başlangıç kuralı için de verilir.
- **Eğitim geri bildirimi:** Etiketsiz kurallarda FP/FN, eski ve yeni sürümün **geliştirme** olaylarındaki eşleşme farkından
  üretilir (K-37'deki yöntem); farkı olmayan çiftler yalnız "amaç" biçiminde kullanılır.

**K-45 eki (16.12.2026):** v2 "kodlama" alt grubundaki 17 olayın 12'si program adı değiştirmedir (ATT&CK T1036.003), 5'i komut
gizlemedir (T1027.010). Olaylar değişmez; iki parça ayrı raporlanır. Sonuçlar görüldükten sonra yapılan bir ayrımdır.

## K-51 — Yeni olay kategorileri (16.12.2026)

Dayanak: danışman değerlendirmesi, madde 2 (Registry, Network Connection, File Event, Service Creation). Kullanıcı danışmanın
önerisinin uygulanmasını istedi. Olayların içeriği görülmeden yazıldı; yalnız dosya adları ve boyutları görülmüştü.

**Karar:**
1. **Geliştirme, doğrulama ve test verisi:** splunk/attack_data, commit `1ab5319331778dda9070637eb5221225dfec853b`. Adında sysmon ya da
   system geçen, Linux olmayan Windows günlüklerinden **50 MB'ı geçmeyenlerin tamamı** (495 dosya, 3,07 GB; toplam 530 dosya, 7,98 GB).
   Eşik yalnız boyuta bakar. Dosyalar sha256 ile doğrulanır, ham hâlleri saklanmaz.
2. **Dış test:** OTRF (K-48) aynı kategorilerde yalnız dış test olarak kullanılır; kural seçiminde ve geliştirmede kullanılmaz.
3. **Olaylar:** Sysmon 12/13/14 (Registry), 3 (Network Connection), 11 (File Event); System 7045 (Service Creation).
4. **Kural seçimi:** SigmaHQ'nun ilgili kategorilerinden, önceden belirlenen ölçütlerle: (a) pySigma ile çalışır, (b) tek olayla karar
   verilir, (c) davranış kuralın açıklamasından kuraldan bağımsız tanımlanabilir, (d) en az 3 farklı kaynak klasöründe aday hedef
   vardır; böylece üç bölüme dağılabilir. Kategori başına 2–3 kural. Uygun kural yoksa kategori "yetersiz veri" diye raporlanır.
5. Aday kural listesi, etiketleme ve koşulardan önce kullanıcıya gösterilir.

**Sınır:** 50 MB üstündeki 35 dosya dışarıda kaldığı için en gürültülü kayıtlar eksiktir; yanlış alarm oranı olduğundan düşük çıkabilir.
**Reddedilen:** Hedef içerdiği bilinen dosyaları seçmek (seçim yanlılığı); OTRF'yi geliştirmede kullanmak (dış test kalmazdı).

**K-51 eki (16.12.2026; olaylar ve hazır kural eşleşmeleri görüldükten sonra, etiketleme ve model koşusundan önce yazıldı):**
- **Veri:** 495 dosyanın tamamı sha256 doğrulamasıyla okundu. Olay ayrıştırılamayan 12 dosya Windows günlüğü değil (ESXi, Cisco).
  Tekil olay: Registry 40.764, Network 16.653, File 35.818, Service 80 (`sonuclar_loglar/yeni_kategori_kural_tarama.txt`).
- **Ölçüt (d) sıkılaştırıldı:** Klasör sayısı yanıltıcı. Laboratuvarın kendi olayları (`C:\Users\Public\splunkd.exe`, `sandcat.exe`)
  onlarca klasörde tekrar ediyor. Yerine **bağımsız küme** sayılır: aynı sadeleştirilmiş davranışı paylaşan klasörler tek kümedir; en az 3
  küme gerekir. Bölümler de bu kümelere göre ayrılır; aynı davranış iki bölüme düşmez (`yeni_kategori_cesitlilik.txt`).
- **Aday kurallar** (küme sayısı hazır kuralın eşleşmelerinden, etiket değildir):
  Registry: `registry_set_asep_reg_keys_modification_currentversion` (6), `..._currentversion_nt` (6),
  `registry_set_pua_sysinternals_renamed_execution_via_eula` (4).
  Network: `net_connection_win_susp_initiated_uncommon_or_suspicious_locations` (12), `net_connection_win_wscript_cscript_outbound_connection` (3).
  File: `file_event_win_startup_folder_file_write` (11), `file_event_win_susp_public_folder_extension` (6), `file_event_win_creation_system_file` (4).
  Service: `win_system_susp_service_installation_folder` (3; kuraldan bağımsız bakışta kullanıcının yazabildiği klasörden kurulan
  hizmetler 8 kaynak klasöründe var).
- **Elenenler:** yalnız iz/bilgi amaçlı kurallar (`csharp_compile_artefact`, `new_application_appcompat`); eşleşmeleri test aracı
  kurulumundan gelenler (`powershell_drop_powershell`, `powershell_module_creation`, `powershell_drop_binary_or_script`, `hktl_powerup_dllhijacking`,
  `office_macro_files_created`, `powershell_exploit_scripts`); seçilenle aynı davranışı ölçenler (`susp_startup_folder_persistence`, `shell_write_susp_directory`,
  `sysinternals_execution_via_eula` ve `susp` türevi, `renamed_sysinternals_eula_accepted`); Registry'de 3–4 kümeli diğerleri kategori
  başına en çok 3 kural sınırı nedeniyle.
- **Service Creation tek kuralla kalır;** 3 küme koşulunu sağlayan ikinci kural yok. Bu, sonuçlarda sınırlılık olarak yazılır.
- **Seçim yanlılığı:** Adaylar hazır kuralın eşleştiği olaylardan bulundu; hiç eşleşmeyen kurallar görünmez. Etiketler yine kuralın eşleşmesine
  bakılmadan, davranış tanımından verilir. Kümeler az olduğu için kategori sonuçları betimsel verilir.
- **LoRA modelleri** yalnız Process Creation ile eğitildi; bu kategorilerdeki sonuçları "eğitimde görülmemiş kategori" olarak raporlanır.

**K-51 ikinci eki (16.12.2026; hoca denetimi 3. tur; 50 MB üstü dosyalar okunmadan, etiketleme ve model koşusundan önce yazıldı):**
- **50 MB eşiği kaldırıldı.** Dışarıda kalan 35 dosya baytların yaklaşık %60'ıydı (4,91 GB) ve 24 klasör tamamen dışarıdaydı; çoğu gerçek zararlı
  yazılım kaydı (Trickbot, Qakbot, IcedID, REvil). Bunlar akışla okunur (`splunk_al_buyuk.py`; 14 dosyada ilk betikle birebir aynı).
- **Bölme klasör düzeyindedir, sonuçtan bağımsızdır.** Eski bölme olay düzeyindeydi ve 68 klasörde karışıktı. Kural: klasörün süreç
  deneyinde tek olayı bile geliştirmedeyse klasör geliştirme; değilse ve doğrulama olayı varsa doğrulama; değilse ve test olayı varsa test.
  Eski bölümü olmayan klasörler `sha1(klasör) mod 10` ile ayrılır: 0–3 geliştirme, 4–5 doğrulama, 6–9 test.
- **Tekrar eden davranış:** Sadeleştirilmiş aynı davranış geliştirmede varsa doğrulama ve testten, doğrulamada varsa testten çıkarılır. Bu kural
  hedef ve kapsam dışı olaylara aynı biçimde uygulanır. Klasör zinciriyle kurulan "bağımsız küme" ölçütü bırakıldı; bütün olaylara
  uygulanınca klasörler tek kümede birleşiyordu.
- **Destek, hazır kuralla değil kuraldan bağımsız davranış tanımıyla sayılır.** Tanımlar (aday hedef; kesin etiket etiketlemede verilir):
  R1 Run/RunOnce/RunOnceEx/RunServices/Policies\Explorer\Run anahtarına program ya da komut yazma. R2 oturum açma ve başlatma kancası: Winlogon
  Shell/Userinit/Notify, Image File Execution Options Debugger, SilentProcessExit MonitorProcess, AppInit_DLLs. R3 Sysinternals EulaAccepted değerini,
  aracın bilinen dosya adını taşımayan programın yazması. N1 kullanıcının yazabildiği klasördeki programın dışarı bağlantı başlatması.
  N2 wscript/cscript'in dışarı bağlantı başlatması. F1 Startup klasörüne dosya yazma (desktop.ini hariç). F2 `C:\Users\Public` altına çalıştırılabilir
  ya da betik dosyası yazma. F3 sistem programının adını taşıyan .exe dosyasını sistem klasörleri dışına yazma. S1 kullanıcının yazabildiği klasörden
  hizmet ya da sürücü kurma. S2 komut yorumlayıcısı ya da betik çalıştıran hizmet kurma.
- **Kabul ölçütü:** Tekrarlar çıkarıldıktan sonra testte en az 3 farklı hedef davranış, en az 2 klasörden; geliştirmede en az 2 hedef davranış.
  Sağlamayan davranış "keşif" sayılır, ana sonuca girmez. Kategoride yalnız bir davranış kalırsa "deneme" denir, "kapsandı" denmez.
- **Service Creation:** `service_install_uncommon` ve `service_install_susp` yeniden değerlendirilir; S1 ve S2 bu amaçla ayrı sayılır.

**K-51 üçüncü eki (16.12.2026; 530 dosyanın tamamı okunduktan sonra; tanımlar ve kabul ölçütü ikinci ekteki gibi, değiştirilmedi):**
- **Kabul ölçütünü sağlayan 5 davranış** (geliştirme / doğrulama / test davranışı; testte klasör; testte farklı ad):
  R1 Run anahtarları 12/7/6; 5; 5 → `registry_set_asep_reg_keys_modification_currentversion`.
  N1 yazılabilir klasörden ağ bağlantısı 40/32/32; 11; 16 → `net_connection_win_susp_initiated_uncommon_or_suspicious_locations`.
  F1 Startup klasörü 13/8/8; 4; 7 → `file_event_win_startup_folder_file_write`.
  F3 sistem programı adı taklidi 11/6/6; 2; 4 → `file_event_win_creation_system_file`.
  S1 yazılabilir klasörden hizmet 23/0/4; 3; 4 → `win_system_susp_service_installation_folder`.
- **Keşif (ana sonuca girmez):** R2, R3, N2, F2, S2. Testte hepsi tek klasörden geliyor.
- **Önceden konan kurala göre** Registry, Network ve Service tek davranışla "deneme"dir; yalnız File iki davranışlıdır. "Kategori kapsandı" denmez.
- **Uyarılar:** Sayılar aday hedeftir, etiket değildir. R1 ve F1 testinde olağan kurulum olayları var (Java, Discord, EC2Launch); etiketlemede kapsam
  dışı kalırlarsa destek düşer ve ölçüt yeniden uygulanır. N1'de aynı program farklı portlarla birden çok davranış sayılır. S1'de doğrulama hedefi
  yok; tur ve aday seçimi doğrulamaya dayandığı için S1'in seçim yöntemi etiketlemeden önce ayrıca yazılacak.

**K-49 ikinci eki (17.12.2026; Phi 250/492'deyken, sonuçlar analiz edilmeden):** Koşu 17.12 04:24'te durdu. Neden: llama-server istem önbelleğini
bellekte biriktirdi, Windows sanal belleği tükendi (olay 2004), CUDA belleği bitti ve istek 10 dakikada zaman aşımına uğradı. K-34'teki
yeniden deneme `TimeoutError`'u kapsamıyordu. **Karar:** (1) `TimeoutError` da K-34'e göre aynı tohumla yeniden denenir; (2) her 60 istekte model
bellekten boşaltılır; (3) koşu çökerse 2 dakika sonra kaldığı yerden sürer, ilerlemeden iki kez üst üste çökerse durur. İstem, tohum, örnekleme
ve ölçüm değişmedi. **Sınır:** Llama-LoRA ve Phi-LoRA ile Phi'nin ilk 250 kaydı boşaltma olmadan üretildi. Önbellek durumu küçük sayısal
farklara yol açabilir; bu, tek koşu içinde de istekten isteğe değişiyordu. Eski kod: `kodlar/hat/model_onceki_20261217.py`.
**Reddedilen:** takılan isteği geçersiz çıktı saymak (K-34); Ollama'nın genel ayarlarını değiştirmek.

**K-47 eki (17.12.2026; yerel sonuçların F1 değerleri analiz edilmeden, yalnız kayıt ve geçerlilik sayıları görülmüşken yazıldı):** Kullanıcı
koşuların Colab'da yapılmasını yineledi. K-49'daki yerele geçiş bu kararla biter. (1) 2. grubun beş modeli de Colab T4'te baştan koşulur; ana sonuç
Colab koşusudur. (2) Yerelde biten Llama-LoRA ve Phi-LoRA 2. grup koşuları (492 + 492) ortam eşitliği kontrolü olur; ayrı eşitlik koşusu
(306 deneme) yapılmaz. Ölçü aynı: koşul başına makro-F1 farkı ve kural düzeyinde %95 GA. Fark ne çıkarsa çıksın raporlanır. (3) Yerelde yarım kalan Phi
koşusu kullanılmaz ama saklanır. (4) K-50'nin 18 doğal hata görevi (3b) beş modelde aynı oturumda koşulur (108 deneme/model).
**Reddedilen:** LoRA modellerini yerelden, tabanları Colab'dan raporlamak (karşılaştırmanın iki tarafı farklı ortamda olurdu).

**K-47 uygulama notu (17.12.2026):** Colab koşusu 12:20 dolayında başladı (Tesla T4, Ollama 0.40.22; dört modelin özetleri yereldekiyle aynı). İlk sırada
Llama, Llama-LoRA, Gemma ve Phi'nin 2. ve 3b koşuları var. Phi-LoRA'nın GGUF dosyası Drive'da bulunmadı; dosya yüklenince defterdeki ek hücre özetini
denetleyip kurar ve koşular sürer. Yerel koşu Colab'ın ilk kaydından sonra, 12:24 dolayında durduruldu; Phi'nin 290 yerel kaydı saklanır, kullanılmaz.
