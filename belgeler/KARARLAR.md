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

**K-47 ikinci eki (17.12.2026; F1 sonuçları analiz edilmeden yazıldı):** Colab'ın ücretsiz GPU kotası 16:10 dolayında doldu; Llama ekranda 419/492'deydi,
öteki modeller başlamamıştı. **Karar:** Koşular kullanıcının isteğiyle Kaggle'da (T4 x2) sürer. (1) Ekran kartı türü, Ollama sürümü, model özetleri, istem, tohum
ve ölçüm kodu aynıdır; defter bunları denetler. (2) Her karta ayrı Ollama sunucusu ve aynı anda tek iş düşer; bir model iki karta bölünmez. (3) Llama'nın Colab kayıtları
Kaggle'a taşınır ve kaldığı yerden sürer; taşınamazsa Llama Kaggle'da baştan koşulur ve Colab kayıtları kontrol için saklanır. (4) Yerel LoRA
koşuları ortam eşitliği kontrolü olarak kalır. Dağıtıcı (`kodlar/colab/kosu_kaggle.py`) Linux'ta sahte modelle denendi; gerçek modelle Kaggle'da henüz denenmedi.
**Reddedilen:** ikinci Google hesabıyla Colab (kota kuralını aşmak olur); kalan modelleri yerelde koşmak (kullanıcı istemiyor); ücretli GPU (şimdilik).

**K-47 ikinci ekinin uygulama notu (17.12.2026):** Drive'dan alınan Llama kaydı 418 benzersiz deneme içeriyor (70 görev, hepsi `llama3.1:8b`; ekrandaki 419. kopyalanmamış).
Gömülü kayıtla sahte modelde sürdürme 492 benzersiz denemeye tamamlandı. Kaggle defteri 1 MB ile sınırladığı için paket gizli `sigma-kosu-paketi` veri kümesindedir.
İlk başlatmayı Kaggle "hesap çok yeni" diyerek reddetti; daha sonra yeniden denenecek. Kaggle'da henüz hiçbir deneme koşulmadı.

**K-47 ikinci ekinin uygulama notu 2 (17.12.2026):** Kaggle koşusu başladı (gizli defter `notebook4c426e6959`, sürüm 2, T4 x2). Sürüm 1, `zstd`
kurulamadığı için hiçbir deneme koşmadan durdu; kurulum hücresine `apt-get update` eklendi, deney kodu ve paket değişmedi. Beş modelin özetleri tuttu.
Llama 418 kayıttan sürdürüldü (ilk yeni kayıt 419/492), Gemma ikinci kartta sıfırdan başladı. LoRA modelleri de aynı oturumun sırasında.

**K-49 eki 2 (17.12.2026; kullanıcı kararı):** Kullanıcı etiketlerin gerekli kontrollerini yaptığını ve verinin onaylanmış sayılmasını bildirdi. Çalışma bu
etiketlerle, beklemeden sürer. Bu, yazar onayıdır; iki bağımsız değerlendiricinin doldurduğu dosyalar projeye gelene kadar "bağımsız çift etiketleme
yapıldı" yazılmaz ve uyum katsayısı verilmez. Dosyalar gelince K-49'daki yeniden koşma kuralı aynen geçerlidir.

## K-52 — Güçlü referans model: Claude Opus 5.5 (17.12.2026)
**Dayanak:** Değerlendirme.pdf madde 6: en az bir güçlü referans model; ince ayar gerekmez, sıfırdan üretim ve onarımda referans vermesi yeter; kapalı
kaynaklı model olabilir. Kullanıcı seçimi bıraktı ve Claude'u istedi. **Bu karar referans modelden hiçbir çıktı alınmadan yazıldı.**
**Karar:**
- Model `claude-opus-5-5`, varsayılan ayarlar. İstemler, sözdizimi denetimi, tur sayısı, aday seçimi ve puanlama yerel modellerle aynıdır.
- Kapsam: üç test grubu ve sıfırdan üretim; 353 deneme × 3 tekrar = 1.059 (1. grup ve üretim 153, 2. grup 164, 3b 36). Kota yetmezse tekrar 1 bütünüyle
  bitirilir, sonra 2 ve 3; kaç tekrar koşulduğu sonuca bakılmadan, kotaya göre belirlenir ve raporda yazılır.
- Her istek boş klasörde yeni, belleksiz bir çağrıdır: araç, proje dosyası, önceki konuşma yok (`kodlar/hat/model_claude.py`). Projeyi yürüten ajan
  görevleri kendisi çözmez; etiketleri ve doğru kuralları gördüğü için sonucu geçersiz olurdu.
- Kota ya da bağlantı hatası geçersiz çıktı sayılmaz; koşu durur ve sürdürülür. Modelin reddi ya da bozuk çıktısı geçersiz sayılır.
**Raporda yazılacak sınırlar:** Sıcaklık ve tohum ayarlanamıyor; JSON biçimi yerel modellerde şemayla zorlanıyor, burada yalnız istemle isteniyor; çıktı
uzunluğu sınırı farklı; model kapalı olduğu için sürümü sonradan yeniden üretilemeyebilir. SigmaHQ kuralları herkese açık olduğundan model bunları
eğitimde görmüş olabilir; sonuç "bağımsız başarı" değil, referans noktasıdır. Projenin kodunda ve etiketlemesinde de bir Claude ajanı kullanıldı.
**Reddedilen:** Yürütücü oturumun görevleri çözmesi (cevapları biliyor); yalnız 1. grupta koşmak (hoca üç grup istiyor); sonuca göre model ya da ayar seçmek.

**K-51 dördüncü eki (17.12.2026; kullanıcı 5 kuralı onayladı; etiketleme başlamadan yazıldı. Destek sayımında adayların bir bölümü görülmüştü):**
- **Kullanıcı onayı:** R1, N1, F1, F3 ve S1 çalışmaya eklenir.
- **Etiket davranışa verilir, niyete değil.** Süreç deneyindeki ilke budur (ör. `net user /add` her durumda hedeftir). Bu yüzden olağan bir kurulumun Run
  anahtarına ya da Startup klasörüne yazması da hedeftir. Gerekçe: niyet tek olaydan anlaşılmaz ve değerlendirici de yalnız satırı görür. Sonucu: önceki
  ekte sözü edilen Java, Discord ve EC2Launch olayları hedef kalır; bu, desteği koruyan yöndür ve raporda yazılır.
- **Tanımlar** `kodlar/yeni_kategori/hedef_tanimlari.yml` dosyasında. Destek sayımına göre iki düzeltme: N1'de makinenin kendisine bağlantılar kapsam dışı;
  `ProgramData\Microsoft` bütünüyle değil, yalnız yöneticinin yazabildiği Windows Defender bölümü hariç.
- **S1'in seçimi:** Doğrulamada hedef olmadığı için tur ve aday seçimi S1'de geliştirme bölümündeki F1 ile yapılır (eşitlikte erken tur). Test kullanılmaz.
  Geliştirme örnekleri modele gösterildiğinden seçim iyimser olabilir; S1 sonuçları bu notla ve ayrı verilir.
- **Reddedilen:** kötü niyetli/olağan ayrımıyla etiketlemek; S1 için testten doğrulamaya klasör taşımak (bölme sonuca göre değişmiş olurdu).

**K-51 beşinci eki (17.12.2026; etiketler okunduktan sonra, hiçbir model bu olaylarda koşulmadan):** Olaylar dördüncü ekteki tanımla etiketlendi (`etiketle.py`);
bütün hedefler ve sınırdaki satırlar yürütücü ajan tarafından okundu. İki düzeltme yapıldı: (1) N1'de kaynak ve hedef IP'si aynı olan 13 davranış "başka bir
makine" tanımına uymuyor. Sigma kuralı iki alanı karşılaştıramadığı için kapsam dışı da sayılmadı, ölçüm dışı bırakıldı. (2) S1'de yolu eksik yazılmış 5 sürücü satırı ölçüm dışı.
- **Hedef davranış (geliştirme/doğrulama/test):** R1 12/7/6, N1 36/31/23, F1 13/8/8, F3 11/6/6, S1 21/0/4. Beşi de kabul ölçütünü sağlıyor.
- **Sınır:** Etiketleri yürütücü ajan verdi; bağımsız doğrulanmadı. Kör liste (`veriler/yeni_kategori/bagimsiz/`) iki değerlendiriciye gidecek; o zamana kadar geçicidir.
- **Sayım birimi:** R1'de aynı programın farklı anahtarları, N1'de aynı programın farklı portları ayrı davranıştır; etkin örnek sayısı daha küçüktür.

