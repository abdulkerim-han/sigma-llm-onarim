# 1. Giriş (Introduction)

<!-- Taslak 2, 20.12.2026. Sayılar yalnız denetlenmiş çıktılardan (istatistik_K44, istatistik_grup2_3b, istatistik_k53,
     istatistik_k53_ablasyon, istatistik_k54, otrf_dis_dogrulama). AS numaraları Bölüm 3.7 ile hizalandı. -->

## 1.1 Motivasyon

Kurumlar saldırıları büyük ölçüde güvenlik olay yönetimi (SIEM) sistemlerinde çalışan tespit kurallarıyla yakalar. Bu kuralları yazmak ve
güncel tutmak "tespit mühendisliği" adı verilen sürekli bir iştir. İyi bir kural iki şeyi birlikte yapmalıdır: hedeflenen saldırı davranışını
kaçırmamalı (yanlış negatif, FN) ve meşru etkinliğe alarm üretmemelidir (yanlış pozitif, FP). Güvenlik operasyon merkezlerinde analistlerin
alarmların büyük kısmını yanlış alarm olarak gördüğü bildirilmiştir. Bu alarmların önemli bir bölümü, kuralın teknik olarak doğru eşleştiği
ama tetikleyen etkinliğin meşru olduğu durumlardır (Alahmadi vd., 2022). Bu nedenle bir kuralın değeri, sözdizimi bakımından doğru olmasıyla
değil, gerçek olaylar üzerinde hedefi yakalayıp kapsam dışı olayları dışarıda bırakmasıyla ölçülmelidir.

Sigma, tespit kurallarını SIEM ürününden bağımsız bir YAML biçiminde yazmayı sağlayan açık bir standarttır. Topluluk tarafından sürdürülen
SigmaHQ deposu çok sayıda kural içerir. Kurallar çoğunlukla MITRE ATT&CK çerçevesindeki saldırı teknikleriyle etiketlenir (MITRE, t.y.). Kurallar
pySigma gibi araçlarla farklı SIEM sorgu dillerine çevrilir. Bu taşınabilirlik Sigma'yı kural üretimi ve onarımı üzerine yapılan
deneyler için uygun bir ortam hâline getirir: aynı kural, aynı olaylar üzerinde tekrarlanabilir biçimde çalıştırılabilir.

## 1.2 Dil modelleri ve tespit kuralları

Büyük dil modellerinin (LLM) kod üretimindeki başarısı, tespit kuralı yazımında da kullanılmalarını gündeme getirmiştir. RulePilot,
analistin doğal dille anlattığı amaçtan SIEM kuralı üretir (Wang vd., 2026). SIGMERGE ve AUTOSIGMA tehdit raporlarından Sigma kuralı
çıkarır (Cai vd., 2026; Ghaffarzadegan vd., 2026). GRIDAI, birden çok dil modeli ajanıyla web saldırısı tespit kurallarını hem üretir hem onarır
(Li vd., 2025). Sigma-Hunter, Sigma kurallarıyla ince ayar yapılmış küçük bir modelin, bir hakem modelin puanlamasında daha büyük açık
modellerden yüksek puan alabildiğini bildirir
(Davaslioglu ve Kompella, 2026).

Sigma kuralı üreten çalışmaların çoğu üretilen kuralı sözdizimi denetimi, bir dil modeli hakemi ya da referans kurala benzerlik ile
değerlendirir (ör. Davaslioglu ve Kompella, 2026; Ghaffarzadegan vd., 2026). Kuralı etiketli veri üzerinde çalıştıran az sayıdaki çalışma
başka kural türleriyle ilgilidir; örneğin Bertiger vd. (2025) e-posta tespit kurallarını elle etiketlenmiş e-postalar üzerinde ölçer. Ağ saldırı tespit (NIDS) kuralları üzerine uzmanlarla yapılan bir çalışma, dil modellerinin ürettiği kuralların
sözdizimi bakımından geçerli ama mantık bakımından zayıf olabildiğini bulmuştur (di Filippo vd., 2026). Yani "geçerli kural" ile "doğru tespit yapan
kural" aynı şey değildir; ancak bu ayrım deneysel olarak az ölçülmüştür.

İkinci bir eksik, mevcut bir kuralın **onarımıdır**. Gerçek tespit mühendisliğinde kuralların çoğu sıfırdan yazılmaz, mevcut kurallar FP ve
FN raporlarına göre düzeltilir. Program onarımı literatüründe dil modelleriyle onarım ve geri bildirimle yinelemeli düzeltme geniş biçimde
incelenmiştir (Madaan vd., 2023; Chen vd., 2024; Xia ve Zhang, 2024). Aynı literatür, gösterilen testleri geçen onarımların gösterilmeyen
testlerde başarısız olabileceğini (aşırı uyum) de göstermiştir (Smith vd., 2015). Bu iki gözlemin Sigma kuralları için geçerli olup olmadığı
bilinmemektedir.

