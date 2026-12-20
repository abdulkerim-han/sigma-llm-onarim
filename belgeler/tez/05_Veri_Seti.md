# 5. Veri Seti ve Etiket Oluşturma (Dataset and Ground-Truth Construction)

> Taslak 1, 20.12.2026. Sayıların kaynağı her tablonun altında verilir. Etiket güvenilirliği alt bölümü (5.5) bağımsız çift
> etiketleme dosyaları gelince tamamlanacak; o zamana kadar etiketler **yazar onaylıdır**, uyum katsayısı verilmez.

Bu bölüm, modellerin ürettiği kuralların hangi olaylarda ve hangi doğru cevaplarla ölçüldüğünü anlatır. Çalışmanın ilk katkısı
burada yer alır: her olay, kural için **hedef** ya da **kapsam dışı** olarak, hiçbir kuralın o olayla eşleşip eşleşmediğine
bakılmadan etiketlenmiştir. Böylece hazır bir SigmaHQ kuralı da hata yapabilir; onun yakaladığı her olay doğru, kaçırdığı her
olay da kapsam dışı sayılmaz.

## 5.1 Olay kaynağı

Ana veri, Splunk Attack Data deposundaki (Apache 2.0) Windows Sysmon kayıtlarından alınan **süreç oluşturma (Event ID 1)**
olaylarıdır. Bu depo, ATT&CK tekniklerinin laboratuvar ortamında (Atomic Red Team, Attack Range) çalıştırılmasıyla üretilmiş
kayıtları içerir. Havuzda **41.405 olay** vardır; olaylar **245 kaynak dosyadan** ve **155 farklı makineden** gelir.

Olaylar Sysmon alanlarıyla birlikte saklanır ve kurallar bu alanların hepsinde çalıştırılır; sayım ise 5.2'deki davranış birimiyle
yapılır. Modele örnek olay gösterildiğinde her görevde aynı 8 alan gösterilir; alanlar kurala göre seçilmez (aksi hâlde cevabın hangi
alanda olduğu sızardı).

Laboratuvar kaydı olduğu için havuzda saldırı adımlarının yanında test altyapısının olayları da vardır (Ansible/WinRM, Atomic
ön koşul ve temizlik adımları). Bunlar kural için kapsam dışıdır ve gerçek kurumsal ağdaki olağan etkinliği tam temsil etmez;
bu sınır Bölüm 9'da tartışılır.

## 5.2 Ölçüm birimi ve veri bölümleri

**Ölçüm birimi davranıştır:** bir bölüm içindeki benzersiz (`Image`, `CommandLine`) ikilisi (`Image` küçük harfe çevrilir,
`CommandLine` olduğu gibi karşılaştırılır). Aynı komut laboratuvarda onlarca kez
tekrar edebildiği için olay düzeyinde sayım sık tekrarlanan komutlara aşırı ağırlık verirdi.

**Bölme.** Olaylar tek tek değil, `ProcessGuid` ile birbirine bağlanan süreç bileşenleri hâlinde geliştirme, doğrulama ve test
bölümlerine yaklaşık 60/20/20 oranında ayrılmıştır (K-16). Aynı süreç zincirinin parçaları böylece aynı bölümde kalır. Sızıntı
temizliği tekrarları çoğunlukla doğrulama ve testten çıkardığı için son oranlar Tablo 5.1'deki gibidir.

**Sızıntı temizliği.** Geliştirme bölümünde geçen bir davranış doğrulama ve testten, doğrulamada geçen bir davranış testten
çıkarılmıştır. Çıkarılan 10.852 olayın 10.848'i geliştirmedeki, 4'ü doğrulamadaki bir davranışın tekrarıdır. Temizlikten sonra
bölümler arasında birebir aynı davranış kalmamıştır (0 ortak davranış) ve üç bölüm arasında ortak kaynak dosya yoktur (D-8).

**Tablo 5.1.** Bölümlerin büyüklüğü (süreç oluşturma havuzu).

