# 9. Geçerliliğe Yönelik Tehditler (Threats to Validity)

<!-- Taslak 1, 20.12.2026. Her madde karar kaydındaki ilgili karara dayanır (K-numaraları parantez içinde). Sayılar denetlenmiş
     çıktılardan: istatistik_k53.txt (D-17), K-30/K-46 sınırlılık notu, D-15, D-22, KARARLAR K-53, K-54 eki, K-56 eki 3. -->

Bu bölüm sonuçların hangi koşullarda yanlış ya da genellenemez olabileceğini toplar. Tehditler dört başlıkta verilir: yapı geçerliliği
(ölçtüğümüz şey ölçmek istediğimiz şey mi), iç geçerlilik (gözlenen fark iddia ettiğimiz nedene mi bağlı), dış geçerlilik (sonuç başka
kurallara, verilere ve modellere taşınır mı) ve sonuç geçerliliği (istatistik çıkarım doğru mu). Her tehdit için alınan önlem ve kalan
risk birlikte yazılmıştır.

## 9.1 Yapı geçerliliği

**Etiketlerin güvenilirliği.** Tespit doğruluğu, olayların kuraldan bağımsız olarak "hedef" ya da "kapsam dışı" diye etiketlenmesine
dayanır (Bölüm 5.4). Etiket tanımları yapay zekâ yardımıyla yazıldı ve etiketler yazar tarafından elle kontrol edilip onaylandı.
Danışmanın zorunlu tuttuğu bağımsız çift etiketleme için kör değerlendirme listeleri hazırlanıp değerlendiricilere verildi; bu tezin
yazıldığı tarihte değerlendirici dosyaları sonuçlanmadığından **değerlendiriciler arası uyum verilmemiştir** ve bütün F1 değerleri yazar
onaylı etiketlere dayanır (K-49 eki). Etiket hatası iki yönde etki eder: hedef sayılması gereken bir olayın kapsam dışı sayılması
kuralın FP'sini, tersi FN'sini şişirir. Etiketi değişen görevler, çift etiketleme sonuçlanınca yeniden ölçülecektir.

**Etiket davranışa verilir, niyete değil.** Bir olay, tek satırdan niyet anlaşılamayacağı için davranışına göre etiketlenir (ör.
`net user /add` her durumda hedeftir). Bu, değerlendiricinin de yalnız satırı gördüğü koşulla tutarlıdır; ama bazı "hedef" olaylar
gerçek bir SOC'de meşru sayılabilir.

**Referans modelin etiketlerle ilişkisi.** Etiket tanımlarının yazımında ve projenin kodunda bir Claude modeli kullanıldı; referans model
de Claude ailesindendir. Referansın yüksek sonucu (Bölüm 7.7) bu nedenle görevin çözülebilirliğinin değil, etiket tanımına yakınlığın bir
üst sınır göstergesi olarak okunmalıdır (K-52).

