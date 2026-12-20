# 4. Önerilen Çerçeve (Proposed Framework)

<!-- Taslak 1, 20.12.2026. Yöntem tanımıdır; sonuç sayısı içermez. Dayanak: kodlar/yeni_deney/deney.py, kodlar/hat/{istem,duzenleme,
     degerlendir,model,model_claude}.py, kodlar/ince_ayar/egit_kaggle.py, belgeler/Ince_Ayar_Plani.md, Tekrarlanabilirlik.md,
     KARARLAR.md (K-21, K-22, K-37, K-40, K-52, K-53), arka_plan/KARAR_KAYDI.md (K-21, K-22 gerekçesi).
     Şekil 4.1: kodlar/analiz/sekil_4_1_akis.py. -->

Bu bölüm, Bölüm 3'te tanımlanan iki görevi çalıştıran ve ölçen hattı anlatır. Hat dört katmandan oluşur: (i) kuraldan bağımsız
etiketlenmiş olaylar ve bölümler, (ii) modele giden istem ve modelin çıktı biçimi, (iii) geçerlilik denetimi, (iv) olaylar üzerinde
çalıştırarak değerlendirme ve geri bildirim döngüsü. İnce ayarlı modeller aynı hatta, taban modellerin yerine konarak kullanılır;
hattın kendisi değişmez. Şekil 4.1 bütün akışı gösterir.

![Şekil 4.1](sekiller/sekil_4_1_akis.png)

*Şekil 4.1. Sistem ve deney akışı. Mavi kutular veri, turuncu kutular model ve görevler, yeşil kutu geçerlilik denetimi, gri kutular
test grupları ve ölçümdür. Kesikli ok geri bildirim döngüsüdür; döngüye yalnız geliştirme bölümündeki hatalar girer.*

## 4.1 Tasarım ilkeleri

Hat üç ilkeye göre kuruldu:

1. **Başarı, kuralın kendisinden bağımsız ölçülür.** Bir olayın "hedef" ya da "kapsam dışı" olduğu, önceden yazılmış bir hedef davranış
   tanımına göre ve kuralın o olayla eşleşip eşleşmediğine bakılmadan belirlenir (Bölüm 5). Böylece TP, FP ve FN sayıları, kuralın
   davranışını yine kuralın kendisiyle karşılaştıran döngüsel bir ölçüm olmaktan çıkar.
2. **Geçerlilik ile doğruluk ayrı ölçülür.** Bir çıktı önce geçerlilik denetiminden geçer; yalnız geçerli kurallar olaylar üzerinde
   çalıştırılır. Geçersiz çıktının nasıl sayılacağı önceden sabitlenmiştir (ölçüt A, B, G; Bölüm 3.6).
3. **Test bölümü modelden yalıtılır.** Örnek olaylar ve geri bildirim yalnız geliştirme bölümünden gelir; birden çok aday varsa seçim
   doğrulama bölümünde yapılır; test bölümü yalnız nihai ölçümde kullanılır. İnce ayar verisinden değerlendirmedeki kurallar ve onlarla
   aynı değerleri paylaşan kurallar çıkarılır (Bölüm 4.6).

## 4.2 Model arabirimi

Yerel modeller Ollama üzerinden, 4 bit nicemlenmiş (Q4_K_M) olarak çalıştırılır. Bütün koşularda aynı üretim ayarları kullanılır:
sıcaklık 0,7, bağlam penceresi 8.192 belirteç, yanıt üst sınırı 1.500 belirteç ve her çağrı için sabit bir tohum (görev kimliği ve tekrar numarasından SHA-1 ile türetilir). Sıcaklık bilerek sıfır
yapılmadı: her görev 3 tekrarla koşulur ve tekrarlar arasındaki değişkenlik de sonuçların parçasıdır. Sabit tohumlar sayesinde aynı model ve sürümle koşu yinelenebilir.