## K-53 — Gerçek hatalarla eğitim verisi ve ablasyon planı (17.12.2026)

Dayanak: danışman değerlendirmesi, madde 7 (ablasyon), madde 8 (bağımsızlık), bölüm 5 madde 8 ("Gerçek hata örnekleri ekle") ve öncelik 5–6.
Bu setle hiçbir eğitim yapılmadan yazıldı. Görülenler: adayların düzenleme biçimine çevrilme sayıları ve örneklerin kendisi. 2. ve 3b grubu
koşularının F1 sonuçları analiz edilmedi (koşu kütüğünde tek tek satırlar görünüyordu).

**Veri (`veriler/ince_ayar_v2/`, `veri_hazirla_v2.py`):**
1. Ana set ("tam") = eski 1.957 örnek, **aynen** + 642 gerçek hata örneği (580 sürüm çifti, 400 kural zinciri). Eğitim 2.482, doğrulama 117.
   Eski kısım değişmediği için yeni model ile eski Llama-LoRA arasındaki fark, eklenen gerçek örneklere bağlanabilir.
2. Gerçek örnek: istemde geliştiricinin eski kuralı, cevapta onu yeni sürüme çeviren düzenleme listesi. Modelin testte kullandığı 8 işlem kullanılır ve
   liste uygulanınca yeni sürümün eşleşmesini birebir verir. Amaç cümlesi yeni sürümün açıklamasıdır.
3. Geri bildirimli örnek yalnız eski ve yeni sürüm geliştirme olaylarında farklı eşleşiyorsa kurulur (59 eğitim, 3 doğrulama). Bu sayı azdır; sınırlılıktır.
4. Alınmayan çiftler: yalnız ad, harf ya da yazım değişikliği (309), listeye çevrilemeyen yapı (200), geliştiricinin sonradan geri aldığı değişiklik (95),
   boş/`null` değer, 10 düzenlemeden uzun olan. İlk üretimde yazım değişiklikleri ve geri alınanlar sette kalmıştı; örnekler okununca görüldü ve düzeltildi.
5. Bir kural zincirinden en çok 2 çift alınır (önce geliştirmede fark gösteren, sonra en yeni). Amaç, çok düzenlenen kuralların sete hâkim olmamasıdır.
6. Sızıntı: K-50 ekindeki dışlamalara ek olarak, test kurallarının bütün sürümlerine ve görevlerdeki bozuk kurallara metin benzerliği 0,80 ve üstü olan
   zincir çıkarılır (1 zincir). Kalanlarda en yüksek benzerlik 0,71. Bu ölçü yazım benzerliğidir, "anlamsal" diye sunulmaz.

**Ablasyon setleri (`setler.json`; hepsi "tam" setin alt kümesi, ayarlar aynı):** gerçek hatasız (= mevcut Llama-LoRA, yeniden eğitilmez), yalnız üretim (932),
yalnız düzeltme (1.550), geri bildirimsiz (2.202), kontrollü bozmasız (1.558), verinin %50'si (1.241) ve %25'i (620); ayrıca tam sette rank 8 ve 32.
Toplam 9 eğitim, yalnız Llama 3.1 8B. Ayarlar K-40 ile aynı (r=16, alpha=r, 2 epok, lr 2e-4, en iyi nokta eval_loss ile, tohum 20261128). Doğrulama seti de aynı
türlerle süzülür; %50 ve %25'te tam doğrulama kullanılır.

**Değerlendirme (önceden sabit):**
- Her model üretimde ve üç test grubunda (3a ve 3b ayrı), 3 tekrarla, aynı ortamda koşulur. 1. grubun eski ölçümü yereldeydi; taban ve eski LoRA da aynı ortamda koşulur.
- Ana karşılaştırma: tam − eski LoRA. Holm ailesi 1. ve 2. grubun amaç ve geri bildirim koşulları (4 test). 3a ve 3b en çok 7 kuralda olduğundan betimseldir.
- Ablasyon: her set − tam; Holm ailesi her test grubunda ayrı. Birim kuraldır (K-44).
- **2. grup yeni modeller için tam anlamıyla "görülmemiş" değildir:** gerçek örneklerde operatör değişimi (91 çift), alan değişimi (5) ve silme işlemleri var.
  Yapay bozmanın kendisi görülmedi, ama benzer düzeltmeler görüldü. "Görülmeyen türe genelleme" iddiası yalnız eski LoRA için kurulur.
- Kazanç çıkmazsa da raporlanır; sonuca göre örnek, ayar ya da set değiştirilmez.

**Geri bildirim mekanizması (danışmanın 3. katkısı):** Ek ölçüm olarak "geliştirme kapısı" hesaplanır: modelin düzeltmesi, geliştirme olaylarındaki FP+FN
toplamını azaltıyorsa kabul edilir, yoksa başlangıç kuralı kalır. Bütün modellere aynı uygulanır, test kullanılmaz, yeni model koşusu istemez. Önceki 3a
sonuçları bilindiği için bu ölçüm keşifseldir ve ana sonucun yerine geçmez.

**Sınırlar:** Geliştiricinin yeni sürümü kusursuz varsayılamaz; bir kısmı hata onarımı değil kapsam genişletmesidir. Eklenen değerlerin bir bölümü istemden
çıkarılamaz (ör. yeni araç adı). Set boyutları farklı olduğundan ablasyonda adım sayısı da değişir; %50 ve %25 setleri bu etkiyi okumak için vardır. Her ayar bir kez
eğitilir, eğitim tohumu değişkenliği ölçülmez. Eski setteki 26 kural, test kurallarının **tarihî** sürümleriyle en az bir tespit değeri paylaşır (bugünkülerle paylaşmaz);
eski kısım sabit kaldığı için çıkarılmadı, 3b yorumunda belirtilir. İki OTRF olayının metni de eski setin istemlerinde geçiyor.
**Reddedilen:** Eski seti baştan kurmak (gerçek örneğin etkisi ayrılamazdı); bütün uygun çiftleri almak (761; çok düzenlenen kurallar baskın olurdu); gerçek hataları bir
dil modeline yazdırmak (doğal hata olmazdı); ablasyonu Phi'de de koşmak (süre; hoca ablasyon için model şartı koymuyor).

**K-53 eki (17.12.2026; hoca denetimi 4. tur; hiçbir eğitim yapılmadan yazıldı). Yukarıyla çelişen yerde bu ek geçerlidir:**
- **Düzeltme, boyut etkisi:** Madde 1'deki "fark, eklenen gerçek örneklere bağlanabilir" ifadesi yanlıştı; yeni set daha büyüktür. `v1_boyu` seti eklendi: "tam" setten tür
  içinde tabakalı 1.862 örnek (eski eğitim seti 1.863). Gerçek örneklerin etkisi önce `v1_boyu` − eski LoRA farkından okunur; `tam` − `v1_boyu` boyut etkisidir.
- **"Değişiklik gerekmez" örnekleri:** Gerçek örneklerde hiç yoktu. Zincirin sonradan değişmemiş son sürümünden 49 eğitim ve 2 doğrulama örneği eklendi; onarım
  örneklerindeki pay eski setle aynı (%7,3). Gerekçe: 3a'da eski LoRA'nın zaten iyi olan kuralları bozabilmesi. **Kötüleştirilen kural oranı** da raporlanır.
- **"Yalnız üretim"** setinden 61 `uretim_dongu` örneği çıkarıldı; bunlar bozuk kural ve geri bildirim içerir.
- **Güncel sayılar:** tam 2.531 + 119 doğrulama (1.957 eski + 693 yeni). Yalnız üretim 871, yalnız düzeltme 1.599, geri bildirimsiz 2.251, kontrollü bozmasız 1.607,
  v1 boyu 1.862, %50 1.265, %25 632. Rank 8 ve 32 ile birlikte **10 eğitim**.
