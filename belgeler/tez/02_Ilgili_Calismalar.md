# 2. İlgili Çalışmalar (Related Work)

<!-- Taslak 1, 18.12.2026. Tablodaki bilgiler yayınların arXiv/USENIX sayfalarından okunarak doğrulandı (18.12.2026).
     SIGMERGE için yalnız özet okunabildi; tabloda belirtildi. -->

Bu bölüm önce tespit mühendisliği arka planını verir, sonra dil modelleriyle kural üretimi, kuralların değerlendirilmesi, kural onarımı ve
sentetikten gerçeğe aktarım üzerine çalışmaları özetler. Bölüm, yöntemsel bir karşılaştırma tablosu ve araştırma boşluğunun tanımıyla biter.

## 2.1 Arka plan: SIEM, tespit mühendisliği ve Sigma

**SIEM ve tespit kuralları.** SIEM sistemleri kurum ağındaki çok sayıda kaynaktan güvenlik olaylarını toplar, ortak bir biçime dönüştürür,
adli inceleme için saklar ve kötü niyetli etkinliği gerçek zamanlı yakalamak için olayları ilişkilendirir (Bhatt vd., 2014). Bu sistemler
güvenlik operasyon merkezlerinin (SOC) teknik çekirdeğini oluşturur; SOC üzerine yapılan sistematik bir inceleme, SOC'u insanlar, süreçler ve
teknoloji bileşenleriyle tanımlar ve akademik çalışmaların bu bileşenleri bağlayan süreçleri ihmal ettiğini belirtir (Vielberth vd., 2020).
Kuralların yazılması, test edilmesi ve tehdit ortamı değiştikçe güncellenmesi bu süreçlerin parçasıdır ve tespit mühendisliği olarak anılır.

**Yanlış alarm yönetimi.** Alahmadi vd. (2022), güvenlik operasyon merkezi analistleriyle yaptıkları nitel çalışmada analistlerin alarmların
büyük kısmını yanlış alarm olarak gördüğünü bildirir. Çalışmanın önemli bir gözlemi, "yanlış alarm" denen alarmların çoğunda kuralın teknik
olarak doğru eşleşmesi, ancak tetikleyen etkinliğin meşru olmasıdır. Bu gözlem iki sonuç doğurur: (i) bir kuralın kalitesi yalnız hedefi
yakalamasıyla değil, kapsam dışı etkinliğe alarm üretmemesiyle de ölçülmelidir; (ii) "doğru" ile "yanlış" eşleşmenin ayrımı kuralın
kendisine değil, hedeflenen davranışın tanımına dayanmalıdır. Bu tezdeki "hedef / kapsam dışı" etiketlemesi bu iki noktadan çıkar. Alarm yorgunluğu için önerilen otomatik yöntemler de genellikle
üretilen alarmları sonradan ayıklar; örneğin NoDoze, kurumun geçmiş olay sıklıklarına dayanan bir köken grafiği analiziyle 364 tehdit
alarmında yanlış alarmları %86 azaltmıştır (Hassan vd., 2019). Bu tez ise sorunu kaynağında, kuralın kendisini düzelterek ele alır.

**MITRE ATT&CK.** ATT&CK, gerçek dünya gözlemlerine dayanan, saldırgan taktik ve tekniklerinden oluşan bir bilgi tabanıdır. Saldırı ve
savunma için ortak bir sınıflandırma sağlar; tehdit istihbaratının aktarılması, kırmızı takım ve saldırgan emülasyonu ile savunmaların
iyileştirilmesinde kullanılır (Strom vd., 2018; MITRE, t.y.).
Tespit kuralları çoğunlukla ATT&CK teknik kimlikleriyle etiketlenir; bu sayede kural kapsamı teknik düzeyinde izlenebilir. Bu tezde kullanılan
kuralların ve test olaylarının ATT&CK eşlemesi Bölüm 5'te verilir.

**Sigma.** Sigma, tespit kurallarını ürün bağımsız bir YAML biçiminde yazmak için açık bir standarttır (SigmaHQ, t.y.). Bir Sigma kuralı
kayıt kaynağını (`logsource`), seçim koşullarını (`detection`) ve bunların mantıksal birleşimini (`condition`) tanımlar; ayrıca ATT&CK
etiketleri ve bilinen yanlış pozitifler gibi açıklayıcı alanlar içerir. Kurallar pySigma ile farklı SIEM sorgu dillerine çevrilir. Bu tezde
kurallar pySigma'nın SQLite arka ucu ile çalıştırılır; böylece aynı kural aynı olaylar üzerinde tekrarlanabilir biçimde ölçülür.