| Bölüm | Kullanım | Olay | Davranış | Hedef satırı* |
|---|---|---:|---:|---:|
| Geliştirme | Örnek olaylar, geri bildirim (FP/FN), eğitim istemleri | 24.692 | 2.432 | 713 |
| Doğrulama | Tur ve aday seçimi, eğitimde kontrol noktası seçimi | 2.601 | 1.083 | 183 |
| Test | Yalnız nihai ölçüm; modele hiç gösterilmez | 3.260 | 632 | 164 |
| Toplam | | 30.553 | 4.147 | 1.060 |

\* Kural–davranış çiftleri: bir davranış birden çok kuralın hedefi olabilir (ör. kodlu PowerShell komutu). Test bölümünde en az bir
kuralın hedefi olan farklı davranış sayısı 149'dur.
Kaynak: `veriler/kahin/bolme.json`, `veriler/kahin/degerlendirme_olaylari.json`, `veriler/yeniden_olcum/etiketler.json.gz`.

Birebir tekrar temizlenmiş olsa da yazımı çok benzeyen davranışlar bölümler arasında kalabilir (ör. yalnız dosya adı ya da kodlu yük
değişen komutlar). Bu yakın kopyaların sonuçlara etkisi ayrıca ölçülmüş ve Bölüm 9'da verilmiştir.

## 5.3 Kural seçimi

Değerlendirmede SigmaHQ'nun süreç oluşturma kategorisinden **17 kural** kullanılır. Aşağıdaki üç ölçüt, K-30'da eklenen
9 kurala uygulanmıştır; ilk 8 kural önceki aşamada seçilmişti ve ikisi ölçütleri sağlamaz (`regedit_import_keys`: geliştirmede hedef yok;
`sysinternals_sysmon_config_update`: testte hedef yok):

1. Davranış yalnız `Image` ve `CommandLine` ile tanımlanabilmeli; ölçüm birimi bu iki alan olduğundan üst sürece dayanan kurallar
   alınmamıştır.
2. Etiketlemeden sonra test bölümünde en az 1 hedef olmalı; aksi hâlde duyarlılık (recall) hesaplanamaz.
3. Geliştirme bölümünde en az 1 hedef olmalı; aksi hâlde örnek ve geri bildirim verilemez.

Hedef tanımı her zaman kuralın SigmaHQ başlığı ve açıklamasından yazılmış, test hedefi çıksın diye genişletilmemiştir. Ölçütleri
sağlamayan adaylar gerekçesiyle elenmiştir (ör. ebeveyn sürece dayanan iki kural, testte hedefi olmayan dört kural). Danışmanın
"yaklaşık 20 kural" hedefinin altında kalınmıştır; veride bu ölçütleri sağlayan başka kural bulunamamıştır.

Bir kuralın (`sysinternals_sysmon_config_update`) test bölümündeki desteği etiketlemeden sonra 0 çıkmıştır. Bu kuralda F1 tanımsız
olduğu için kural F1 ortalamalarına ve F1 karşılaştırmalarına girmez (K-44 madde 2); bu nedenle tablolarda çoğunlukla 16 kural görünür.

## 5.4 Kuraldan bağımsız etiketleme

**Hedef tanımı.** Her kural için kuralın başlığından ve açıklamasından davranış düzeyinde bir hedef tanımı ve bilinen kapsam dışı
davranışlar yazılmıştır (`kodlar/yeniden_olcum/hedef_tanimlari.yml`). Tanım "bu kural hangi davranışı yakalamak için yazılmış?"
sorusunu cevaplar; kuralın hangi dizgilere baktığını değil.

**Etiketleyici.** Tanımlar, her davranışı her kural için etiketleyen deterministik bir programa çevrilmiştir
(`kodlar/yeniden_olcum/etiketle.py`). Program kuralı çalıştırmaz ve kuralın eşleşmesini hiçbir aşamada kullanmaz; her etiketle
birlikte kısa bir gerekçe yazar. Üç sınıf vardır:

- **hedef:** davranış, kuralın amacındaki eylemi gerçekleştiren süreçtir (ör. `net user ... /add` ile hesap oluşturma).
- **sarmalayıcı:** aynı komutu yalnızca başlatan üst kabuk (`cmd /c "net user ..."`). Davranışı gerçekleştiren süreç alt süreçtir;
  sarmalayıcıyı hedef saymak, kuralın `CommandLine`'a mı `Image`'a mı baktığına göre etiket vermek olurdu. Sarmalayıcılar TP, FP ve
  FN sayımlarının hiçbirine girmez (K-03).