- **Adlandırma:** Bu örnekler raporda "geliştirici düzeltmesinden türetilen örnek" diye geçer; hepsi kanıtlanmış hata değildir. 580 çiftin 518'inde iki sürüm
  geliştirme olaylarımızda aynı eşleşiyor. Eğitim örneklerinin yaklaşık yarısında eklenen en az bir değer istemde yok (betik 357/619, denetçi 298/619; metin araması
  farklı). Yapay bozmada bu 332/863. Model bu değerleri istemden çıkaramaz; ezberleme ya da uydurma riski sınırlılık olarak yazılır.
- **Holm aileleri:** (a) ana aile 8 test: {v1_boyu, tam} − eski LoRA × {1., 2. grup} × {amaç, geri bildirim}. (b) ablasyon: 1. ve 2. grup için ayrı birer aile,
  8 set/ayar (yalnız üretim, yalnız düzeltme, geri bildirimsiz, bozmasız, %50, %25, r8, r32) − tam × 2 koşul = 16 test. Üretim, 3a ve 3b betimseldir.
- **Sıra:** v1_boyu, tam, geri bildirimsiz, bozmasız, yalnız düzeltme, yalnız üretim, %50, %25, r8, r32. Süre yetmezse sondan kısılır; sonuca göre sıra değişmez.
- **Süre (kaba tahmin):** 10 eğitim + 11 modelin ölçümü kart başına toplam 50–80 saat; iki kartla 25–40 oturum saati. Haftalık sınır 30 saat olduğundan 1–2 haftaya yayılır.
- **Geri bildirim mekanizması:** Geliştirme kapısı yalnız zararı önler, 3. katkıyı tek başına karşılamaz. Birden çok turlu onarım döngüsü (kalan FP/FN'yi yeniden
  gösterme; tur seçimi geliştirme/doğrulama ile) "tam" modelde denenecek; ayrıntısı koşudan önce ayrı ekte sabitlenir.
- **Güç:** 3a ve 3b birlikte iyileşmenin görülebileceği 8 kural verir. "Gerçek hataya genelleme" sonucu betimsel kalır.

## K-54 — Aynı ailede model büyüklüğü: Gemma 3 1B, 4B, 12B (17.12.2026)

Dayanak: danışman değerlendirmesi, madde 6 ("Aynı model ailesinde farklı büyüklükler karşılaştırıldı mı?", "parametre büyüklüklerinin etkisi nasıl ayrıştırıldı?").
Bu modellerden 1B ve 12B hiç koşulmadan yazıldı. 4B'nin 1. grup ve üretim sonuçları biliniyor; 2. grup koşusu sürüyor.
- **Modeller:** Ollama `gemma3:1b`, `gemma3:4b`, `gemma3:12b` (hepsi q4_K_M; 12B toplam 8,2 GB, T4'e sığması beklenir). Manifest özetleri (sha256 başı): 1B `97558784bdc9`, 4B
  `68ceab7e468a`, 12B `b92b218582c5`. İnce ayar yok, istem ve ayarlar aynı.
- **Görevler:** Üretim, 1., 2., 3a ve 3b; 3 tekrar. Üç model de Kaggle'da koşulur (4B'nin eski 1. grup ölçümü yereldeydi).
- **Analiz:** 4B − 1B ve 12B − 4B; kural düzeyi, K-44. Holm ailesi: 2 fark × {1., 2. grup} × {amaç, geri bildirim} = 8 test. Üretim, 3a ve 3b betimseldir.
- **Sıra:** K-53 eğitimleri ve ölçümlerinden sonra; süre yetmezse eğitimler önceliklidir.
- **Sınır:** 1B metin modelidir, 4B ve 12B görüntü de okur; eğitim token sayıları da farklıdır. Yani aile içinde bile yalnız parametre sayısı değişmez. Sonuç tek ailenindir.
**Reddedilen:** Llama 3.2 3B ile 3.1 8B (farklı sürüm kuşağı); Llama 3.1 70B (T4'e sığmaz); Gemma 3 27B (tek T4'e sığmaz); büyüklük başına LoRA eğitimi (süre).
Model seçiminin literatür gerekçesi: `belgeler/Model_Secimi.md`.

**K-53 ikinci eki (17.12.2026; 4 adımlık hat denemesinden sonra, asıl eğitimlerden önce yazıldı):**
- **Deneme:** Kaggle'da iki kartta kurulum, maske kontrolü, eğitim, kontrol noktası ve adaptör kaydı hatasız geçti (303 sn). Deneme modeli kullanılmaz.
- **Eski set de yeniden eğitilir:** Kaggle'daki Unsloth sürümü 2026.12.10; eski LoRA Kasım sürümleriyle Colab'da eğitilmişti. Sürüm farkı sonuca karışmasın diye `gercek_yok` seti
  (eski 1.863 örnek) aynı ortamda yeniden eğitilir. K-53 ekindeki ana ailede "eski LoRA" yerine **bu model** kullanılır. Kasım modeli ayrıca koşulur; aradaki fark
  eğitim tekrarının değişkenliği için betimsel bir ölçüdür. Toplam 11 eğitim; sıranın başına eklendi.
- **Uzun örnek:** 4.096 token'ı aşan örnekler eski eğitimdeki kuralla alınmaz ("tam" sette 15, `v1_boyu` setinde 13; doğrulamada 0).
- **Süre:** Denemede adım başına yaklaşık 15 sn. 11 eğitimin toplamı iki kartta yaklaşık 10–11 saat; oturum sınırında kalırsa kontrol noktasından sürer.
- **Başlama zamanı:** Ölçüm koşusu sürerken başlatıldı; Kaggle iki oturuma izin veriyor ve ikisi ayrı kartlar kullanıyor. Eğitim ayarı ölçüm sonucuna bağlı değil.

**K-46, K-47 ve K-50 uygulama notu (18.12.2026; analiz bu kararlara göre yapıldı, yeni yöntem eklenmedi):**
- Kaynak: Kaggle ölçüm koşusu (`notebook4c426e6959` sürüm 2, 21.099 sn). İndirilen çıktı `veriler/kaggle_indirilen/kaggle_olcum_notebook4c426e6959_v2.zip`
  (sha256 `8d4418b48cbb…`), açılmış hâli `sonuclar_loglar/kaggle_olcum_20261218/`. Denetim D-16.
- Analiz betiği `kodlar/analiz/istatistik_grup2_3b.py`, çıktı `sonuclar_loglar/istatistik_grup2_3b.txt`. Birincil sonuç K-44'teki A varsayımı; B ve G ek.
- Ana Holm ailesi K-46 madde 6'daki gibi 2. grubun LoRA − taban testleri (4 test). K-44'ün a, b ve d aileleri 2. grup için **ek** olarak, kendi içlerinde
  Holm ile verildi; ana iddia bunlara dayanmaz.
- Tür tablosunda "ölçülebilir" görev, K-46 ekindeki gibi test F1'i bozmayla **düşen** görevdir (80/82). Betiğin ilk sürümü "değişen" görevi saymıştı
  (81); sonuçlar yorumlanmadan önceden yazılan tanıma döndürüldü.
- Onarım kazancı için ayrıca test yapılmadı; kural düzeyinde %95 bootstrap GA betimsel verildi. 3b'nin bütün karşılaştırmaları betimseldir (K-50 eki).

**K-53 uygulama notu (18.12.2026; eğitilen modellerin hiçbiri ölçülmeden yazıldı):** 11 eğitimin hepsi Kaggle'da hatasız bitti (gizli defter
`notebook13bc8a432c` sürüm 1, T4 x2, 39.938 sn; paket özeti `d12c62a98243`; Unsloth 2026.12.10). Kaynak: Kaggle kütüğü (doğrulama sayıları `setler.json`); adaptörler Kaggle çıktısında.