**Ölçüt seçimi.** Geçersiz çıktının nasıl sayılacağı sonucu belirgin biçimde değiştirir (Bölüm 7.5). Birincil ölçüt A'da geçersiz
düzeltme başlangıç kuralını korur; bu yüzden hiç geçerli çıktı üretmeyen bir model, iyi bir başlangıç kuralında yüksek puan alabilir (ör.
3a'da Phi ve Gemma 0,906). Bu tehdit için bütün sonuçlar geçerlilik oranı ve B ölçütüyle birlikte verildi; B ve A'nın aynı yönü gösterdiği
iddialar daha güvenilirdir.

**"Gerçek hata" kavramı.** 3b ve K-53'teki gerçek örnekler, SigmaHQ geliştiricisinin bir kuralı sonradan değiştirdiği durumlardan
türetildi. Yeni sürüm kusursuz varsayılamaz ve değişikliklerin bir kısmı hata onarımı değil kapsam genişletmesidir (K-53). Bu yüzden bu
örnekler "geliştirici düzeltmesinden türetilen örnek" diye anıldı. 3b ayrıca bugünkü sürümün daha iyi olduğu durumlardan seçildiği için
gerçek hataların temsilî bir örneklemi değildir (K-50 eki).

**Sentetik bozmaların temsil gücü.** Kontrollü bozmalar beş, görülmeyen bozmalar altı türle sınırlıdır ve bir programla üretilmiştir.
Gerçek kural hataları çoğu zaman birden çok değişiklik gerektirir (Tablo 7.5'teki karma 3b hataları). "Görülmeyen tür" sonucu bu altı
türün dışına genellenemez.

## 9.2 İç geçerlilik

**2. grup K-53 modelleri için tam anlamıyla görülmemiş değildir.** Geliştirici düzeltmelerinden türetilen eğitim örnekleri arasında
2. gruptaki türlere benzeyen düzenlemeler vardır (91 operatör değişimi, 5 alan değişimi ve silme işlemleri; K-53). Yapay bozmanın
kendisi görülmedi, ama benzer düzeltmeler görüldü. Bu yüzden "görülmeyen türe genelleme" iddiası yalnız sentetik LoRA modelleri için
kurulur; gerçek örnekli modelin 2. gruptaki kazancı "benzer düzeltmelerden aktarım" olarak yorumlanmalıdır (Bölüm 7.3).

**Ölçüm ortamı.** Ana deneyde 1. grup ve 3a yerelde (RTX 3050), 2. grup ve 3b Kaggle'da (T4) ölçüldü. Her onaylayıcı karşılaştırmanın iki
tarafı aynı ortamdadır ve ortam eşitliği kayıtlardan denetlendi (K-47 eki); ama gruplar arasındaki mutlak farkların bir kısmı ortamdan
gelebilir. Yeni kategorilerde Llama çifti Colab'da, Phi çifti Kaggle'da ölçüldü; aileler arası karşılaştırma bu nedenle yapılmadı.

**Eğitim tekrarının değişkenliği.** Her eğitim ayarı bir kez, tek tohumla eğitildi; eğitim tohumu değişkenliği ölçülmedi (K-53). Bunun
için kaba bir gösterge vardır: aynı sentetik veriyle Kasım'da Colab'da ve Aralık'ta Kaggle'da iki kez eğitilen Llama modelleri 2. grupta
birbirine yakındır (fark amaç −0,014, geri bildirim −0,023), 3b amaç koşulunda −0,041'dir (betimsel). Gerçek örnekli − gerçek örneksiz
farkları (2. grupta +0,091 ve +0,097) bu aralığın birkaç katıdır; ama tek eğitimden gelen bir farkın bir kısmının tohumdan kaynaklanma
olasılığı dışlanamaz.

**Eğitim boyutu ve adım sayısı.** Ablasyon setlerinin boyutları farklı olduğundan eğitim adım sayıları da farklıdır. Bir bileşenin
çıkarılmasının etkisi, veri miktarındaki azalmanın etkisiyle karışabilir; %50 ve %25 setleri bu ikinci etkiyi okumak için eklendi
(Bölüm 8.1).

**Aday seçimi.** Geri bildirim döngüsünde nihai aday doğrulama F1'iyle seçilir. Doğrulamada hedefi olmayan üç kuralda bu kural yanlış
alarm veren adayı kayırır (Bölüm 4.6). Kayıtlardan sayıldığında bu durum, ilgili üç kuralın 2.065 geçerli denemesinin 5'inde seçimi
değiştirmiştir (%0,24); sonuçlar yeniden hesaplanmadı (K-30/K-46 sınırlılık notu).

**Sızıntı.** Test bölümündeki olaylar hiçbir istemde gösterilmez; bu, her koşunun kayıtlarından bağımsız olarak denetlendi (ör. D-22'de
yalnız test bölümünde geçen 607 komut satırı istemlerde arandı ve gerçek bir eşleşme bulunmadı; D-23'te yeni kategori istemlerindeki
9.275 olay bloğunun hepsinin geliştirme bölümünden geldiği doğrulandı). Kalan iki sızıntı riski şunlardır: eski eğitim
setindeki 26 kural, test kurallarının **tarihî** sürümleriyle en az bir tespit değeri paylaşır (bugünkü sürümlerle paylaşmaz); ve iki
OTRF olayının metni eski eğitim setinin istemlerinde de geçer (D-15). Eski set sabit tutulduğu için bu örnekler çıkarılmadı.

**Yakın kopyalar.** Birebir tekrar eden komutlar bölümler arasından çıkarıldı (Bölüm 5.2), ama yazımı çok benzeyen davranışlar kaldı:
test bölümündeki 149 hedef davranışın 108'inin (%72) geliştirme bölümünde kelime kümesi benzerliği (Jaccard) 0,8 ya da üstü olan bir
karşılığı vardır; 53'ü metin normalleştirildiğinde birebir aynıdır. Bu yakın kopyalar birkaç kuralda toplanır
(`csc_susp_dynamic_compilation` 89 hedefin 89'u, `powershell_encode` 16'nın 15'i, `powershell_base64_invoke` 13'ün 13'ü); öteki kuralların
çoğunda hiç yoktur. Etkileri, yakın kopyası olan test hedefleri çıkarılarak yeniden ölçüldü (bu ölçümde düzeltmede yalnız geçerli
çıktılar, üretimde geçersiz = 0 kullanıldı; karşılaştırma aynı kurallar üzerindedir). Sentetik Llama-LoRA'nın 1. gruptaki değeri
0,703'ten 0,680'e, taban Llama'nınki 0,208'den 0,201'e indi; LoRA ile taban arasındaki fark büyük ölçüde korunur. Sonuçlar yakın
kopyalarla açıklanamaz, ama bunların görevi bir miktar kolaylaştırdığı da dışlanamaz (D-25).

**Eğitim kurallarının test kurallarına benzerliği.** İnce ayar verisi 793 SigmaHQ kuralından kuruldu; test kurallarıyla aynı tespit
değerini ya da `related` kimliğini paylaşan 245 akraba kural çıkarıldı (Bölüm 4.7). Her test kuralının eğitimdeki en yakın komşusu,
tespit değerleri ve kural metni üzerinden kosinüs benzerliğiyle ölçüldü. Ortanca benzerlik 0,28'dir (tespit değerlerinde en büyük
0,85, `net_user_add`); çıkarılan akraba kurallarla ortanca 0,47'dir (en büyük 0,99), eğitim kurallarının kendi aralarında 0,42'dir.
Yani çıkarma işlemi en benzer kuralları ayıklamış, test kuralları eğitim setine ortalama bir eğitim kuralının birbirine olduğundan daha
az benzer kalmıştır. Bu ölçü yazım ve değer benzerliğidir, anlamsal bir gömme benzerliği değildir. ATT&CK etiketlerine göre her test
kuralının tekniğini taşıyan 1–48 eğitim kuralı vardır (yalnız birebir etiket eşleşmesi sayıldığı için alt sınırdır); eğitim seti test
kurallarının saldırı tekniklerini kapsar, ama aynı kuralları içermez.

**Ön eğitim sızıntısı.** SigmaHQ kuralları herkese açıktır; hem yerel modeller hem referans model bu kuralları ön eğitimde görmüş
olabilir. 3b'deki eski ve yeni sürümler de açık depodadır. Bu tehdit, özellikle referans modelin 3b'deki yüksek sonucunda (0,961)
dikkate alınmalıdır. Bunun için yerel modellerin 3b çıktılarında bugünkü SigmaHQ sürümünün aynen yazılıp yazılmadığı ayrıca sayıldı (ezber
ölçüsü, K-50 eki): beş modelin hiçbir geçerli çıktısının tespit bölümü bugünkü sürümle birebir aynı değildir. Referans modelde bu
ölçü yapılmadı.

**Plandan sapmalar.** Bütün aileler ölçümden önce yazıldı, üç istisnayla: K-44 aileleri eski (Kasım) sonuçlar görüldükten sonra ama bu
tezdeki yeniden hesaptan önce yazıldı; K-54 eki ve K-56 eki 3 eksik veri nedeniyle (sonuç görülmeden) analizi daralttı. Ayrıca hata türü tablosunun (Tablo 7.5) ve Şekil
7.2'nin sunumu sonuçlar görüldükten sonra, danışman denetimi üzerine önceden yazılmış tanımlara döndürüldü (sunum sapması; test
eklenmedi). Hepsi karar kaydında tarihli "plandan sapma" olarak işaretlidir. Geliştirme kapısı (Bölüm 8.4) önceden yazılmış ama sonuçlar
bilinirken hesaplanmış keşifsel bir analizdir.

## 9.3 Dış geçerlilik

**Tek veri kaynağı ve tek olay türü.** Ana olaylar Splunk Attack Data'daki Atomic Red Team koşularının Sysmon süreç oluşturma kayıtlarıdır
(Bölüm 5.1). Bu olaylar bir laboratuvar ortamında üretilmiştir; gerçek kurum ağlarındaki meşru etkinliğin çeşitliliğini tam yansıtmaz.
Bu tehdide karşı iki önlem alındı: OTRF Security-Datasets olaylarında dış doğrulama (Bölüm 7.2; 8 ölçülebilir kural, betimsel) ve dört
yeni olay kategorisinde deneme (Bölüm 8.3). OTRF'de yeni kategoriler için ek ölçüm yapılamadı. İndirilen Splunk Attack Data deposunun
commit'i kaydedilmemiştir; veri, havuz dosyasının özetiyle sabitlenmiştir.

**Kural kapsamı.** Ana deney 17 SigmaHQ kuralıyla, yalnız Windows süreç oluşturma kategorisinde yapılmıştır; onaylayıcı testler 12 ve
16 kurala dayanır. Yeni kategoriler (kayıt defteri, ağ bağlantısı, dosya olayı, servis kurulumu) 5 kuralla sınırlıdır ve kategori başına
1–2 kural içerdiği için "kapsandı" değil, "denendi" olarak raporlanmıştır.

**Model kapsamı.** Yerel modeller 1B–12B aralığındadır ve 4 bit nicemlenmiştir. Boyut deneyi tek bir aileyle (Gemma 3) yapılmıştır ve
aile içinde de yalnız parametre sayısı değişmez (Bölüm 6.1). Ablasyon yalnız Llama 3.1 8B'de yapılmıştır. Sonuçlar daha büyük açık
modellere ya da başka nicemleme düzeylerine doğrudan taşınamaz.

**Yapılmayan ölçümler.** K-53'te planlanan çok turlu onarım döngüsü (kalan FP/FN'yi yeniden gösterme) için ayrıntılı ek yazılmadı ve
model koşusu gerektirdiği için koşulmadı; geri bildirim mekanizması olarak yalnız geliştirme kapısı, kayıtlardan keşifsel olarak
hesaplandı (Bölüm 8.4). OTRF'de yeni kategoriler için ek ölçüm de yapılamadı.