- **kapsam dışı:** diğer bütün davranışlar. Başka bir saldırı da kapsam dışı olabilir; kapsam dışı "zararsız" anlamına gelmez.

**Etiket niyete değil davranışa verilir.** Tek bir olaydan niyet anlaşılamaz; bu yüzden `net user /add` laboratuvardaki bir test
adımında da hedeftir.

**Tablo 5.2.** Kural başına hedef davranış sayıları.

| Kural | Hedef: geliştirme / doğrulama / test | Sarmalayıcı (toplam) | OTRF hedefi |
|---|---|---:|---:|
| `csc_susp_dynamic_compilation` | 422 / 99 / 89 | 0 | 11 |
| `powershell_encode` | 102 / 17 / 16 | 14 | 20 |
| `powershell_base64_invoke` | 66 / 15 / 13 | 0 | 0 |
| `powershell_set_policies_to_unsecure_level` | 54 / 11 / 10 | 14 | 3 |
| `certutil_download` | 1 / 0 / 11 | 2 | 0 |
| `schtasks_creation` | 3 / 5 / 5 | 4 | 3 |
| `cmd_del_execution` | 7 / 12 / 4 | 0 | 0 |
| `susp_local_system_owner_account_discovery` | 12 / 3 / 3 | 11 | 9 |
| `powershell_download_iex` | 9 / 2 / 3 | 6 | 0 |
| `bitsadmin_download` | 2 / 0 / 3 | 3 | 1 |
| `net_user_add` | 4 / 4 / 2 | 4 | 6 |
| `sc_create_service` | 19 / 1 / 1 | 4 | 1 |
| `sc_stop_service` | 3 / 1 / 1 | 2 | 2 |
| `regedit_import_keys` | 0 / 9 / 1 | 0 | 0 |
| `hostname_execution` | 2 / 3 / 1 | 0 | 0 |
| `reg_dumping_sensitive_hives` | 5 / 0 / 1 | 2 | 2 |
| `sysinternals_sysmon_config_update` | 2 / 1 / **0** | 0 | 0 |
| **Toplam** | 713 / 183 / 164 | 66 | 58 |

Kaynak: `veriler/yeniden_olcum/etiketler.json.gz`; OTRF sütunu `sonuclar_loglar/otrf_dis_dogrulama.txt` (D-11).
Kural adlarından `proc_creation_win_` öneki atılmıştır.

Tablo 5.2 iki önemli dengesizliği gösterir. Birincisi, destek çok eşitsizdir: `csc` kuralı testte 89 hedefle bütün test hedeflerinin
yarısından fazlasını tutar, dokuz kuralın testte yalnız 1–3 hedefi vardır. Bu yüzden ana ölçüt her kurala eşit ağırlık veren
**makro-F1**'dir; tek bir hedefin kaçırılması küçük kurallarda F1'i büyük ölçüde değiştirir. İkincisi, üç kuralın doğrulama
bölümünde hedefi yoktur (`certutil_download`, `bitsadmin_download`, `reg_dumping_sensitive_hives`). Bu kurallarda hiçbir olay yakalamayan
adayın doğrulama F1'i tanımsızdır ve kod onu en düşük sayar; bu yüzden doğrulamada yanlış alarm veren aday kayırılır. Kayıtlardan
sayıldığında bu üç kuralın 2.065 geçerli denemesinin 5'inde seçilen tur en erken geçerli turdan farklıdır (K-30/K-46 sınırlılık notu). Ayrıca `regedit_import_keys` kuralının geliştirme bölümünde hedefi yoktur; bu kuralda örnekli ve döngü
koşullarında hedef örneği gösterilemez, geri bildirimde yalnız FP gösterilir (K-46 eki).

**Etiketleyicinin bilinen sınırları.** İkinci betikle yapılan denetimde (D-8) programın üç durumu hedef saymadığı görülmüştür:
tırnak içinde iç içe geçmiş `powershell -EncodedCommand` satırı, kaçış karakteriyle yazılmış `d^el` ve adı değiştirilmiş Sysmon
programı. Etiketler sonuçlar görüldükten sonra değiştirilmesin diye ölçütler düzeltilmemiş, bu durumlar sınırlılık olarak
kaydedilmiştir.