| Set | Eğitim örneği (atılan, >4.096 token) | Doğrulama örneği | Süre | En iyi eval_loss |
|---|---|---|---|---|
| gercek_yok | 1.863 (15) | 94 | 118 dk | 0,3456 |
| v1_boyu | 1.862 (13) | 119 | 133 dk | 0,3318 |
| tam | 2.531 (15) | 119 | 156 dk | 0,3108 |
| geri_bildirimsiz | 2.251 (11) | 105 | 142 dk | 0,3569 |
| bozmasiz | 1.607 (7) | 71 | 85 dk | 0,4287 |
| yalniz_duzeltme | 1.599 (4) | 72 | 115 dk | 0,1124 |
| yalniz_uretim | 871 (7) | 43 | 41 dk | 0,5394 |
| veri_50 | 1.265 (10) | 119 | 90 dk | 0,3354 |
| veri_25 | 632 (5) | 119 | 40 dk | 0,3758 |
| tam_r8 | 2.531 (15) | 119 | 154 dk | 0,3137 |
| tam_r32 | 2.531 (15) | 119 | 182 dk | 0,3062 |

- eval_loss değerleri setler arasında karşılaştırılmaz: her setin doğrulama kümesi kendi görev karışımından gelir (ör. `yalniz_duzeltme` yalnız düzeltme
  örnekleriyle doğrulanır). Modellerin karşılaştırması K-53'teki test ölçümüyle yapılır.
- `gercek_yok` 1.863 örnekle eğitildi; `v1_boyu` 1.862. Aradaki 1 örneklik fark ve 94/119 doğrulama farkı setlerin K-53'teki tanımından gelir.
- **Henüz yapılmadı (D-17'ye kadar açık):** adaptörlerin indirilip özetlerinin kaydı, kontrol noktası seçiminin ve maske kontrolünün bağımsız denetimi,
  ölçüm defterinin yazılması ve "tam" için çok turlu onarım döngüsü eki.

**K-53 üçüncü eki: eğitilen modellerin ölçümü (18.12.2026; hiçbir model ölçülmeden yazıldı):**
1. **Modeller:** 11 adaptör, K-40'taki yolla (Unsloth `save_pretrained_gguf`, q4_k_m) birleştirilip GGUF yapılır; Ollama'ya `llama3.1-sigma` ile aynı
   şablon dosyasıyla `llama3.1-k53-<set>` adıyla eklenir. Dönüşüm eğitimdeki Unsloth sürümleriyle yapılır (eğitim çıktısındaki `paketler.txt`).
   GGUF özeti `olcum/donusum/<set>.json` dosyasına yazılır.
2. **Kod ve veri:** 2. grup ve 3b koşusundaki paket aynen (`sigma_kosu_kaggle_paketi.bin`, sha256 `1a01765aa06e…`); Ollama 0.40.22, Tesla T4, aynı tohumlar.
3. **Ölçüm:** her model üç grupta: 1. grup (459 deneme: 45 bozma ve 6 gerçek hata görevi × 2 koşul, 17 kural × 3 üretim koşulu, 3 tekrar), 2. grup (492), 3b (108).
4. **Analiz:** K-53 ekindeki aileler ve sıra; ana aile `gercek_yok` (aynı ortamda yeniden eğitilen eski veri) karşısında. Ölçütler K-44 (A birincil, B ve G ek).
   Kasım'daki LoRA ile yeni modeller arasındaki karşılaştırma betimseldir (farklı eğitim ortamı ve 1. grupta farklı koşu ortamı).
5. **Kısa deneme:** önce `gercek_yok` ile görev türü başına 1 iş (`--sinir 1`); dönüşüm ve hat doğrulanır, sonuçları kullanılmaz.
6. "Tam" için çok turlu onarım döngüsü bu ölçüme dahil değildir; ayrı ekle tanımlanacak.
**Reddedilen:** Ollama'da `ADAPTER` satırıyla taban üzerine uygulamak (K-40'taki gerekçe); 1. grubu yerelde koşmak (kullanıcı yerelde koşu istemiyor; ortam farkı karışırdı).

**K-53 dördüncü eki (18.12.2026; hoca denetimi 6. tur; hiçbir K-53 modeli ölçülmeden yazıldı):**
- **Birincil test:** `v1_boyu` − `gercek_yok` (gerçek örneklerin etkisi, boyut sabit). Ana Holm ailesi değişmez: {v1_boyu, tam} − gercek_yok × {1., 2. grup} × {amaç, geri bildirim} = 8 test.
  `tam` − `v1_boyu` (boyut etkisi) betimseldir, Holm ailesine girmez.
- **1. grubun kapsamı:** `istatistik_K44.txt` ile aynı görev kümesi ve aynı betik mantığı (459 deneme kaydından); 3a ayrıca betimsel raporlanır.
- **Kötüleştirilen kural oranı:** kural düzeyinde (tekrar ve görev ortalaması, ölçüt A) düzeltilmiş F1'i başlangıç F1'inden küçük olan kural sayısı / kural sayısı; her grup ve koşul için ayrı, betimsel.
- **Taban ve Kasım LoRA:** K-53'teki "aynı ortamda koşulur" sözü için `llama3.1:8b` ve `llama3.1-sigma` 1. grupta (459'ar deneme) sıranın **sonunda** koşulur;
  2. grup ve 3b'de bu ortamda zaten ölçüldüler (D-16). Ollama özetleri 2. grup kaydıyla aynı olmalı (`olcum_k53_kaggle.py` denetler). Süre yetmezse önce bunlar kısılır.
- **Gerçek hata sorusu (öncelik 5):** onaylayıcı testler sentetik gruplardadır; gerçek hataya aktarım (3a + 3b, 8 kural) betimsel kalır ve raporda böyle yazılır.
- **Dönüşüm kaydı:** `donusum/<set>_<zaman>.json` her oturumda ayrı tutulur (adaptör dosya özetleri ve llama.cpp sürümü dahil); ölçüm denetimi bir modelin bütün kayıtlarında GGUF özetinin aynı kaldığını sayar.
- **Süre (kaba):** model başına ~2,5 saat kart süresi, iki kartla 15–20 oturum saati, 2–3 oturum. Deneme `gercek_yok` ve `v1_boyu` ile (iki kart birlikte), görev başına 1 iş.

## K-55 — Kapanış kapsamı (19.12.2026)

Dayanak: kullanıcının isteği ("eldeki sonuçlarla sonuçlandır"). K-53 sonuçları henüz indirilmeden ve görülmeden yazıldı.
- **Bırakılan koşular:** K-54 (Gemma 1B/12B boyut deneyi) ve K-51 yeni kategorilerde model koşusu yapılmaz; tezde gelecek çalışma ve sınırlılık olarak yazılır.
  Gerekçe: süre; ikisi de hocanın öncelik listesinde değil (boyut ayrıştırması teknik tabloda madde 9, model ailesi karşılaştırması `Model_Secimi.md` ile yanıtlandı).
- **K-53 ablasyonu:** 2. Kaggle oturumunun (11,3 saat) sonunda tamamlanan setler raporlanır; tamamlanmayanlar için sonuç verilmez. Ana Holm ailesi (K-53 dördüncü eki) değişmez.
- **Reddedilen:** Ablasyonu birkaç sete indirip sırayı değiştirmek (sıra K-53 ekinde sonuçtan önce sabitlendi).

**K-55 düzeltmesi (19.12.2026, aynı gün; kullanıcı: "gelecek çalışma olarak çok şey bırakamayız"). K-53 ve K-54 sonuçları görülmeden yazıldı:**
- K-55'teki "bırakılan koşular" maddesi geri alındı. **K-54 koşulur:** Gemma 3 1B ve 12B üç test grubunda, 4B yalnız 1. grupta (4B'nin 2. grup ve 3b ölçümü Kaggle'da var, D-16).
  Analiz K-54'teki gibi (4B − 1B, 12B − 4B; 8 testlik Holm ailesi; 3b betimsel). Üretim ayrıca koşulmaz; 1. grup kayıtları üretim görevlerini de içerir.
- Uygulama: `olcum_k53_kaggle.py --takim k54` (aynı paket, aynı deney.py ve Ollama 0.40.22); defter `colab/sigma_olcum_k54_gemma_kaggle.ipynb`.
  Çekilen modelin Ollama özeti K-54'teki özetle başlamıyorsa model koşulmaz.
- K-51 yeni kategoriler ve OTRF model koşuları için hazırlık durumu ayrıca incelenir; koşulamayanlar gerekçesiyle yazılır.

## K-56 — Yeni kategorilerde model koşusu (19.12.2026; görevler kurulmadan ve hiçbir model çıktısı görülmeden yazıldı)