**Eksik kalan ölçümler.** Üç ölçüm, önceden yazılan kurallara göre raporlanmadı ya da daraltıldı: (i) rank 8 ve rank 32 ablasyonları
Kaggle süresine sığmadı (K-55); (ii) Gemma 3 12B'nin 3b koşusu 107/108'de durdu, 12B için 3b raporlanmadı (K-54 eki); (iii) Gemma 3
4B'nin yeni kategori koşusu bir kayıt yazım hatası nedeniyle 18/141'de durdu ve **ölçülemedi**; yeni kategorilerde yalnız Llama ve Phi
aileleri ölçüldü (K-56 eki 3). Bu eksiklerin hiçbiri onaylayıcı bir testi etkilemez; ama ilgili betimsel sorulara (12B'nin gerçek
hatalardaki davranışı, üçüncü ailenin yeni kategorilerdeki davranışı) cevap verilememiştir.

**Yazılım bileşimi.** Bütün koşular resmî olarak desteklenmeyen bir sürüm bileşimiyle (sigma-cli 3.1.0 ve pySigma 2.0.1) yapıldı. Kural
çevirisi SQLite arka ucuyla yapıldığı için bir SIEM ürünündeki davranıştan (ör. büyük-küçük harf duyarlılığı) ayrılabilir; OTRF ölçümü
pySigma kullanmayan ayrı bir eşleştiriciyle tekrarlanarak bu risk kısmen sınandı.

