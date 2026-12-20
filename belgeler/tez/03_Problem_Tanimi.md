# 3. Problem Tanımı (Problem Formulation)

<!-- Taslak 1, 19.12.2026. Bu bölüm yöntem tanımıdır; sonuç sayısı içermez. Dayanak: Hocanin_Son_Notu_Kapsam.pdf, KARARLAR.md (K-05, K-21,
     K-22, K-29, K-44, K-46, K-50), Olcut_Tanimlari.md, kodlar/yeni_deney/deney.py. -->

Bu bölüm, tezde ele alınan iki görevi, bir kuralın "geçerli" ve "doğru" sayılma koşullarını ve değerlendirmede kullanılan ölçütleri
biçimsel olarak tanımlar. Bölümün temel ayrımı şudur: Bir kuralın SIEM'e yüklenebilmesi (geçerlilik) ile hedef davranışı yakalayıp kapsam
dışı olayları dışarıda bırakması (tespit doğruluğu) ayrı özelliklerdir ve ayrı ölçülür.

## 3.1 Temel kavramlar ve gösterim

- **Olay kümesi.** $E$, Windows günlüklerinden alınmış tekil olaylardır. Ana deneyde olaylar Sysmon süreç oluşturma (Event ID 1) kayıtlarıdır.
  Her olay bir alan–değer eşlemesidir (ör. `Image`, `CommandLine`, `ParentImage`, `User`). Aynı davranışın (bölüm, program yolu, komut satırı)
  yinelenen kopyaları tek olay sayılır.
- **Bölümler.** $E$ üç ayrık bölüme ayrılır: geliştirme $E_{gel}$, doğrulama $E_{doğ}$ ve test $E_{test}$. Bölme kaynak klasör düzeyinde ve
  sonuçtan bağımsız yapılmıştır; aynı davranış iki bölümde bulunmaz (Bölüm 5).
- **Kural.** $r$, bir Sigma kuralıdır: `title`, `logsource` ve `detection` alanlarından oluşan bir YAML belgesi. $\mathrm{eşleşme}(r, E) \subseteq E$,
  kuralın pySigma ile SQL'e çevrilip olaylar üzerinde çalıştırılmasıyla eşleşen olaylardır.
- **Tespit amacı.** $a_k$, kural $k$'nin neyi yakalaması gerektiğini anlatan kısa İngilizce metindir. Amaç, hedef davranışı ve kapsam dışı
  sayılan yakın davranışları tanımlar; kuralın tespit değerlerini (bayraklar, dizgi listeleri) içermez.
- **Etiket.** Her kural $k$ için her olay $e \in E$ ya **hedef** ($e \in H_k$) ya da **kapsam dışı** olarak etiketlenir. Etiket yalnız olayın
  alanlarına ve amacın davranış tanımına göre verilir; herhangi bir kuralın o olayla eşleşip eşleşmediğine bakılmaz. Komut yorumlayıcısının
  başka bir programı başlatmaktan ibaret olan "sarmalayıcı" olaylar ölçüme girmez. Bu ilke, ölçülen değerin "SigmaHQ kuralına benzerlik" değil
  gerçek tespit doğruluğu olmasını sağlar.

## 3.2 Görev 1: Sıfırdan kural üretimi

**Girdi:** tespit amacı $a_k$, kullanılabilir günlük alanlarının listesi ve koşula göre geliştirme bölümünden örnek olaylar.
**Çıktı:** tek bir Sigma kuralı $\hat r$.

Üç koşul tanımlanır:
1. **Açıklama:** yalnız amaç ve alan listesi verilir.
2. **Örnekli:** ayrıca geliştirme bölümünden en çok 5 hedef olay ve 5 kapsam dışı olay verilir. Kapsam dışı örnekler hedefe en çok benzeyen
   olaylardan seçilir (aynı program adı).
3. **Döngü:** örnekli koşulun çıktısı geliştirme bölümünde çalıştırılır; kaçırılan hedefler (FN) ve yakalanan kapsam dışı olaylar (FP) en
   çok 5'er örnekle modele geri verilir ve kural yeniden istenir. Örnekli çıktı dahil en çok 3 tur yapılır (en çok 2 geri bildirim turu).