Dayanak: danışman değerlendirmesi madde 2 ve K-51. Kullanıcı (19.12): "gelecek çalışması olarak çok fazla şey bırakamayız". K-51'de olaylar
etiketlendi ama `deney.py` yalnız süreç oluşturma olaylarını okuyordu; model koşusu yapılmamıştı.

**Karar:**
1. **Kurallar:** K-51 ek 4 kabul ölçütünü sağlayan beş kural: R1 `registry_set_asep_reg_keys_modification_currentversion`, N1
   `net_connection_win_susp_initiated_uncommon_or_suspicious_locations`, F1 `file_event_win_startup_folder_file_write`, F3
   `file_event_win_creation_system_file`, S1 `win_system_susp_service_installation_folder`.
2. **Kod:** `kodlar/yeni_kategori/deney_kategori.py`, `deney.py`'den betikle türetildi (`deney.py` değişmedi). Görevler, koşullar (düzeltme: amaç,
   geri bildirim; üretim: açıklama, örnekli, döngü), en fazla 3 tur, tohum formülü, aday seçimi (doğrulama F1'i) ve ölçütler aynı.
   Değişenler yalnız veri ve istem: olaylar `veriler/yeni_kategori/olaylar.json.gz`; istemde kategori adı, logsource ve alan listesi kurala göre;
   örnek olaylarda gösterilen alanlar kategoriye göre sabit (kurala göre seçilmez). Amaçlar `amaclar_kategori.yml`: `hedef_tanimlari.yml`'nin
   İngilizce özeti (K-05). Üretimdeki "benzer kapsam dışı" örnekler, süreç deneyindeki "aynı program adı" yerine etiketlemenin yakın kapsam dışı
   olaylarıdır; yetmezse kuralın logsource'una giren rastgele kapsam dışı olaylar.
3. **Ölçüm evreni:** 80.703 tekil olayın tamamı. Hedef: olayın hedef listesi; ölçüm dışı (K-51 ek 4) sayılmaz; kalan her olay kapsam dışı.
   **logsource eşlemesi:** Bir kuralın eşleşmesi, logsource'unun baktığı olay kimlikleriyle sınırlanır (registry_set → 13, registry_add → 12
   CreateKey, registry_delete → 12 Delete*, registry_event → 12/13/14, network_connection → 3, file_event → 11, service: system → 7045; diğerleri
   hiçbir olaya bakmaz). Hazır, bozuk ve model kurallarına aynı uygulanır; SIEM'deki davranış budur ve `kural_tara.py` ile aynıdır. Service
   olaylarına `Provider_Name: Service Control Manager` eklenir (`kural_tara.py` ile aynı).
4. **Görevler:** gerçek hata (hazır kural geliştirmede hata yapıyorsa), kontrollü bozma ve üretim. Kontrollü bozma `gorev_kur_kategori.py` ile:
   eğitimde görülen bozma türleri (`bozma.mutantlar`), geçerli olan ve geliştirme ile test eşleşmesini değiştirenlerden kural ve tür başına tohumla
   (20261219) bir görev; seçim K-46 ile aynı.
5. **Modeller:** D-16'daki beş model (llama3.1:8b, llama3.1-sigma, gemma3:4b, phi4-mini, phi4-mini-sigma), aynı özetler, 3 tekrar, Kaggle T4 x2.
6. **Analiz (betimsel):** Kategori başına 1–2 kural ve az test hedefi olduğu için anlamlılık testi yapılmaz, Holm ailesine girmez. Koşul başına
   geçerlilik, P/R/F1, onarım kazancı; kural düzeyinde LoRA − taban farkı ve %95 bootstrap GA (tohum 20261114, kural yeniden örneklenir) yalnız
   betimsel. LoRA'lar yalnız process_creation ile eğitildi; sonuçları "eğitimde görülmemiş kategori" diye raporlanır.
7. **Test sızıntısı:** FP/FN ve örnekler yalnız geliştirme bölümünden (aynı `hatalar()` ve `ornek_sec()` ilkesi).

**Sınır:** S1'in doğrulama bölümünde hedef yok; doğrulama F1'i tanımsız olduğundan aday seçimi kuraldaki ilk geçerli tura düşer (`sec()`'in eşitlik
kuralı). Bu, S1 sonuçlarında belirtilir.
**Reddedilen:** OTRF olaylarını eklemek (K-51 madde 2: OTRF ayrı dış test); kategori için yeni LoRA eğitmek (süre ve kota); K-53 adaptörlerini de
koşmak (her biri ~15 dk dönüşüm; ana model karşılaştırması D-16 modelleriyle); logsource'u yok sayıp tüm olaylarda ölçmek (kayıt defteri silme
olayları registry_set kuralına yanlış alarm yazılırdı; SIEM böyle çalışmaz).

**K-56 eki (19.12.2026; hoca denetimi 9, koşudan ve hiçbir model çıktısından önce):**
- **S1 aday seçimi düzeltildi.** S1'in doğrulama bölümünde tek bir 7045 olayı var ve hedef değil; onu yakalayan adayın F1'i 0, yakalamayanınki tanımsız (−1)
  olduğundan `sec()` yanlış alarm veren adayı seçiyordu. K-56'daki "ilk geçerli tura düşer" cümlesi yanlıştı. Artık doğrulamada hedefi olmayan kuralda seçim
  geliştirme F1'i ile yapılır (K-51 dördüncü ek ile aynı; eşitlikte erken tur). Diğer dört kuralda değişiklik yok.
- **Amaçlara etiketin istisnaları eklendi:** N1 ve S1'de ProgramData altındaki Windows Defender, chocolatey ve Package Cache; F3'te etiketin kapalı 27 adlık
  listesi (örnek adlar yerine). Model, etiketin ayırdığı şeyi amaçtan bilebilmeli.
- **Analiz:** Geçersiz çıktı K-44 gibi sayılır: A (geçersiz = başlangıç kuralı; üretimde F1 = 0) birincil, B (geçersiz = 0) ek; "yalnız geçerli çıktılar"
  ortalaması tek başına verilmez. Sonuçlar kural düzeyinde tabloyla, test hedef sayısıyla (R1 6, N1 23, F1 8, F3 6, S1 4) verilir; bozma görevleri kurallara
  dengesiz dağıldığı için (R1 3, N1 3, F1 1, F3 1, S1 3) önce kural içinde, sonra kurallar arası ortalanır. Beş kuralda bootstrap GA kararsız olduğundan yalnız aralık olarak,
  yorumlanmadan verilir. Hiçbir kategori için "kapsandı" denmez; "deneme" denir (K-51 ikinci ek).
- **logsource uyumsuz çıktı:** Logsource'u kuralın kategorisine bakmayan geçerli çıktı sayısı ayrıca raporlanır (hiçbir olayla eşleşmez, F1'i düşük çıkar).
- **Dış doğrulama:** OTRF'de bu kategorilerin olayları için ek ölçüm (hazır ve seçilen kurallar, model koşusu gerekmez) koşu sürerken ayrı bir ekle değerlendirilir;
  yapılamazsa tezde sınırlılık olarak yazılır.

**K-53 analiz uygulama notu (19.12.2026; yeni yöntem eklenmedi):** Kaynak `notebook67e64e1bb9` çıktısı (`sonuclar_loglar/kaggle_k53_20261219/`, zip sha256
`4b9e280cfcb4…`). Betik `kodlar/analiz/istatistik_k53.py`, çıktı `sonuclar_loglar/istatistik_k53.txt`; dördüncü ekteki 8 testlik ana aile, A birincil, B ve G ek.
Bağımsız denetim D-17 (467 kontrol, hata yok); ana ailenin 8 değeri denetçinin ayrı betiğiyle birebir aynı. Ablasyon ailesi (16 test/grup) 2. oturum bitince hesaplanır.
1. grupta "kontrollü bozma" görevleri ana aileye, "gerçek hata" görevleri 3a olarak betimsel bölüme alındı (istatistik_K44 ile aynı ayrım).