## 2.2 Dil modelleriyle tespit kuralı üretimi

**Doğal dilden kural.** RulePilot, analistin doğal dille verdiği kural tanımından Splunk SPL kuralı üreten bir ajan sistemidir (Wang vd., 2026).
GPT-4o, DeepSeek-V3 ve Llama 3 405B gibi büyük modelleri istemle kullanır; ince ayar yapmaz. Üretilen kural ara bir gösterime çevrilir ve
Splunk'ta çalıştırılarak "yansıma" döngüsüyle iyileştirilir.

**Tehdit raporundan Sigma kuralı.** SIGMERGE, tehdit raporlarındaki kabuk komutlarından Sigma kuralı üretir; özetinde alana özgü ince ayarlı
bir model kullanıldığı ve dört kuralın resmî SigmaHQ deposuna kabul edildiği belirtilir (Cai vd., 2026). AUTOSIGMA, APT raporları ve bulut
güvenliği yazılarından, ATT&CK ve NVD ile zenginleştirilmiş bilgiyle Sigma kuralı üretir; en yakın SigmaHQ kuralını şablon olarak kullanır
ve bir dil modeli hakeminin eleştirisiyle kuralı en çok beş tur düzeltir (Ghaffarzadegan vd., 2026).

**İnce ayarlı küçük model.** Sigma-Hunter, Mistral 7B ve Phi-4 modellerine Sigma kurallarından türetilen soru-cevap örnekleriyle LoRA ince
ayarı yapar (Davaslioglu ve Kompella, 2026). Kural başlığı, açıklaması ve tespit ipuçları verildiğinde kural üretir. 188 test örneğinde ayarlı Mistral modeli, hakem modelin
genel puanında 8,17 ile en yüksek puanı alır; hakem model (gpt-oss 20B) aynı zamanda karşılaştırılan modellerden biridir ve anlamlılık
testi raporlanmaz. Yazarlar değerlendirmenin model
tabanlı olduğunu ve uzman doğrulamasının ileride yapılacağını belirtir; kurallar kayıtlar üzerinde çalıştırılmaz.

**Karşılaştırma seti.** CTI-REALM, tehdit raporu ve emülasyon telemetrisi verilen ajanların Sigma kuralı ve KQL sorgusu yazma becerisini
ölçen bir karşılaştırma setidir (Chakraborty vd., 2026). Ödüller kısmen dil modeli hakemine, kısmen Jaccard benzerliğine dayanır.

## 2.3 Üretilen kuralların değerlendirilmesi

Yukarıdaki çalışmalarda değerlendirme dört biçimde yapılır: (i) sözdizimi ve şema denetimi (ör. sigma-cli ile derleme), (ii) referans kurala
metin benzerliği (BLEU, ROUGE, BERTScore), (iii) dil modeli hakemi, (iv) kuralı etiketli veri üzerinde çalıştırma. İlk üçü kuralın gerçek
olaylardaki tespit başarısını doğrudan ölçmez.

Kuralı veri üzerinde çalıştıran çalışmalar azdır ve farklı kural türleriyle ilgilidir. Bertiger vd. (2025) bir ajanın yazdığı e-posta tespit
kurallarını (Sublime MQL) yaklaşık 45.000 elle etiketlenmiş e-posta üzerinde insan yazımı kurallarla karşılaştırır. RulePilot, Atomic Red Team
testlerinden toplanan kayıtlar üzerinde kesinlik ve duyarlılık bildirir. GRIDAI, Suricata kurallarını saldırı ve zararsız ağ trafiği
örnekleri üzerinde ölçer (Li vd., 2025).

Geçerlilik ile doğruluk arasındaki fark NIDS kurallarında incelenmiştir. di Filippo vd. (2026), yerel açık modellerin ürettiği Snort
kurallarının önemli bir kısmının derleyiciden geçtiğini, ancak tek bir modelin (DeepSeek-R1 70B) kurallarıyla on uzmanla yapılan kullanıcı
çalışmasında kuralların yalnız bir kısmının doğru ve doğrudan kullanılabilir bulunduğunu ve mantık hataları gözlendiğini bildirir. 4B ve
altındaki modeller büyük ölçüde etkisiz kalmıştır.

## 2.4 Kural onarımı ve geri bildirim