Güçlü referans model (Claude Sonnet 5.5) aynı hatta ayrı bir istemci ile bağlanır. Her çağrı belleksizdir (önceki çağrıları görmez),
araç kullanımı kapalıdır ve model yalnız istemdeki metni görür. İstem, çıktı biçimi, geçerlilik denetimi ve ölçüm yerel modellerle
birebir aynıdır; yalnız model değişir.

## 4.3 Görev 1: sıfırdan üretim

Model, tespit amacını (hedef davranışın İngilizce özeti) ve kullanılabilecek log alanlarını (Image, OriginalFileName, CommandLine,
ParentImage, ParentCommandLine, User) alır ve tek bir Sigma kuralını YAML olarak yazar. Üç koşul vardır:

- **Açıklama:** yalnız amaç ve alanlar.
- **Örnekli:** ek olarak geliştirme bölümünden en çok 5 hedef ve 5 kapsam dışı olay.
- **Döngü:** en çok 3 tur: 1. tur örnekli koşulun çıktısıdır (aynı tohum), ardından en çok 2 tur geri bildirim gelir. Her geri bildirim turunda modelin önceki kuralı, geliştirme olaylarında kaçırdığı hedefler (FN)
  ve yanlışlıkla yakaladığı kapsam dışı olaylar (FP) gösterilir.

Örnek gösterilen istemlerde modelden olay metinlerini aynen listelememesi, aynı davranışın görülmemiş biçimlerine genelleyen bir kural
yazması istenir. Modelin buna uyup uymadığı "örnek kopyalama" ölçütüyle ayrıca izlenir (Bölüm 3.6).

## 4.4 Görev 2: onarım ve düzenleme listesi

Onarımda model kuralı baştan yazmaz; mevcut kurala uygulanacak bir **düzenleme listesi** verir. Liste JSON biçimindedir ve sekiz işlemle
sınırlıdır:

| İşlem | Ne yapar |
|---|---|
| `add_value`, `remove_value` | Bir seçimdeki alana değer ekler ya da çıkarır |
| `set_field`, `remove_field`, `rename_field` | Bir alanı (değiştiricisiyle birlikte, ör. `CommandLine|contains`) yeniden tanımlar, siler ya da yeniden adlandırır |
| `add_selection`, `remove_selection` | Yeni bir seçim bloğu ekler ya da bir bloğu siler |
| `set_condition` | Koşul ifadesini (ör. `selection and not filter`) değiştirir |

Liste en çok 10 düzenleme içerir ve başında kısa bir gerekçe bulunur. Modelin çıktısı, yerel modellerde Ollama'nın biçim parametresine
verilen bir JSON şemasıyla bu yapıya zorlanır. Düzenlemeler mevcut kurala kodla uygulanır; uygulanamayan bir düzenleme (ör. var
olmayan bir seçime değer eklemek) hata sayılır ve hata mesajıyla yeniden istenir.

Bu biçimin seçilme nedeni ön denemelerdir. Küçük bir model 40–60 satırlık bir kuralı baştan yazdığında, değiştirmesi gerekmeyen satırları
da bozuyordu; geçerlilik düşüyor ve F1 bozuk kuralın altında kalıyordu (KARAR_KAYDI K-21). Düzenleme listesi bu riski ortadan kaldırır:
dokunulmayan her şey olduğu gibi kalır ve modelin hangi değişikliği yaptığı açıkça kaydedilir. Reddedilen seçenek, kuralın tamamını
yeniden yazdırmaktı. Bu tercihin bir bedeli de vardır: sekiz işlemle ifade edilemeyen bir düzeltme (ör. kuralın yapısını kökten değiştiren
bir yeniden yazım) modelin erişiminin dışındadır. Bu sınır Bölüm 9'da ele alınır.

Onarımın iki koşulu vardır:

- **Amaç:** model bozuk ya da hatalı kuralı ve tespit amacını görür.
- **Geri bildirim:** ek olarak, kuralın geliştirme olaylarındaki en çok 5 FP ve 5 FN örneği gösterilir. Düzenleme uygulandıktan sonra
  yeni kural geliştirme olaylarında yeniden çalıştırılır; hata kalmışsa yeni FP/FN örnekleriyle bir tur daha istenir. En çok 3 tur
  yapılır; geliştirmede hata kalmazsa döngü erken biter.