**K-56 uygulama notu: Colab (19.12.2026; yöntem değişmedi, sonuç görülmeden):** Kaggle'da iki oturum yeri dolu olduğu için K-56 koşusu Colab'da (tek T4)
başlatıldı. Kod ve veri Kaggle'a giden paketlerin aynısıdır (özetler `1a01765aa06e…` ve `4d6597fcc0f1…` defter içinde denetlenir); kurulum, model özetleri ve
koşu betiği (`kosu_kategori_kaggle.py --kart 1`) aynıdır. Defter `colab/sigma_kategori_colab.ipynb`, üretici `kodlar/yeni_kategori/colab_defteri_kategori.py`.
Kayıtlar dakikada bir Drive'a (`MyDrive/sigma_kategori/yedek`) yedeklenir; oturum koparsa yedekten sürer. Kaggle'daki K-56 taslağı (`notebooke8f46f69e8`)
**çalıştırılmayacak**; aynı iş iki yerde koşulmaz. Raporda donanım "Colab T4 (tek kart)" diye yazılır. Defterin başına Drive'a kopyalama için tek satırlık
bir hücre elle eklendi (paketler oturum alanına yüklendiği için); ölçümü etkilemez.
Ek (aynı gün): Phi-LoRA GGUF'u Drive'da bulunmadığı için model hücresi Phi-LoRA'da durdu; taban modeller aynı denetimle (özetler eşleşti) ayrı bir hücrede
indirildi ve koşu 4 modelle başladı. Koşu betiği kurulu olmayan modeli atlar; Phi-LoRA GGUF Drive'a yüklenince defter yeniden çalıştırılır ve yalnız eksik model koşar.

**K-52 eki (19.12.2026; referans modelden hiçbir çıktı alınmadan):** Referans model `claude-opus-5-5` yerine **`claude-sonnet-5-5`**.
- **Gerekçe:** Koşu kullanıcının abonelik kotasından yürür ve projeyi yürüten oturumla aynı kotayı paylaşır; Opus kotayı en hızlı tüketen modeldir. Sonnet 5.5
  güncel, güçlü bir kapalı modeldir ve hocanın "en az bir güçlü referans model" koşulunu karşılar. Seçim kota gerekçesiyle, hiçbir sonuç görülmeden yapıldı.
- **Maliyet denemesi:** Tam koşudan önce `--sinir 1 --tekrar 1` ile kısa bir koşu yapılır; yalnız token ve süre okunur, başarı sayılarına bakılmaz ve bu koşu
  hiçbir tabloya girmez (`sonuclar_loglar/referans_maliyet_denemesi_*`). Tekrar sayısı bu ölçüme ve kotaya göre belirlenir (K-52'deki sıra: önce tekrar 1 bütünüyle).
- Diğer her şey K-52'deki gibidir (istemler, gruplar, belleksiz çağrı, sınırlılıklar). Raporda model adı ve tarih yazılır.
- **Reddedilen:** Opus (kota); Haiku (daha zayıf, "güçlü referans" iddiasını taşımaz).
- **Maliyet denemesi sonucu (19.12.2026):** 5 deneme, 7 çağrı; çağrı başına ~2.230 girdi / ~760 çıktı tokenı, ~8 sn; liste fiyatı karşılığı 0,096 USD.
  Tahmin, 1 tekrar (353 deneme, çağrı/deneme 1,4–2,5): ~500–900 çağrı, ~1–2 saat, liste fiyatı karşılığı ~7–15 USD. Klasör `referans_maliyet_denemesi_20261219_143744`;
  hiçbir tabloya girmez. Not: koşu günlüğü ekrana yazdırılırken bu 5 denemenin test F1 satırları görüldü; tam koşu ayrı, yeni bir koşudur ve karar bu bilgiden önce verildi.

**Tez Bölüm 7 sunum notu (19.12.2026; sonuçlar görüldükten sonra, yalnız sunum ve betimsel tablolar; hiçbir test eklenmedi ya da değişmedi):**
- Tablo 7.3 (hata türü, danışman s. 7): geri bildirim koşulu, birim çıktı, "iyileştirilen" = çıktının A-F1'i > başlangıç F1'i; betimsel.
  2. grupta K-46 ekindeki 80 ölçülebilir görev, kategori eşlemesi K-46 madde 2 (değer kısaltma → aşırı genişletme, yazım hatası → aşırı daraltma).
  3b satırları el ile verilmiş hata kategorisiyle (13 görev). Ortalama kazançlar `istatistik_grup2_3b.json` grup2_tur ile birebir eşleşti.
- **Plandan sapma (sunum):** ilk taslakta bozma yönüne göre iki toplam satırı ve 82 görev kullanılmıştı; hoca denetimi 10 K-46 ile çeliştiğini
  gösterdi, K-46 tanımına dönüldü. Şekil 7.2'nin dikey ekseni A yerine G yapıldı: A, geçersiz çıktıya başlangıç F1'ini verdiği için
  "geçerlilik ≠ doğruluk" grafiğinde düşük geçerlilikli noktaları yanıltıcı biçimde yükseltiyordu.
- Tablo 7.5: B, G ve kötüleştirilen kural sayısı (K-53 ekinde önceden yazılmış ölçüt). Tablo 7.4: K-44 LoRA − taban ailesinin 14 testinin hepsi,
  sıfır olmayan fark sayısı ve r eklendi. Bütün hücreler `kodlar/analiz/tez_tablolari.py` ile denetlenmiş özetlerle karşılaştırıldı (202 hücre, fark 0).
- Reddedilen: hata türü tablosunu Wilcoxon ile test etmek (görev sayıları 5–16, önceden tanımlanmadı).

**K-56 eki 2 (20.12.2026; Colab koşusunun F1 sonuçları analiz edilmeden yazıldı):** Colab'ın ücretsiz GPU hakkı bitti; Llama ve Llama-LoRA'nın
141'er koşusu tamamlanmıştı, Phi 9/141'de kesildi. **Karar:** Kalan üç model (Phi, Phi-LoRA, Gemma 3 4B) Kaggle'da (T4 x2, aynı Ollama 0.40.22,
aynı özetler, aynı paket ve kod) `colab/sigma_kategori_kaggle_devam.ipynb` ile koşulur. Defter Llama modellerini kurmaz; koşu betiği kurulu
olmayan modeli atladığı için yalnız bu üçü koşar. Phi'nin Colab'daki 9 kaydı kullanılmaz (saklanır); Phi baştan koşar. Oturum 4,3 saatte durur
(haftalık Kaggle kotası 7,4 saat; K-54 devamı aynı anda koşuyor). **Sınır:** Llama ile Llama-LoRA (ana karşılaştırma) aynı ortamda (Colab T4) kaldı;
diğer üç model Kaggle T4'te. Model ailesi karşılaştırmalarında ortam farkı not edilir (K-47 ile aynı ekran kartı türü).
**Reddedilen:** Llama modellerini de Kaggle'da yeniden koşmak (kotaya sığmaz); ikinci bir Google hesabıyla Colab (kota kuralını aşmak olur).
*K-56 eki 2 durumu (20.12.2026, aynı saat):* Henüz uygulanmadı. Kullanıcı Colab'ın yeniden açık olduğunu bildirdi; açık oturum kullanıcının
diğer Google hesabında. K-47 ikinci ekinde "ikinci Google hesabıyla Colab" reddedilmişti; karar kullanıcıya soruldu. Kaggle defteri hazır bekliyor.
*K-56 eki 2 uygulandı (20.12.2026):* Kullanıcı "nerede çalıştığı önemli değil" dedi; ikinci hesap kullanılmadı. Kaggle `notebooke8f46f69e8` sürüm 1
(`sigma_kategori_kaggle_devam.ipynb` içe aktarıldı; girdiler sigma-kosu-paketi, sigma-lora, sigma-kategori-paketi; T4 x2) 20.12 sabah başladı.

**K-53 beşinci eki: ablasyon ailesinin hesabı (20.12.2026; ablasyon setlerinin hiçbir F1 değeri görülmeden yazıldı; D-18 denetimi yalnız kayıt sayısı ve tutarlılık bastı):**
- Tamamlanan setler: yalnız üretim, yalnız düzeltme, geri bildirimsiz, bozmasız, %50, %25. `tam_r8` (1. grupta yarım) ve `tam_r32` (başlamadı) K-55'e göre raporlanmaz.
- K-53 ekinde aile büyüklüğü 16 test (8 set × 2 koşul, grup başına) olarak sabitlenmişti. **Birincil Holm:** aile büyüklüğü 16 korunur; koşulamayan 4 testin p değeri 1
  sayılır (en tutucu seçim: yapılan 12 testin çarpanları 16…5 olur). **Ek:** yalnız yapılan 12 test üzerinden Holm. İddia birincil Holm'a dayanır.