## 3.3 Görev 2: Mevcut kuralın onarımı

**Girdi:** tespit amacı $a_k$ ve hatalı bir başlangıç kuralı $r_0$; geri bildirim koşulunda ayrıca geliştirme bölümündeki FP ve FN örnekleri.
**Çıktı:** düzeltilmiş kural $\hat r$.

İki koşul tanımlanır:
1. **Amaç:** model yalnız amacı ve kuralı görür.
2. **Geri bildirim:** model ayrıca $r_0$'ın geliştirme bölümündeki FP ve FN olaylarından en çok 5'er örnek görür. Düzeltilmiş kural yeniden
   çalıştırılır ve hata kalırsa yeni örneklerle en çok 3 tur sürer.

Model kuralı baştan yazmaz; mevcut kurala uygulanacak bir **düzenleme listesi** üretir (JSON; değer ekleme/silme, alan ekleme/silme/yeniden
adlandırma, seçim ekleme/silme ve `condition` değiştirme olmak üzere 8 işlem, en çok 10 düzenleme). Düzenlemeler kurala kodla uygulanır.
Bu tasarımın amacı, küçük modellerin sorunsuz kısımları yeniden biçimlendirip bozmasını önlemek ve hangi değişikliğin yapıldığını izlenebilir
kılmaktır.

Başlangıç kuralları üç kaynaktan gelir ve ayrı test grupları oluşturur:
- **1. grup – kontrollü bozma:** doğru SigmaHQ kuralına eğitimde de kullanılan türden yapay bir hata eklenir (değer silme, değiştirici silme,
  alan silme, filtre silme, `all of` → `1 of`).
- **2. grup – görülmeyen bozma:** eğitimde hiç kullanılmamış bozma türleri (yanlış operatör, yanlış alan, fazladan koşul, bağlaç değişimi,
  değer kısaltma, yazım hatası).
- **3. grup – gerçek hatalar:** 3a, güncel SigmaHQ kuralının kendisi geliştirme bölümünde hata yapıyorsa; 3b, SigmaHQ geçmişinde geliştiricinin
  sonradan düzelttiği eski bir kural sürümü.

## 3.4 Veri kullanım kuralları

- Örnekler ve geri bildirim yalnız geliştirme bölümünden gelir.
- Turlar ve adaylar arasındaki seçim doğrulama bölümünde yapılır: bir görevin tekrarında üretilen geçerli adaylardan doğrulama F1'i en yüksek
  olan seçilir (eşitlikte erken tur).
- Nihai ölçüm yalnız test bölümünde yapılır. **Test bölümünden hiçbir olay modele gösterilmez.**
- Her görev 3 tekrarla, tekrar başına sabit bir tohumla koşulur.

## 3.5 Geçerlilik ve tespit doğruluğu

**Geçerlilik.** Bir çıktı şu denetimlerin hepsinden geçerse geçerlidir: (i) YAML olarak ayrıştırılır ve aynı eşlemede yinelenen anahtar yoktur;
(ii) `title`, `logsource` ve `condition` içeren `detection` alanı vardır; (iii) `sigma check` hata vermez; (iv) pySigma kuralı SQL'e çevirebilir.
Geçersiz çıktı için hata iletisiyle en çok 2 kez yeniden istenir.

**Tespit doğruluğu.** Geçerli bir kural $\hat r$ ve kural $k$ için test bölümünde:

$$TP = |M \cap H|,\quad FP = |M \setminus H|,\quad FN = |H \setminus M|$$

burada $M = \mathrm{eşleşme}(\hat r, E_{test})$ ve $H = H_k \cap E_{test}$'tir.
$P = TP/(TP+FP)$, $R = TP/(TP+FN)$, $F_1 = 2TP/(2TP+FP+FN)$.

Bu iki özellik birbirinden bağımsızdır: geçerli bir kural hiçbir hedefi yakalamayabilir, sözdizimi bakımından kusursuz bir çıktı da
amaçla ilgisiz olabilir. Bu nedenle geçerlilik oranı ile F1 her tabloda ayrı verilir.