## 9.4 Sonuç geçerliliği

**İstatistik gücü.** Birim kural olduğundan örneklem küçüktür (12–16 kural). Kesin Wilcoxon testinde sıfır farklar çıkarıldığı için az
sayıda sıfırdan farklı kuralla elde edilebilecek en küçük p değeri büyüktür (ör. 4 kuralda 0,125); bu, bazı büyük ama az kurala dayanan
farkların anlamlı çıkamamasına yol açar (ör. Phi-LoRA 3a). Holm düzeltmesi tutucudur; anlamlılık sınırının hemen üstünde kalan sonuçlar
(ör. Phi-LoRA − Phi, 1. grup, Holm p = 0,070; kontrollü bozmasız − tam, Holm p = 0,064) "anlamlı değil" diye raporlandı. Tersine,
anlamlı çıkan bazı testler sınıra yakındır (ör. 12B − 4B için 0,048 ve 0,043) ve tek başına güçlü kanıt sayılmamalıdır.

**Küçük gruplar.** 3a ve 3b birlikte iyileşmenin görülebileceği yalnız 12 ölçülebilir kural (6 + 6) verir; yeni kategoriler 5 kural,
OTRF 8 kural içerir. 3a'daki LoRA − taban farkları K-44 ailesinde test edildi ama 6 kuralla güç çok düşüktür; öteki bu gruplar için
onaylayıcı test tanımlanmadı ve bootstrap güven aralıkları az sayıda kuralda kararsızdır. Bu yüzden
"gerçek hatalara aktarım" sorusunun (AS3) cevabı betimseldir ve bu tezdeki en zayıf kanıta dayanan sonuçtur.

**Çok sayıda karşılaştırma.** Tezde onaylayıcı aileler dışında çok sayıda betimsel karşılaştırma verilmiştir. Bunlar yorumda yalnız
onaylayıcı sonuçlarla aynı yönü gösterdiklerinde destekleyici olarak kullanıldı; tek başına bir betimsel farka dayanan iddia yapılmadı.

**Sayıların doğruluğu.** Her koşunun sayıları bağımsız denetim betikleriyle kayıtlardan yeniden hesaplandı ve tablolardaki her hücre
denetlenmiş çıktılarla karşılaştırıldı (Bölüm 6.6). Bu, hesap hatası riskini azaltır ama etiket ya da tasarım kaynaklı hataları gidermez.