- Karşılaştırma her set − tam; birim kural, ölçüt A birincil, B ve G ek (K-44); 1. ve 2. grup ayrı aileler; üretim, 3a ve 3b betimsel. Kaynak: `kaggle_k53_ablasyon_20261220` (D-18).
- Betik: `kodlar/analiz/istatistik_k53_ablasyon.py` (`istatistik_k53.py` tanımlarının aynısı).
**Reddedilen:** aileyi 12 teste küçültüp yalnız onu raporlamak (önceden sabit aile büyüklüğünü sonuçtan sonra değiştirmek olurdu); yarım `tam_r8` ile hesap.

**K-30/K-46 sınırlılık notu: doğrulamada hedefi olmayan kurallarda aday seçimi (20.12.2026; hoca denetimi 11 bulgu 1; koşu ve analiz değişmedi):**
- `deney.py` `sec()`: doğrulamada hedef yoksa yanlış alarm veren adayın F1'i 0, hiçbir olay yakalamayanınki tanımsız (−1) olduğundan, yanlış alarm veren aday kayırılır.
  Metinlerdeki (K-30, tez 4 ve 5) "en erken tura düşer" cümlesi yanlıştır. Etkilenen kurallar: `certutil_download`, `bitsadmin_download`, `reg_dumping_sensitive_hives`.
- **Etki (kayıtlardan sayıldı, model koşusu yok):** D-16, K-53 (1. ve 2. oturum) ve K-54 sürüm 1'in tüm kayıtlarında bu üç kuralın 2.065 geçerli denemesinin
  **5'inde** seçilen tur en erken geçerli turdan farklı ve doğrulamada yanlış alarm veriyor (4'ü K-53 ablasyon oturumunda geri bildirim/düzeltme, 1'i K-54 sürüm 1'de).
  D-16 ve K-53 ana oturumunda 0. Betik: scratchpad `secim.py` → yeniden üretilebilir hali `kodlar/denetim/denetim_secim_sifir_dogrulama.py`.
- **Karar:** Kod tüm modellere aynı uygulandı ve önceden yazılmış koddur; birincil sonuçlar değiştirilmez (sonuç görüldükten sonra seçim kuralını değiştirmek sapma olurdu).
  Tezde gerçek davranış yazılır ve 5/2.065 sınırlılık olarak verilir. **Reddedilen:** bu kayıtları yeniden seçip yeniden hesaplamak (en erken turun test ölçümü kayıtta yok; yeniden koşu gerekir, etki %0,24).

**K-56 eki 3: Gemma kayıt yazım hatası (20.12.2026; Gemma'nın F1 sonuçları analiz edilmeden yazıldı):**
- `notebooke8f46f69e8` sürüm 1 bitti (7.620 sn): Phi 141/141, Phi-LoRA 141/141 tamam. Gemma 3 4B 18. kayıttan sonra durdu: modelin çıktısında tek başına
  bir UTF-16 vekil karakteri (`\ud843`) vardı; `json.dumps(..., ensure_ascii=False)` bunu UTF-8 dosyaya yazamadı (UnicodeEncodeError). Tohum sabit olduğundan
  yeniden deneme aynı yerde düştü. Hata yalnız kayıt yazımında; geçerlilik ve F1 hesabı yazımdan önce yapılır.
- **Karar:** `deney_kategori.py`'deki üç JSON yazımı `ensure_ascii=True` olur (ASCII kaçışlı JSON; `json.loads` aynı metni verir, yöntem değişmez).
  Kaggle'da paket özeti değişmesin diye düzeltme defterde paket açıldıktan sonra uygulanır (`colab/sigma_kategori_kaggle_gemma.ipynb`, yalnız Gemma koşar).
  Yerel kod da düzeltildi (yedek `.yedek_deney_kategori_20261220.py`).
- *Durum:* Sürüm 2 içe aktarılınca Kaggle ortamı ve girdileri sıfırladı, kurulum hücresi Python 3.10'da pySigma 2.0.1 bulamadı ve koşu başlamadan durdu.
  Haftalık Kaggle GPU kotasının kalanı (~1,9 saat) K-54'ün doğrulayıcı testleri için 12B'ye verildi (K-54 eki). **Gemma 3 4B K-56'da 18/141 kayıtla eksik kaldı.**
  Gemma yalnız betimseldir, LoRA çifti yoktur; K-56'nın ana karşılaştırmaları (Llama/Llama-LoRA, Phi/Phi-LoRA) etkilenmez. Kota yenilenince
  `sigma_kategori_kaggle_gemma.ipynb` (girdiler: sigma-kosu-paketi, sigma-lora, sigma-kategori-paketi; "Always use latest environment") ile tamamlanabilir;
  tamamlanmazsa Gemma tez metninde "eksik (18/141), raporlanmadı" diye geçer.
- **Reddedilen:** vekil karakteri silmek ya da değiştirmek (ham çıktıyı değiştirir); Gemma'yı K-54 doğrulayıcı testlerinden önce koşmak (kota ikisine yetmez).

**K-54 eki: devam hatası ve 12B'nin tamamlanması (20.12.2026; 12B'nin F1 sonuçları analiz edilmeden yazıldı):**
- `notebookc056f4d494` sürüm 1 (11 sa 18 dk) 1B'yi (459/492/108) ve 4B g1'i (459) bitirdi; 12B g1 459, g2 488/492, g3 0'da süre doldu.
- Sürüm 2 önceki çıktıyı girdi alıp devam edecekti, ama `olcum_k53_kaggle.py` `kayit.jsonl`'yi `'w'` ile açıp aynı satırda okuduğu için önceki 488 kaydı
  sildi ve 12B g2'yi baştan koşmaya başladı (3 saatte 222/492). Bu kayıtlar sürüm 1'dekilerin tekrarıdır; sürüm 2 durduruldu, kayıtları kullanılmaz.
- **Karar:** Önce okuyup sonra yazan düzeltme defterde uygulanır (`colab/sigma_olcum_k54_gemma_kaggle_devam.ipynb`; yerel kod da düzeltildi, yedek
  `.yedek_olcum_k53_kaggle_20261220.py`). Sürüm 3, kalan kota yüzünden 1,45 saatte durur: önce 12B g2'nin eksik 4 koşusu (Holm ailesindeki 12B−4B
  testleri için gerekli), kalan sürede 12B g3. **12B g3 108'e ulaşmazsa** g3 (betimsel, Holm dışı) 12B için "eksik, raporlanmadı" olur; `istatistik_k54.py`
  bu durumda g3'ü 12B için atlayacak biçimde değiştirilir (plandan sapma olarak burada not edilir). Doğrulayıcı aile (2 × {g1, g2} × {amaç, gb}) değişmez.
- **Reddedilen:** sürüm 2'nin tekrar kayıtlarını sürüm 1'inkilerle karıştırmak; 12B g2'yi 488 kayıtla eksik bırakıp testleri 488 üzerinden yapmak.