**Tespit kurallarında onarım.** GRIDAI'de bir onarım ajanı, yeni bir saldırı örneği mevcut kuralı tetiklemediğinde kuralı günceller; onarım
bileşeni çıkarıldığında yazarların ölçtüğü kural fazlalığı belirgin biçimde artar (Li vd., 2025). RulePilot ve AUTOSIGMA kendi ürettikleri kuralı yürütme sonucu ya da hakem
eleştirisiyle yinelemeli düzeltir. di Filippo vd. (2026) derleyici hatalarını geri besleyen bir düzeltme döngüsü kullanır. Bu çalışmalarda
onarım, kendi ürettikleri kuralın iyileştirilmesidir; **hatası bilinen mevcut bir kuralın onarımı ayrı bir görev olarak ölçülmez.**

**FP/FN örnekleriyle onarım.** Bu tezin geri bildirim koşuluna yöntem olarak en yakın çalışma AutoSpec'tir (Ma vd., 2026): uzman yazımı kurallar,
etiketli yürütme izlerindeki yanlış pozitif ve yanlış negatifler karşı örnek olarak kullanılarak tümevarımsal mantık programlamayla düzeltilir.
Ancak kurallar dil modeli ajanlarının güvenlik kurallarıdır, Sigma ya da SIEM kuralı değildir, ve düzeltme bir dil modeliyle değil,
tümevarımsal mantık programlamanın güdümlediği bir karşı örnek döngüsüyle (CEGIS) yapılır.

**Program onarımından dersler.** Kod üretimi ve program onarımında, modelin çıktısına geri bildirim vererek yinelemeli düzeltmenin başarıyı
artırdığı bildirilmiştir (Madaan vd., 2023; Chen vd., 2024; Xia ve Zhang, 2024). Aynı alan, gösterilen testleri geçen onarımların gösterilmeyen
testlerde başarısız olabileceğini, yani aşırı uyumu da belgelemiştir (Smith vd., 2015). Bu tezde geri bildirim yalnız geliştirme bölümünden
verilir ve başarı ayrı bir test bölümünde ölçülür; bu tasarım aşırı uyum riskini Sigma kurallarında görünür kılmak içindir.

## 2.5 Sentetikten gerçeğe aktarım

Onarım ya da hata bulma modellerini eğitmek için gerçek hata örnekleri azdır; bu nedenle doğru örnekler yapay olarak bozulur. He vd. (2022),
yapay olarak eklenen hatalarla eğitilen Python hata bulucularının gerçek hatalara geçince başarısının belirgin biçimde düştüğünü gösterir:
yapay test setinden GitHub geçmişinden alınan gerçek hata setine geçildiğinde kesinlik ve duyarlılık sırasıyla %7 ve %56 düşer; gerçekçi hata
oranında kesinlik %3'e iner. Yazarlar nedeni dağılım farkına bağlar ve önce yapay, sonra gerçek hatalarla iki aşamalı eğitim önerir.

Tespit kuralları için benzer bir ölçüm bulunamamıştır. İncelenen kural çalışmalarının hiçbiri yapay olarak bozulmuş kurallarla eğitilen bir
modelin gerçek kural hatalarındaki başarısını ayrıca raporlamaz.

## 2.6 Yöntemsel karşılaştırma

**Tablo 2.1.** Dil modeliyle tespit kuralı üretimi ve onarımı üzerine çalışmalar. Bilgiler yayınların kendisinden alınmıştır.