## 1.3 Araştırma boşluğu: sentetikten gerçeğe aktarım

Onarım modelini eğitmek için çok sayıda "hatalı kural – düzeltilmiş kural" çiftine gerek vardır. Gerçek hataların az olması nedeniyle bu
çiftler genellikle doğru kurallar yapay olarak bozularak üretilir. Kodda hata bulma alanında, yapay hatalarla eğitilen modellerin yapay
testte çok başarılı olduğu ama gerçek hatalara geçince başarının belirgin biçimde düştüğü gösterilmiştir (He vd., 2022). Tespit kurallarının
onarımında bu aktarımı ölçen bir çalışmaya rastlanmamıştır.

Bu tez bu boşluğa odaklanır. Ana soru şudur:

> **Kontrollü olarak bozulmuş Sigma kurallarıyla ince ayar yapılan küçük dil modelleri, öğrendikleri onarım becerisini eğitimde görmedikleri
> hata türlerine ve gerçek kural hatalarına aktarabilir mi?**

## 1.4 Araştırma soruları

- **AS1 — Üretim:** Küçük yerel dil modelleri, bir tespit amacından geçerli **ve** tespit doğruluğu yüksek Sigma kuralları üretebilir mi;
  örnek olaylar ve geri bildirim buna katkı sağlar mı?
- **AS2 — Sentetik onarım:** Kontrollü bozmalarla yapılan LoRA ince ayarı, onarımı hem eğitimde görülen hem görülmeyen bozma türlerinde
  iyileştirir mi?
- **AS3 — Gerçek hatalara aktarım:** Kontrollü bozmalardan öğrenilen onarım gerçek Sigma hatalarına aktarılır mı; eğitim verisine
  geliştirici düzeltmelerinden türetilen örnekler eklemek bu aktarımı artırır mı?

Üç soru boyunca geçerlilik ile tespit doğruluğu ayrı ölçülür. Eğitim verisinin hangi bileşeninin sonuca katkı verdiği (ablasyon), aynı
ailede model büyüklüğünün etkisi ve öğrenilen becerinin eğitimde görülmeyen olay kategorilerine taşınıp taşınmadığı Bölüm 8'de ek
analizler olarak incelenir.

## 1.5 Yaklaşım

Çalışmada üç yerel model (Llama 3.1 8B, Phi-4-mini, Gemma 3 4B) iki görevde değerlendirilir: tespit amacı ve log alanlarından sıfırdan
Sigma kuralı üretme, ve mevcut bir kuralı onarma. Onarım iki koşulda yapılır: yalnız tespit amacı verilerek, ve en fazla üç tur FP/FN
örneği geri bildirim olarak gösterilerek. Llama ve Phi'ye ayrıca QLoRA ile ince ayar yapılır. Llama, geliştirici düzeltmelerinden
türetilen örneklerle ve altı ablasyon setiyle yeniden eğitilir; aynı ailede boyutun etkisi için Gemma 3'ün 1B, 4B ve 12B modelleri
ölçülür. Güçlü bir kapalı model (Claude Sonnet 5.5) referans noktası olarak aynı görevlerde koşulur.

Değerlendirmenin temeli, Splunk Attack Data'dan alınan Windows Sysmon süreç oluşturma olaylarıdır. Her kural için olaylar, kuralın eşleşip
eşleşmediğine bakılmadan, önceden yazılmış bir hedef davranış tanımına göre "hedef" ya da "kapsam dışı" olarak etiketlenir. Olaylar
geliştirme, doğrulama ve test bölümlerine ayrılır; test bölümünden hiçbir örnek modele gösterilmez. Kurallar pySigma ile çalıştırılır ve
başarı bu olaylardaki gerçek TP, FP ve FN sayılarından hesaplanır. Etiketler şu an yazar onaylıdır; iki bağımsız değerlendiricinin
etiketlemesi tamamlandığında ölçüm yinelenecek ve uyum oranı raporlanacaktır.

Kapsam bilinçli olarak dardır: ana deney 17 SigmaHQ kuralı, yalnız Windows süreç oluşturma (Sysmon Event ID 1) olayları ve tek bir veri
kaynağıyla yapılır. Bu sınırları sınamak için OTRF Security-Datasets olaylarında dış doğrulama ve dört yeni olay kategorisinde (kayıt
defteri, ağ bağlantısı, dosya, servis) beş kurallık bir deneme eklenmiştir. Sınırlar Bölüm 9'da tartışılır.