**K-54 eki ve K-56 eki 3 için tamamlayıcı not (20.12.2026; hoca denetimi 12'ye yanıt; sürüm 3 çıktısı indirilmeden ve hiçbir 12B/Gemma ortalaması hesaplanmadan yazıldı):**
- *Plandan sapma:* K-56 eki 3 ve K-54 eki birer plandan sapmadır (eksik veri nedeniyle; sonuç nedeniyle değil).
- *12B g2 yine eksik kalırsa:* Etkilenen iki test (12B − 4B, 2. grup, amaç ve geri bildirim) p = 1 sayılır, Holm ailesi 8 test kalır (K-53 beşinci eki emsali);
  4B − 1B testleri ve 1. grup testleri olduğu gibi raporlanır. Betik bu durumda durur; o zaman bu kurala göre eklenecek satır yine burada kayıtlıdır.
- *Gemma tamamlanırsa:* Baştan koşar (141); sürüm 1'deki 18 kayıt kullanılmaz (saklanır). Tamamlanmazsa tezde "ölçülemedi (18/141)" yazılır, 18 kayıttan sayı verilmez,
  "üç aile yeni kategorilerde denendi" denmez. İki eksik de Bölüm 9'a (geçerliliğe tehditler) yazılır.
- *Betikler:* `istatistik_k56.py` (yedek `.yedek_istatistik_k56_20261220.py`) Gemma eksikse onu çıkarır; `istatistik_k54.py` (yedek `.yedek_istatistik_k54_20261220.py`)
  12B g3 108'den azsa 12B 3b'yi atlar, ayrıca deneme tekilliğini ve fazla kayıt olmadığını denetler.
- *Görülenler (dürüstlük notu):* Yürütücü Kaggle günlüklerinde tek tek koşu satırlarını gördü (ör. 12B g2 sürüm 2 ve Gemma'nın 18 satırında koşu başına test F1);
  `ozet.json` dosyaları açılmadı, hiçbir ortalama ya da karşılaştırma hesaplanmadı. Karar içeriği (eksik birimin raporlanmaması) bu satırlardan bağımsızdır.
*K-54 eki durumu (20.12.2026, 09:15):* Sürüm 3 bitti (5.242 sn). 12B g1 459, g2 492, g3 107/108 (süre doldu). Kurala göre 12B 3b raporlanmaz; doğrulayıcı aile tam.

**K-54 eki 2 (20.12.2026; D-22 bağımsız denetim notu üzerine):** D-22, 3b geri bildirim satırında geliştirmede hatası olmayan 2 görevin de (13 ölçülebilir görevin hepsi) kullanıldığını not etti. K-50 eki ("geliştirmede FP/FN'si olmayan görevler geri bildirim karşılaştırmasına girmez") Bölüm 7'de (`istatistik_grup2_3b.py`) yalnız **geri bildirim − amaç** karşılaştırmasına (11 görev) uygulanmıştır; 3b tablo satırları 13 görevle verilir. K-53, K-53 ablasyon ve K-54 betikleri bununla zaten tutarlı olduğundan **değiştirilmedi** (denenen filtre geri alındı; `.vazgecildi_*_3bfiltre*` dosyaları). Tezde 3b tablo dipnotu: "geri bildirim satırı 13 görevle; geri bildirim − amaç farkı geliştirmede hatası olan 11 görevle." 3b betimseldir; Holm testleri etkilenmez. D-22 sonucu: 31 hücre + 24 test, fark 0 (GEÇTİ).

**K-56 analiz uygulama notu (20.12.2026; yeni yöntem eklenmedi):** Kaynaklar: Llama, Llama-LoRA → Colab Drive yedeği (`sonuclar_loglar/colab_k56_20261220_drive/`, kullanıcı indirdi); Phi, Phi-LoRA → Kaggle `notebooke8f46f69e8` sürüm 1 (`sonuclar_loglar/kaggle_k56_20261220_phi/`). Drive yedeğindeki yarım Colab Phi koşusu (30 kayıt) kullanılmaz (K-56 eki 2). Betik `istatistik_k56.py`, çıktı `istatistik_k56.txt`; Gemma K-56 eki 3'e göre çıkarıldı. Bağımsız denetim **D-23: GEÇTİ** (743 kontrol, fark 0; `hazir_kurallar.json` iki ortamda bayt düzeyinde aynı; 9.275 istem olay bloğunun hepsi geliştirme bölümünden). Bootstrap uygulaması: numpy `default_rng(20261114)`, B = 10.000, yüzdelik, kurallar ada göre sıralı (bütün güncel analiz betikleri aynı); tez Bölüm 6.5'e yazıldı.
**Tez yazımı (20.12.2026):** Bölüm 6, 8, 9, 10, 11 yazıldı, Giriş 1.4–1.7 güncellendi (AS1–AS3, Bölüm 3.7 ile hizalandı; yedek `.yedek_01_Giris_20261220_tam.md`). Denetim 13 (hoca) ve D-24 (sayılar) başlatıldı.

**K-53 geliştirme kapısı uygulama notu (20.12.2026; Denetim 13 bulgu 8 üzerine; kapılı hiçbir sonuç hesaplanmadan yazıldı):** K-53'te önceden yazılan ek ölçüm ("geliştirme kapısı", KARARLAR K-53, "Geri bildirim mekanizması") yapılmamıştı. Mevcut kayıtlardan, model koşusu olmadan hesaplanır.
- **Tanım:** Düzeltme denemesinde çıktı geçerliyse ve seçilen çıktının geliştirme bölümündeki FP+FN toplamı başlangıç kuralınınkinden **kesin olarak küçükse** çıktı kabul edilir ve test F1'i çıktınınkidir; değilse (geçersiz, eşit ya da büyük) başlangıç kuralı kalır ve test F1'i başlangıç kuralınınkidir. Test bölümü kararı etkilemez. Alanlar: `gelistirme.FP/FN`, `baslangic.duzeltme.FP/FN`, `test.F1`, `baslangic.test.F1`.
- **Kapsam:** Onarım görevleri; 1. grup (kontrollü bozma), 3a, 2. grup, 3b; Bölüm 7'deki beş ana model (1. grup ve 3a yerel kayıtlar, 2. grup ve 3b D-16 kayıtları), K-53'ün üç modeli, Gemma 1B/12B (K-54). Amaç ve geri bildirim koşulları ayrı.
- **Raporlama:** Kural düzeyi makro-F1 (K-44 toplama; test desteği 0 olan kural çıkar), kabul oranı, kötüleştirilen kural sayısı; kapısız A ile yan yana. **Keşifsel ve betimsel**: önceki sonuçlar biliniyordu; test yok, Holm ailesine girmez, ana sonucun yerine geçmez. Tezde Bölüm 8'de ayrı bir alt bölüm.
- **Çok turlu onarım döngüsü** (K-53 eki) koşulmadı: ayrı ek hiç yazılmadı ve model koşusu gerektirir; tezde Bölüm 9.3 ve 11.4'te "yapılmadı" diye yazılır.
- **Reddedilen:** Kapıda doğrulama bölümünü kullanmak (aday seçiminde zaten kullanılıyor; K-53 geliştirme dedi); eşitlikte çıktıyı kabul etmek (K-53 "azaltıyorsa" dedi).

**D-22/D-23/D-24 rapor kaydı (20.12.2026):** Denetim raporları kalıcı olarak `sonuclar_loglar/denetim_raporlari/` altına kopyalandı. D-22 sızıntı ek çözümlemesi: yalnız test bölümünde geçen 607 komut satırı istemlerde arandı; 140 kayıttaki eşleşmenin hepsi düzeltme bölümündeki daha uzun bir komut satırının parçası olan tek bir satırdan geliyor (yanlış alarm), ayıklanınca 0 (`D22_rapor.md`). D-24 (tez sayıları, ~650 sayı): 3 hata ve 1 kaynaksız sayı bulundu, düzeltildi. Denetim 13 (hoca) bulguları düzeltildi; ayrıntı HOCA_DENETIMI.md.
**Geliştirme kapısı sonucu (20.12.2026):** `kodlar/analiz/gelistirme_kapisi.py` → `sonuclar_loglar/gelistirme_kapisi.txt/.json` (78 hücre; kapısız makro-A 78/78 mevcut çıktılarla aynı). Bağımsız denetim **D-26: GEÇTİ** (858 kontrol, fark 0; test bölümü kararı etkilemiyor, eşitlikte ve geçersizde başlangıç kalıyor; `D26_rapor.md`). Tezde Bölüm 8.4, keşifsel ve betimsel. Not: kapı için doğru alan üst düzey `gelistirme`; `turlar[i].gelistirme_fp/fn` tura giren kuralın hatasıdır.
**D-25 (20.12.2026):** `varyasyon_alt_grup` (396 + 396 kontrol) ve `sizinti_benzerlik` (436 kontrol) bağımsız eşleştiriciyle (pySigma/SQLite kullanmadan) yeniden hesaplandı: **GEÇTİ**, fark 0 (`D25_rapor.md`). DENETIM.md:184'teki açık madde kapandı. Tezde Bölüm 8.5 (varyasyon) ve 9.2 (yakın kopya, kural benzerliği). Not: varyasyon analizinde geçersiz çıktı sayılmaz (G), yakın kopya analizinde üretimde geçersiz = 0; tezde belirtildi.