## 5.5 Etiket güvenilirliği

Hedef tanımları ve etiketleme ölçütleri yürütücü tarafından yapay zekâ yardımıyla yazılmış, etiketler yazar tarafından gözden geçirilip
onaylanmıştır (K-49 eki 2). Bu, **yazar onayıdır**; bağımsız bir doğrulama değildir.

Danışmanın zorunlu maddesi olan bağımsız çift etiketleme şu biçimde planlanmıştır (K-44 madde 7): proje dışından iki değerlendirici,
kör listede (hedef satırlarının bir örneklemi ve hedefe en çok benzeyen kapsam dışı davranışlar) etiketleri birbirinden habersiz verir;
uyuşmazlıkları üçüncü bir kişi çözer. Değerlendiriciler yapay zekâ aracı kullanmaz ve depoyu görmez. Ana ölçü iki değerlendirici
arasındaki Cohen kappa ve Krippendorff alfadır; ek olarak her birinin program etiketleriyle uyumu verilir. "Emin değilim" cevapları
katsayıya girmez, sayısı raporlanır.

Daha önce proje sahibinin kendi yaptığı kör kontrol, bağımsız olmadığı için etiket güvenilirliğinin kanıtı olarak kullanılmaz
(K-44 madde 8).

**Etiket değişirse ne olur?** Etiketler geri bildirimde ve aday seçiminde de kullanıldığı için, bağımsız değerlendirmede etiketi değişen
kuralların etkilenen görevleri yeni etiketlerle yeniden koşulur; diğer kayıtlar yalnız yeniden ölçülür (K-49 eki). Bu bölümdeki ve
Bölüm 7'deki sayılar o zamana kadar mevcut etiketlere dayanır.

> [Değerlendirici dosyaları gelince: örneklem büyüklüğü, kappa ve alfa (%95 GA), uyuşmazlıkların dağılımı ve etiketi değişen kurallar
> buraya eklenecek.]

## 5.6 Onarım ve üretim görevleri

Görev kümeleri model çıktısına bakılmadan, önceden yazılmış kabul ölçütleriyle kurulmuştur. Kontrollü bozma gruplarında bir bozuk kural ancak hem geliştirme hem
test bölümünde orijinal kuraldan farklı davranıyorsa görev sayılır (K-11): geliştirmede fark yoksa geri bildirim verilemez, testte fark
yoksa onarım ölçülemez. Bu ölçüt etiketlere değil kuralların eşleşme farkına bakar; bu yüzden etiketler değişse de görev kümesi
değişmez.

**Tablo 5.3.** Test grupları ve görevler.

| Grup | Başlangıç kuralının kaynağı | Görev | Kural | Not |
|---|---|---:|---:|---|
| Üretim | Yok (amaç ve alan listesi) | 17 | 17 (16 ölçülür) | Üç koşul: açıklama, örnekli, döngü |
| 1. grup | Eğitimde de kullanılan 5 bozma türü | 45 | 13 (12 ölçülür) | `bozma.py`; tür listesi Bölüm 3.3 |
| 2. grup | Eğitimde görülmeyen 6 bozma türü | 82 | 16 | Tür bazında 80 ölçülebilir görev (K-46 eki) |
| 3a | Güncel SigmaHQ kuralının kendi hatası | 6 | 6 | Geliştirmede FP/FN veren hazır kural |
| 3b | SigmaHQ geçmişindeki eski sürüm | 18 | 7 | Testte ölçülebilir 13 görev, 6 kural |

Her görev 3 tekrarla koşulur. Kaynak: `sonuclar_loglar/istatistik_K44.txt`, `istatistik_grup2_3b.txt`; görev dosyaları `veriler/kahin/`.