| Çalışma | Girdi | Çıktı | Model | Değerlendirme | Onarım | Sınırlılık (yazarlara göre ya da bizim gözlemimiz*) |
|---|---|---|---|---|---|---|
| RulePilot (Wang vd., 2026) | Doğal dil kural tanımı | Splunk SPL | GPT-4o, DeepSeek-V3, Llama 3 405B; istem tabanlı ajan | Resmî kurallara metin benzerliği, hakem model, Atomic Red Team kayıtlarında çalıştırma | Kendi kuralını yürütme sonucuyla düzeltir | Yarı otomatik, insan doğrulaması gerekir |
| SIGMERGE (Cai vd., 2026) | Tehdit raporu (kabuk komutları) | Sigma | İnce ayarlı alana özgü model | 23 ölçüt, 16 karşılaştırma yöntemi, gerçek sistemlerde örnek olaylar | Belirtilmemiş | Yalnız özet okunabildi* |
| AUTOSIGMA (Ghaffarzadegan vd., 2026) | APT raporu, bulut güvenliği yazısı | Sigma | GPT-4o-mini, Llama 3.3 70B (istem tabanlı); yerel ince ayarlı Mistral 7B | Derleme geçerliliği, BERTScore, ATT&CK ve IoC kapsamı | Hakem eleştirisiyle en çok 5 tur | Hakem model uydurmayı ele almak için tasarlanmamış |
| Sigma-Hunter (Davaslioglu ve Kompella, 2026) | Kural başlığı, açıklama, tespit ipuçları | Sigma | Mistral 7B ve Phi-4, LoRA | Sözdizimi, alan uyumu, hakem model puanı (188 örnek) | Yok | Model tabanlı değerlendirme, uzman doğrulaması yok |
| CTI-REALM (Chakraborty vd., 2026) | Tehdit raporu, telemetri, araçlar | Sigma + KQL | 16 ticari model yapılandırması, ajan | Hakem model, Jaccard, gösterge F1 | Yok | Azure odaklı, tam SOC ortamı değil |
| Bertiger vd. (2025) | Tek bir zararlı e-posta | Sublime MQL | Ajan sistemi (model belirtilmemiş) | ~45.000 elle etiketli e-postada insan kurallarıyla karşılaştırma | Kendi kuralını TP/FP ile yineler | Tek örnekten yazıldığı için düşük duyarlılık |
| GRIDAI (Li vd., 2025) | Web saldırısı trafiği (PCAP) | Suricata | GPT-4.1 ve diğerleri; çoklu ajan | Saldırı ve zararsız trafikte tespit ve yanlış alarm oranı | Yeni örnek tetiklemezse kuralı günceller | Orta büyüklükte veri seti |
| di Filippo vd. (2026) | Ağ ortamı, CVE bilgisi | Snort | Yerel açık modeller (1B–72B), istem tabanlı | Derleyici geçerliliği, 10 uzmanla kullanıcı çalışması (tek modelin kuralları) | Derleyici hatasıyla düzeltme | 10 katılımcı; yazarlar açık kural setlerinin ezberlenmiş olabileceğini belirtir |
| AutoSpec (Ma vd., 2026) | Uzman kuralı, etiketli izler | Ajan güvenlik kuralı (Sigma değil) | ILP çözücüsü | Etiketli izlerde F1 | FP/FN karşı örnekleriyle (ILP güdümlü CEGIS) | İki alan, sınırlı yüklem kütüphanesi |
| **Bu tez** | Tespit amacı, log alanları, mevcut kural, FP/FN örnekleri | Sigma | Yerel 3,8–8B modeller (Llama 3.1 8B, Phi-4-mini, Gemma 3 4B); Llama ve Phi için QLoRA | Kuraldan bağımsız etiketli Sysmon olaylarında TP/FP/FN; geçerlilik ayrı ölçüt | Mevcut hatalı kuralı amaçla ya da en çok 3 tur geri bildirimle | Bölüm 9 |

## 2.7 Araştırma boşluğu ve bu tezin katkıları

Tablo 2.1 üç boşluğu gösterir:

- Sigma kuralı üreten çalışmalar kuralı **olaylar üzerinde çalıştırmadan** değerlendirir; kuralı etiketli veride ölçen çalışmalar ise
  e-posta ya da ağ kurallarıyla ilgilidir.
- Onarım, çoğunlukla modelin **kendi** ürettiği kuralın iyileştirilmesidir; hatası bilinen mevcut bir Sigma kuralının onarımı ayrı bir görev
  olarak ölçülmemiştir.
- İnce ayarlı modellerin yapay hatalardan **gerçek** hatalara aktarımı, kod hatalarında gösterilmiş (He vd., 2022) ama tespit kurallarında
  incelenmemiştir.

Bu tezin katkıları bu boşluklara karşılık gelir:

1. **Kuraldan bağımsız olay etiketleriyle gerçek tespit başarısının ölçülmesi.** Üretilen ve onarılan Sigma kuralları, kuralın eşleşmesine
   bakılmadan etiketlenmiş Sysmon olaylarında TP, FP ve FN ile ölçülür.
2. **Geçerlilik ile tespit doğruluğunun ayrılması.** Bir kuralın geçerli olması ile doğru tespit yapması ayrı ölçütler olarak raporlanır.
3. **Kontrollü bozmalarda öğrenilen onarımın gerçek Sigma hatalarına aktarımının incelenmesi.** Aynı modeller görülen bozmalar, görülmeyen
   bozmalar ve SigmaHQ geçmişindeki gerçek hatalar üzerinde aynı ölçümle karşılaştırılır.