Modele kuralın yalnız `title`, `logsource` ve `detection` alanları gösterilir; kimlik, açıklama, referanslar ve yazar bilgisi çıkarılır.
Böylece model kuralı SigmaHQ kimliğinden tanıyıp ezberden doğru sürümü yazamaz. Başlık kalır, bu yüzden ezber riski tümüyle
kaldırılmış değildir (Bölüm 9).

## 4.5 Geçerlilik denetimi

Üretilen ya da düzenlenen her kural, olaylar üzerinde çalıştırılmadan önce dört adımlı bir denetimden geçer:

1. **Yinelenen anahtar:** YAML'da aynı anahtarın iki kez yazılması (ayrıştırıcının sessizce birini silmesine yol açar) reddedilir.
2. **Yapısal denetim:** YAML ayrıştırılabilmeli; `title`, `logsource` ve `detection` bulunmalı, `detection` bir `condition`
   içermelidir.
3. **sigma check:** pySigma'nın resmî doğrulayıcısı.
4. **Dönüşüm:** kural pySigma'nın SQLite arka ucuyla bir sorguya çevrilebilmelidir.

Bir adımda takılan çıktı için hata mesajı modele gösterilir ve en çok 2 kez yeniden istenir. Üç denemenin hiçbiri geçerli değilse çıktı
geçersiz sayılır. Geçerlilik oranı, en az bir geçerli aday kural üreten denemelerin oranıdır (son tur geçersiz olsa da önceki geçerli aday seçilir). Bu denetim "kural çalışır mı" sorusunu cevaplar; "kural
doğru davranışı yakalar mı" sorusu ancak bir sonraki adımda, olaylarla cevaplanır.

## 4.6 Değerlendirme ve aday seçimi

Geçerli kural, pySigma (2.0.1) ve SQLite arka ucu (2.1.1) ile bir SQL sorgusuna çevrilir ve etiketli olayların bulunduğu bir SQLite
tablosunda çalıştırılır. Eşleşen olaylar etiketlerle karşılaştırılır: hedef olaylardan eşleşenler TP, eşleşmeyenler FN; kapsam dışı
olaylardan eşleşenler FP sayılır. Bu sayım her bölüm için ayrı yapılır.

Geri bildirim döngüsünde her tur bir aday kural üretir. Hangi adayın nihai çıktı olacağı **doğrulama** bölümündeki F1'e göre seçilir
(eşitlikte erken tur); test bölümündeki F1 seçimi etkilemez. Doğrulamada hedefi olmayan kuralda F1, yanlış alarm veren aday için 0,
hiçbir olay yakalamayan aday için tanımsızdır; kod tanımsızı en düşük sayar, bu yüzden bu durumda yanlış alarm veren aday kayırılır. Bu üç
kuralda (Bölüm 5.4) 2.065 geçerli denemenin 5'inde seçim en erken geçerli turdan farklıdır; sınırlılık Bölüm 9'da verilir. Seçilen adayın test bölümündeki TP, FP ve FN sayıları kayda geçer ve bütün
ölçütler bu sayılardan hesaplanır (Bölüm 3.6). Her deneme; istemi, ham model yanıtını, düzenleme listesini, geçerlilik hatalarını ve
her bölümdeki sayıları içeren bir satır olarak kayıt dosyasına yazılır. İstatistik ve denetim betikleri yalnız bu kayıtlardan okur.

## 4.7 İnce ayar (QLoRA)

İnce ayar, taban modelin yerine aynı hatta konan bir LoRA adaptörü üretir. Eğitim ayarları bütün modellerde aynıdır:

| Ayar | Değer |
|---|---|
| Yöntem | QLoRA (taban 4 bit), Unsloth |
| LoRA | r = 16, alpha = 16, dropout 0; dikkat ve MLP projeksiyonlarının hepsi |
| Eğitim | 2 epok, öğrenme oranı 2·10⁻⁴ (doğrusal, 10 ısınma adımı), etkin yığın 8 (2 × 4), AdamW 8 bit |
| Dizi uzunluğu | 4.096 belirteç |
| Kontrol noktası | doğrulama kaybı en düşük nokta |
| Tohum | 20261128 |
| Dışa aktarma | GGUF, Q4_K_M; Ollama'ya taban modelle aynı biçimde yüklenir |

**Eğitim verisi.** Örnekler SigmaHQ deposunun Windows süreç oluşturma kurallarından türetildi. Değerlendirmede kullanılan kurallar, önceki
çalışmadaki kurallar, bunlarla aynı tespit değerini ya da `related` kimliğini paylaşan kurallar ve istemdeki alan listesi dışına çıkan
kurallar çıkarıldı. Kalan 793 kuraldan iki görevin bütün koşullarını kapsayan 1.957 örnek kuruldu: üretim (açıklama, örnekli, döngü),
onarım (amaç, geri bildirim) ve hiçbir değişiklik gerektirmeyen doğru kurallar (boş düzenleme listesi). Onarım örneklerindeki bozuk
kurallar, 1. test grubundaki beş kontrollü bozma türüyle üretildi; cevap, bozmayı geri alan düzenleme listesidir. Örneklerdeki olaylar
yalnız geliştirme bölümünden alındı. Bu set "sentetik" LoRA modellerini (Llama-LoRA, Phi-LoRA) eğitti.

**Gerçek hata örnekli setler (K-53).** Sentetikten gerçeğe aktarımı sınamak için SigmaHQ geçmişindeki geliştirici düzeltmelerinden de
örnek türetildi: istemde bir kuralın eski sürümü, cevapta onu yeni sürüme çeviren düzenleme listesi bulunur. Yalnız adlandırma ya da
yazım değişiklikleri, sonradan geri alınan değişiklikler ve sekiz işlemle ifade edilemeyen yapılar alınmadı; test kurallarına metin
benzerliği yüksek olan zincirler çıkarıldı. Bu örnekler raporda "geliştirici düzeltmesinden türetilen örnek" diye anılır, çünkü her biri
kanıtlanmış bir hata değildir. Llama 3.1 8B üç setle, aynı ortamda ve aynı ayarlarla yeniden eğitildi:

| Model | Eğitim seti | Amaç |
|---|---|---|
| gerçek örneksiz | yalnız sentetik set | aynı ortamda karşılaştırma tabanı |
| gerçek örnekli (`v1_boyu`) | sentetik ve gerçek örneklerden, sentetik setle aynı boyutta tabakalı alt küme | gerçek örneklerin etkisi, boyut sabit |
| tam | sentetik setin tamamı ve gerçek örneklerin tamamı | boyut etkisi |

Ana karşılaştırma gerçek örnekli − gerçek örneksiz farkıdır; iki set aynı boyutta olduğu için fark, eğitim verisinin türüne bağlanabilir.
Tam − gerçek örnekli farkı boyutun etkisini gösterir. Karşılaştırmalar ve Holm aileleri eğitimden önce yazıldı (K-53).

## 4.8 Hattın denetlenebilirliği

Her sayının yeniden üretilebilmesi için hat üç ek önlem içerir. Birincisi, sonuçlar bir sonuç tablosundan değil, deneme düzeyindeki
kayıtlardan hesaplanır ve kayıtlarda modele gösterilen istemin tamamı bulunur; test olaylarının istemlere sızmadığı bu kayıtlardan
denetlenebilir. İkincisi, her koşunun sayıları deney kodunu kullanmayan ayrı denetim betikleriyle kayıtlardan yeniden
hesaplandı; OTRF ölçümü ayrıca pySigma kullanmayan, ayrı yazılmış bir eşleştiriciyle tekrarlandı (Bölüm 6). Üçüncüsü, kod, sürümler, model özetleri (digest) ve tohumlar tekrarlanabilirlik listesinde
toplandı (Ek).