## 3.6 Ölçütler ve geçersiz çıktının sayılması

Geçersiz çıktının nasıl sayılacağı sonucu değiştirir. Üç tanım önceden sabitlenmiştir (K-44):
- **A (birincil, sistem başarısı):** geçersiz düzeltmede başlangıç kuralı yerinde kalır; geçersiz üretim F1 = 0 sayılır.
- **B (uçtan uca):** her geçersiz çıktı F1 = 0 sayılır.
- **G (koşullu):** yalnız geçerli çıktılar. Modeller farklı alt kümelerde ölçüldüğünden tek başına karşılaştırma için kullanılmaz.

**Temel ölçütler.** Bir kuralın bir bölümdeki eşleşmeleri etiketlerle karşılaştırılır: TP eşleşen hedef, FP eşleşen kapsam dışı, FN
eşleşmeyen hedef olaydır. Kesinlik $P = TP/(TP+FP)$, duyarlılık $R = TP/(TP+FN)$, $F_1 = 2PR/(P+R)$. Hiç eşleşmeyen kuralda kesinlik
tanımsızdır ve F1 = 0 sayılır; hedefi olmayan bölümde duyarlılık ve F1 tanımsızdır. **Geçerlilik oranı** = geçerli çıktı sayısı /
deneme sayısı (Bölüm 3.5'teki bütün denetimleri geçen çıktılar). **Makro-F1** aşağıdaki kural düzeyi ortalamadır; **mikro-F1** ise bir
grubun bütün denemelerindeki TP, FP ve FN toplamlarından hesaplanır. Mikro-F1 olayı çok olan kuralların etkisine açık olduğundan ek
olarak verilir (Ek C).

**Onarım kazancı** = $F_1(\hat r) - F_1(r_0)$, aynı görev içinde.

**Birim ve toplama.** İstatistiğin birimi kuraldır. Önce bir görevin tekrarları, sonra kuralın görevleri ortalanır (kural düzeyi F1); makro-F1
bu değerlerin ortalamasıdır ve her kurala eşit ağırlık verir. Test bölümünde hedefi olmayan kuralda F1 tanımsızdır ve ortalamalara girmez; her
tabloda kuralların test hedef sayısı verilir.

**Örnek kopyalama.** Kural, modele gösterilen bir olaydan en az 15 karakterlik bir değeri aynen taşıyor ve bu değer test bölümündeki hiçbir
hedef olayda geçmiyorsa, çıktı "örnek kopyalama" olarak işaretlenir. Bu, genellemeyen ezberin kaba bir göstergesidir.

**Kötüleştirilen kural oranı.** Kural düzeyinde düzeltilmiş F1'i (A) başlangıç F1'inden küçük olan kuralların oranı. Zaten iyi çalışan bir
kuralın modelce bozulması, tespit mühendisliğinde ayrıca önemlidir.

## 3.7 Araştırma soruları

- **AS1.** Küçük yerel dil modelleri, bir tespit amacından geçerli **ve** tespit doğruluğu yüksek Sigma kuralları üretebilir mi; örnekler ve
  geri bildirim buna katkı sağlar mı?
- **AS2.** Kontrollü bozmalarla yapılan LoRA ince ayarı, onarımı hem eğitimde görülen hem görülmeyen bozma türlerinde iyileştirir mi?
- **AS3.** Kontrollü bozmalardan öğrenilen onarım gerçek Sigma hatalarına (3a, 3b) aktarılır mı; eğitim verisine geliştirici düzeltmelerinden
  türetilen örnekler eklemek bu aktarımı artırır mı?

AS2'nin onaylayıcı testleri 1. ve 2. gruptadır. 3a'da LoRA − taban farkları da K-44 ailesinde test edilir, ama 3a ve 3b grupları 6'şar
ölçülebilir kural içerdiğinden güç düşüktür ve AS3'ün cevabı esas olarak betimseldir (Bölüm 6 ve 9).