**2. grup** (K-46) danışmanın hata türü tablosundaki kategorilere karşılık gelen altı yeni bozma türünden oluşur: yanlış operatör,
yanlış alan seçimi, fazladan koşul, yanlış mantıksal bağlaç, değer kısaltma (kapsamı aşırı genişletme) ve komşu harflerin yer
değiştirmesi (kapsamı aşırı daraltma). "Eksik koşul" 1. grupta zaten vardır. Her kural ve tür için en çok bir görev sabit tohumla
seçilmiştir (tohum 20261216); böylece çok değerli kurallar sonucu domine etmez. 1. grubun üretebileceği bir bozuk kuralla aynı olan
aday elenmiştir; bozuk kuralların metni eğitim verisinde yoktur (D-9). İki görevde test F1'i bozmayla düşmediği için tür bazındaki
analizde 80 görev kullanılır.

**3. grup** gerçek hatalardan oluşur ve iki parçadır (K-50 eki). **3a**, güncel SigmaHQ kuralının geliştirme bölümünde hata yaptığı
6 görevdir. **3b** SigmaHQ deposunun geçmişinden kurulmuştur: `rules/windows/process_creation` altında tespit bölümü değişen 3.971 sürüm
çifti (1.021 kural; HEAD `f4a212d3…`) taranmış, 17 kuralın çalıştırılabilen eski sürümlerinden en az bir bölümde bugünkünden düşük F1
verenler alınmıştır. Aynı eşleşme kümesini veren sürümlerden yalnız en yenisi tutulur; böylece 7 kuralda 18 görev çıkmıştır. 3b'nin iki
sınırı vardır: (i) görevler bugünkü sürümün daha iyi olduğu durumlardan seçildiği için gerçek hataların temsilî örneklemi değildir;
(ii) beklenen cevap geliştiricinin yeni sürümüdür ve yeni sürüm kusursuz değildir (ör. `csc` kuralında yeni sürümler etiketli
olaylarda eskilerden kötüdür). Eski–yeni farkı bazen hata değil kapsam tercihi olabilir; bu görevler koşudan önce işaretlenmiştir
(18 görevin 7'si) ve her göreve hata kategorisi yazılmıştır. 3a ve 3b az sayıda kuralda toplandığı için sonuçları betimsel verilir.

## 5.7 Ek değerlendirme setleri

### 5.7.1 Komut varyasyonları

Danışmanın "test bölümünde farklı komut varyasyonları ve hedefe benzeyen normal davranışlar bulunmalı" isteği için ayrı bir sentetik set
yazılmıştır (K-31). İlk sürümde 17 kuralın her biri için 2–6 hedef varyasyonu (büyük/küçük harf, parametre sırası, tire biçimi, tam
yol, tırnak, gizleme) ve 3 hedefe benzeyen kapsam dışı olay vardır (toplam 101 olay). İkinci sürüm (K-45) her kural için bir temel komut
ve aynı komutun yalnız bir özelliği değiştirilmiş eşleştirilmiş biçimlerini içerir (parametre sırası, harf, yol, boşluk, kodlama/gizleme,
zincirli komut). Etiketleri aynı program verir; yazar niyetiyle uyuşmayan olay sayıma girmez.

Bu set modele hiçbir aşamada gösterilmez ve aday seçiminde kullanılmaz. Ana sonucu sentetik veriye bağlamamak için gerçek test bölümüne
karıştırılmamış, ikincil ölçüm olarak ayrı raporlanmıştır (Bölüm 8.5). Olaylar yapay zekâ yardımıyla yazıldığı ve alt grup başına olay az
olduğu için sonuçlar betimseldir.

### 5.7.2 Dış doğrulama: OTRF Security Datasets

Splunk dışında bir kaynakta genellemeyi görmek için OTRF Security Datasets (MIT; commit `d9d40ef`) kullanılmıştır (K-48). Seçim yanlılığı
olmasın diye tek tek dosya seçilmemiş; atomik Windows kayıtlarının ve APT3/APT29 bileşik senaryolarının olay arşivlerinin tamamı
alınmıştır. Yalnız Sysmon Event ID 1 olayları kullanılır.

- 2.921 olay, 957 davranış. Komut satırı Splunk geliştirme ya da doğrulama bölümünde birebir geçen 91 davranış çıkarılmış, **866 davranış**
  kalmıştır; bunların 5'i Splunk testinde de vardır.
- Etiketler aynı programla, ölçütleri değiştirilmeden verilmiştir. 17 kuralın 10'unun OTRF'de en az bir hedefi vardır (Tablo 5.2).
- Model OTRF'de yeniden koşulmaz; kayıtlı geçerli kurallar ve hazır SigmaHQ kuralları bu olaylarda çalıştırılır. Ölçüm pySigma
  kullanmayan, ayrı yazılmış bir eşleştiriciyle tekrarlanmış ve davranış sayısı, hedef sayıları ve hazır kuralların TP/FP/FN değerleri
  aynı çıkmıştır (D-11).

OTRF olayları geri bildirimde ve seçimde hiç kullanılmadığı için gerçek bir dış testtir. Ancak hedefli kural sayısı az ve kural başına
hedef çoğunlukla 1–3 olduğu için sonuçları betimseldir; bazı OTRF hedefleri Splunk geliştirme olaylarının yakın kopyasıdır (Bölüm 9).

### 5.7.3 Yeni olay kategorileri

Danışmanın kapsamı genişletme önerisi (Registry, Network Connection, File Event, Service Creation) için Splunk Attack Data'nın
ayrı bir sürümü (commit `1ab5319…`) kullanılmıştır (K-51). Adında Sysmon ya da System geçen, Linux olmayan **530 Windows kayıt dosyasının
tamamı** (7,98 GB) okunmuştur; ilk taslakta konan 50 MB üst sınırı, en gürültülü gerçek zararlı yazılım kayıtlarını dışarıda bıraktığı için
kaldırılmıştır. Kullanılan olaylar Sysmon 12/13/14 (Registry), 3 (ağ bağlantısı), 11 (dosya oluşturma) ve System 7045'tir (hizmet kurulumu);
toplam **80.703 tekil davranış** vardır.

Bölme klasör düzeyinde ve sonuçtan bağımsız yapılmıştır: süreç deneyinde geliştirmede olan klasör geliştirmede kalır; diğerleri klasör
adının özetine göre ayrılır. Sadeleştirilmiş aynı davranış geliştirmede varsa doğrulama ve testten çıkarılır. Hedef tanımları kuraldan
bağımsız yazılmış, kabul ölçütü önceden konmuştur: testte en az 2 klasörden en az 3 farklı hedef davranış ve geliştirmede en az 2 hedef
davranış.

**Tablo 5.4.** Yeni kategorilerde kabul ölçütünü sağlayan davranışlar (etiketlemeden sonra).

| Kod | Davranış | SigmaHQ kuralı | Hedef: geliştirme / doğrulama / test |
|---|---|---|---|
| R1 | Run/RunOnce anahtarlarına program yazma | `registry_set_asep_reg_keys_modification_currentversion` | 12 / 7 / 6 |
| N1 | Kullanıcının yazabildiği klasördeki programın dışarı bağlantısı | `net_connection_win_susp_initiated_uncommon_or_suspicious_locations` | 36 / 31 / 23 |
| F1 | Startup klasörüne dosya yazma | `file_event_win_startup_folder_file_write` | 13 / 8 / 8 |
| F3 | Sistem programı adını taşıyan .exe'yi sistem klasörü dışına yazma | `file_event_win_creation_system_file` | 11 / 6 / 6 |
| S1 | Kullanıcının yazabildiği klasörden hizmet kurma | `win_system_susp_service_installation_folder` | 21 / **0** / 4 |

Kaynak: `sonuclar_loglar/yeni_kategori_etiket.txt` (K-51 beşinci eki). Etiketlemeden önceki aday sayımı ikinci betikle denetlenmiştir
(D-14); etiketlemeden sonraki bu sayılar henüz ikinci betikle yeniden sayılmamıştır.

Önceden konan kurala göre Registry, Network ve Service kategorileri tek davranışla **deneme** niteliğindedir; yalnız File iki davranışlıdır.
Bu yüzden "kategori kapsandı" denmez. S1'in doğrulama bölümünde hedefi olmadığı için tur ve aday seçimi bu kuralda geliştirme F1'iyle
yapılır; geliştirme örnekleri modele gösterildiğinden bu seçim iyimser olabilir. LoRA modelleri yalnız süreç oluşturma verisiyle
eğitildiği için bu kategorilerdeki sonuçları "eğitimde görülmemiş kategori" olarak okunur. Bu etiketler de bağımsız değerlendiricilere
gidecek kör listededir. Bu kategorilerdeki model koşusu (K-56) sürmektedir; sonuçlar denetlendikten sonra Bölüm 8'e eklenecektir.

## 5.8 İnce ayar verisinin kaynağı ve ayrılması

İnce ayar verisi SigmaHQ deposunun süreç oluşturma kurallarından türetilmiştir (Bölüm 4.7; 793 kuraldan 1.957 örnek). Değerlendirmeyle
çakışmayı önlemek için şu kurallar uygulanmıştır (K-37, K-50 eki, K-53):

- Değerlendirmedeki 17 kural ve bunlarla ortak tespit değeri, SigmaHQ kimliği ya da `related` bağlantısı olan **akraba** kurallar eğitimden
  çıkarılmıştır. Gerçek hata örneklerinde bu ölçüt her sürüm çiftinin hem eski hem yeni içeriğine ve 17 kuralın bütün tarihî sürümlerine
  uygulanmış, git'teki ad değişikliği zinciri izlenmiştir.
- Eğitim istemlerinde yalnız geliştirme bölümü olayları kullanılır; doğrulama yalnız kontrol noktası seçimi içindir; test bölümü
  hiçbir eğitim örneğinde yoktur.
- Gerçek hata örnekleri (K-53) SigmaHQ geçmişindeki (eski, yeni) çiftlerinden kurulmuştur: istemde geliştiricinin eski kuralı, cevapta
  onu yeni sürüme çeviren düzenleme listesi. Yalnız yazım değişikliği olan, düzenleme listesine çevrilemeyen ya da geliştiricinin sonradan
  geri aldığı çiftler alınmamış; bir kural zincirinden en çok 2 çift kullanılmıştır. Test kurallarının herhangi bir sürümüne ya da
  görevlerdeki bozuk kurallara metin benzerliği 0,80 ve üstü olan zincir çıkarılmıştır.
- Ayrı bir denetim betiği (D-15), yeni örneklerin hiçbirinde test kuralının, akrabasının ya da ölçüm olaylarının (Splunk doğrulama/test,
  OTRF, varyasyon, yeni kategori) metninin geçmediğini doğrulamıştır.

Aynı denetim, **eski** eğitim setinde iki sızıntı izi bulmuştur: 26 eğitim kuralı test kurallarının tarihî sürümleriyle değer paylaşır ve
iki OTRF olay metni eğitim istemlerinde geçer. Eski set Kasım modellerinin eğitildiği set olduğu için değiştirilmemiş, bu durum sınırlılık
olarak kaydedilmiştir (Bölüm 9). Ayrıca taban modellerin SigmaHQ'nun herkese açık kurallarını ön eğitimde görmüş olması dışlanamaz; bu
risk özellikle 3b'de ve referans modelde önemlidir.

## 5.9 Özet: hangi veri nerede kullanıldı

**Tablo 5.5.** Veri kullanım matrisi (✓ kullanılır, — kullanılmaz).

| Veri | Örnek / geri bildirim | Tur ve aday seçimi | İnce ayar | Nihai ölçüm |
|---|:---:|:---:|:---:|:---:|
| Splunk geliştirme | ✓ | — | ✓ (istemler) | — |
| Splunk doğrulama | — | ✓ | ✓ (kontrol noktası) | — |
| Splunk test | — | — | — | ✓ (ana sonuç) |
| Varyasyon seti | — | — | — | ✓ (ikincil) |
| OTRF | — | — | — | ✓ (dış test) |
| Yeni kategoriler | ✓ (kendi geliştirme bölümü) | ✓ (S1'de geliştirme) | — | ✓ (kendi test bölümü) |
| SigmaHQ geçmişi | — | — | ✓ (gerçek hata örnekleri, K-53) | ✓ (3b görevleri) |

İki kaynak hem eğitimde hem ölçümde geçer, ama farklı kurallarla: SigmaHQ geçmişindeki çiftler eğitimde yalnız değerlendirme kuralları ve
akrabaları dışındaki kurallardan, 3b görevlerinde ise yalnız 17 değerlendirme kuralının eski sürümlerinden alınmıştır.