## Kaynaklar

- Alahmadi, B. A., Axon, L., Martinovic, I. 2022. 99% False Positives: A Qualitative Study of SOC Analysts' Perspectives on Security Alarms. 31st USENIX Security Symposium, 2783–2800.
- Bhatt, S., Manadhata, P. K., Zomlot, L. 2014. The Operational Role of Security Information and Event Management Systems. IEEE Security & Privacy 12(5), 35–41. DOI: 10.1109/MSP.2014.103.
- Bertiger, A., Filar, B., Luthra, A., Meschiari, S., Mitchell, A., Scholten, S., Sharath, V. 2025. Evaluating LLM Generated Detection Rules in Cybersecurity. CAMLIS 2025. arXiv:2509.16749.
- Cai, Y., Qiu, J., Li, Q., Cheng, D., Chen, L. 2026. From Texts to Rules: Generating Sigma Rules with Large Language Models from Cyber Threat Reports. 35th USENIX Security Symposium, 2365–2384.
- Chakraborty, A., Ho, S., Cook, A., Meléndez, M. 2026. CTI-REALM: Benchmark to Evaluate Agent Performance on Security Detection Rule Generation Capabilities. arXiv:2603.13517.
- Chen, X., Lin, M., Schärli, N., Zhou, D. 2024. Teaching Large Language Models to Self-Debug. ICLR 2024.
- Davaslioglu, K., Kompella, S. 2026. Sigma-Hunter: A Domain-Specific Language Model for Threat Hunting and Detection Engineering. arXiv:2610.09007.
- di Filippo, L., Bardhi, E., Agiollo, A., Palma, A., Bonomi, S., Kuipers, F. 2026. Beyond the Syntax: Do Security Experts Trust LLMs for NIDS Rule Engineering? arXiv:2607.05916.
- Ghaffarzadegan, S., Nour, B., Pourzandi, M., Debbabi, M., Assi, C. 2026. From Threat Intelligence to Detection: Knowledge-driven Enrichment and Template-based Rule Grounding for Automated Sigma Rule Generation. arXiv:2608.19011.
- Hassan, W. U. vd. 2019. NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage. NDSS 2019. DOI: 10.14722/ndss.2019.23349.
- He, J., Beurer-Kellner, L., Vechev, M. 2022. On Distribution Shift in Learning-based Bug Detectors. ICML 2022. arXiv:2204.10049.
- Li, J., Chai, Y., Du, L., Duan, C., Yan, H., Gu, Z. 2025. GRIDAI: Generating and Repairing Intrusion Detection Rules via Collaboration among Multiple LLM-based Agents. arXiv:2510.13257.
- Ma, P., Wang, Z., Ji, Z., Zhou, Y., Xue, Z., Li, Z., Wang, S., Zhang, X. 2026. AutoSpec: Safety Rule Evolution for LLM Agents via Inductive Logic Programming. arXiv:2606.24245.
- Madaan, A. vd. 2023. Self-Refine: Iterative Refinement with Self-Feedback. NeurIPS 2023.
- MITRE. t.y. MITRE ATT&CK. https://attack.mitre.org
- SigmaHQ. t.y. Sigma: Generic Signature Format for SIEM Systems. https://github.com/SigmaHQ/sigma
- Strom, B. E., Applebaum, A., Miller, D. P., Nickels, K. C., Pennington, A. G., Thomas, C. B. 2018. MITRE ATT&CK: Design and Philosophy. MITRE Technical Report MP180360 (Mart 2020 revizyonu MP180360R1).
- Smith, E. K., Barr, E. T., Le Goues, C., Brun, Y. 2015. Is the Cure Worse than the Disease? Overfitting in Automated Program Repair. ESEC/FSE 2015, 532–543.
- Vielberth, M., Böhm, F., Fichtinger, I., Pernul, G. 2020. Security Operations Center: A Systematic Study and Open Challenges. IEEE Access 8, 227756–227779. DOI: 10.1109/ACCESS.2020.3045514.
- Wang, H., Xu, M., Guo, Y., Han, W., Lim, H. W., Dong, J. S. 2026. RulePilot: An LLM-Powered Agent for Security Rule Generation. ICSE 2026.
- Xia, C. S., Zhang, L. 2024. Automated Program Repair via Conversation: Fixing 162 out of 337 Bugs for $0.42 Each using ChatGPT. ISSTA 2024, 819–831.