Onarım üç test grubunda ölçülür: (1) eğitimde görülen bozma türleri (12 kural), (2) eğitimde hiç kullanılmayan bozma türleri (16 kural),
(3) gerçek hatalar. Üçüncü grup iki parçadır: 3a, hazır SigmaHQ kurallarının bizim verimizde gösterdiği FP/FN; 3b, SigmaHQ geçmişinde
geliştiricilerin sonradan düzelttiği kural sürümleri (6 kural). Karşılaştırmalar kural düzeyinde yapılır. 1. ve 2. grupta çoklu karşılaştırma
için Holm düzeltmesi uygulanır. 3a'da LoRA − taban farkları da aynı ailede test edilir; 3b ve öteki 3a karşılaştırmaları, kural sayısı
az olduğundan betimsel raporlanır.

## 1.6 Katkılar

1. **Kuraldan bağımsız etiketlerle ölçüm:** Üretilen ve onarılan Sigma kurallarının başarısı, referans kurala benzerlikle değil, önceden
   tanımlanmış hedef davranışa göre etiketlenmiş gerçek olaylar üzerinde ölçülür.
2. **Geçerlilik ile tespit doğruluğunun ayrılması:** Bir kuralın sözdizimi ve şema bakımından geçerli olması ile doğru tespit yapması ayrı
   ölçütler olarak raporlanır ve aralarındaki fark deneysel olarak gösterilir.
3. **Sentetikten gerçeğe aktarımın ölçülmesi:** Kontrollü bozmalarla öğrenilen onarımın görülmeyen bozma türlerine ve gerçek kural
   hatalarına ne ölçüde taşındığı, aynı modeller ve aynı ölçümle sistematik olarak karşılaştırılır.
4. **Gerçek örneklerle eğitim ve ablasyon:** SigmaHQ geçmişindeki geliştirici düzeltmelerinden türetilen örneklerin ve geri bildirimli
   eğitimin aktarıma etkisi, aynı ortamda yeniden eğitilen modeller ve altı ablasyon setiyle incelenir.

Deney kodu, veri hazırlama betikleri, karar kayıtları ve denetim betikleri kamuya açık bir GitHub deposunda paylaşılır (Ek A).

## 1.7 Öne çıkan bulgular

<!-- Danışman, s. 8: iddialar temkinli yazılmalı. Sayılar denetlendi (D-8, D-16, D-17, D-21, D-22, D-23). -->

- **Görülen bozmalarda güçlü kazanç.** Llama 3.1 8B'ye yapılan LoRA ince ayarı, eğitimde görülen bozma türlerinde onarımı belirgin
  biçimde iyileştirdi (geri bildirim koşulunda kural düzeyi makro-F1 0,254 → 0,708, Holm p = 0,010; amaç koşulunda +0,44, Holm p = 0,006).
  Farklı bir olay kaynağında (OTRF, 8 kural) da benzer bir artış görüldü (betimsel).
- **Görülmeyen bozmalarda ve gerçek hatalarda sınırlı aktarım.** Yalnız sentetik bozmalarla eğitilen model görülmeyen bozma türlerinde
  tabandan anlamlı biçimde ayrışmadı (Holm p = 0,965); gerçek hatalarda (3a, 3b; 6'şar kural) başlangıç kuralını tutarlı biçimde
  aşamadı (3a'daki LoRA − taban testleri anlamsız, 3b betimsel). İnce ayarın bu gruplardaki belirgin etkisi geçerli çıktı oranını %100'e yaklaştırmasıdır.
- **Gerçek düzeltme örnekleri 2. gruptaki onarımı artırdı.** Eğitime SigmaHQ geçmişindeki geliştirici düzeltmelerinden türetilen
  örnekler eklemek, aynı eğitim boyutunda 2. gruptaki onarımı anlamlı biçimde artırdı (+0,09 ve +0,10; Holm p = 0,016 ve 0,026). Bu
  örnekler 2. gruptaki türlere benzeyen düzeltmeler de içerdiğinden sonuç "benzer gerçek düzeltmelerden aktarım" olarak okunur. Gerçek hatalardaki etki karışıktır (3b'de olumlu, 3a'da olumsuz; betimsel).
- **Ablasyon.** Onarım becerisini onarım örnekleri taşır: onarım örnekleri çıkarılınca model başlangıç kuralının düzeyine döndü (Holm
  p = 0,008). Geri bildirim örnekleri olmadan eğitilen modelin geri bildirim koşulundaki düşüşü ise Holm sonrası anlamlı değildir.
- **Geliştirme kapısı (keşifsel).** Düzeltmeyi yalnız geliştirme olaylarındaki hatayı azaltıyorsa kabul eden basit bir kapı, gerçek
  hatalarda kuralların kötüleştirilmesini belirgin biçimde azalttı; yeni bir onarım becerisi yaratmadı.
- **Boyut.** Aynı ailede 4B'den 12B'ye geçiş onarımı iki testte anlamlı biçimde iyileştirdi, 1B'den 4B'ye geçiş iyileştirmedi. İnce
  ayarsız 12B görülen bozmalarda ince ayarlı 8B Llama'nın gerisinde kaldı (betimsel, farklı aileler).
- **Geçerlilik ≠ doğruluk.** LoRA modelleri neredeyse her zaman geçerli kural üretirken görülmeyen bozmalarda bu kuralların makro-F1'i
  geri bildirim koşulunda 0,22–0,35 aralığında kaldı. Güçlü referans model ise iki ekseni birlikte yüksek tuttu.

Kısacası, *LoRA ince ayarı sentetik olarak bozulmuş Sigma kurallarının onarımını anlamlı biçimde iyileştirdi; doğal olarak ortaya çıkan
kural hatalarına aktarım ise sınırlı kaldı.* Bu sonuçlar yazar onaylı etiketlere dayanır; bağımsız çift etiketleme sonuçlanınca
etiketi değişen görevler yeniden ölçülecektir.

## 1.8 Tezin düzeni

Bölüm 2 ilgili çalışmaları ve tespit mühendisliği arka planını özetler. Bölüm 3 üretim ve onarım görevlerini ve ölçütleri tanımlar. Bölüm 4
önerilen değerlendirme çerçevesini, Bölüm 5 veri setini ve etiketlerin oluşturulmasını anlatır. Bölüm 6 deney düzenini, Bölüm 7 sonuçları
verir. Bölüm 8 ablasyon ve genelleme analizini içerir. Bölüm 9 geçerliliğe yönelik tehditleri, Bölüm 10 bulguların yorumunu tartışır.
Bölüm 11 çalışmayı özetler.

## Bu bölümde atıf yapılan kaynaklar

- Alahmadi, B. A., Axon, L., Martinovic, I. 2022. 99% False Positives: A Qualitative Study of SOC Analysts' Perspectives on Security Alarms. USENIX Security 22, 2783–2800.
- Bertiger, A. vd. 2025. Evaluating LLM Generated Detection Rules in Cybersecurity. arXiv:2509.16749.
- Cai, Y., Qiu, J., Li, Q., Cheng, D., Chen, L. 2026. From Texts to Rules: Generating Sigma Rules with Large Language Models from Cyber Threat Reports. USENIX Security 26, 2365–2384.
- Chen, X., Lin, M., Schärli, N., Zhou, D. 2024. Teaching Large Language Models to Self-Debug. ICLR 2024.
- Davaslioglu, K., Kompella, S. 2026. Sigma-Hunter: A Domain-Specific Language Model for Threat Hunting and Detection Engineering. arXiv:2610.09007.
- di Filippo, L. vd. 2026. Beyond the Syntax: Do Security Experts Trust LLMs for NIDS Rule Engineering? arXiv:2607.05916.
- Ghaffarzadegan, S. vd. 2026. From Threat Intelligence to Detection: Knowledge-driven Enrichment and Template-based Rule Grounding for Automated Sigma Rule Generation. arXiv:2608.19011.
- He, J., Beurer-Kellner, L., Vechev, M. 2022. On Distribution Shift in Learning-based Bug Detectors. ICML 2022. arXiv:2204.10049.
- Li, J. vd. 2025. GRIDAI: Generating and Repairing Intrusion Detection Rules via Collaboration among Multiple LLM-based Agents. arXiv:2510.13257.
- Madaan, A. vd. 2023. Self-Refine: Iterative Refinement with Self-Feedback. NeurIPS 2023.
- Smith, E. K., Barr, E. T., Le Goues, C., Brun, Y. 2015. Is the Cure Worse than the Disease? Overfitting in Automated Program Repair. ESEC/FSE 2015, 532–543.
- MITRE. t.y. MITRE ATT&CK. https://attack.mitre.org
- Wang, H. vd. 2026. RulePilot: An LLM-Powered Agent for Security Rule Generation. ICSE '26, 2045–2057.
- Xia, C. S., Zhang, L. 2024. Automated Program Repair via Conversation. ISSTA 2024, 819–831.
