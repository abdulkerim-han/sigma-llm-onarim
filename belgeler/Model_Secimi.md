# Model seçimi ve karşılaştırma (danışman değerlendirmesi, madde 6)

Danışmanın beş sorusu ve cevapları. Literatür bilgileri 17.12.2026'da makalelerin kendisinden kontrol edildi; bizim sayılarımız
`sonuclar_loglar/istatistik_K44.txt` dosyasındandır ve etiketler bağımsız kontrolden geçene kadar **geçicidir**.

## 1. Neden bu modeller seçildi?

Seçim ölçütü baştan donanımdı: 6 GB bellekli bir ekran kartında (RTX 3050), Ollama ile yerel çalışan, ağırlıkları açık, üç ayrı aileden model (K-33).
Aşağıdaki kaynaklar seçimden sonra derlendi; seçimi destekler, ama seçim anındaki gerekçe değildir.

| Model | Boyut | Destekleyen kaynak |
|---|---|---|
| Llama 3.1 8B | 8B | Windows ve SIEM çalışmalarında kullanılan bir aile. RulePilot aynı ailenin 405B modelini kullanıyor [1]. Meta 8B, 70B ve 405B'yi aynı raporda sunuyor [2] |
| Phi-4-mini | 3,8B | Microsoft, benzer boyuttakileri geçtiğini ve bazı matematik-kod ölçümlerinde iki katı büyüklükteki modellere yaklaştığını bildiriyor [3]. ATT&CK etiketli güvenlik kayıtlarında LoRA ile eğitilen üç küçük modelden biri [4] |
| Gemma 3 4B | 4B | Sigma-Hunter'ın karşılaştırma modellerinden biri [5]. Windows olay kaydı çözümleyen bir çalışma da Gemma'nın 4B modelini seçmiş [6] |

Yakın çalışmalar benzer bir yol izliyor:
- **[4]** sonucun tek aileye bağlı kalmaması için üç aileden ve üç boyuttan küçük model seçmiş.
- **[6]** daha büyük modelleri donanım bütçesi nedeniyle dışarıda bırakmış.
- **[5]** yerel çalışmayı, dışarıya bağlanamayan güvenlik ortamları için gerekçe gösteriyor. Aynı gerekçe bizim için de geçerli: olay kayıtları kurum dışına gönderilmez.

**LoRA'nın gerekçesi:** QLoRA, 4 bitlik modeli tek ekran kartında eğitmeyi mümkün kılıyor [7]. Program onarımında tam ince ayar bazı modellerde başarıyı
düşürmüş, parametre açısından verimli yöntemler daha iyi sonuç vermiş [8]. RepairLLaMA da aynı yöntemi onarım için kullanıyor [9].

## 2. Daha güçlü bir modelle karşılaştırma neden yapılmadı?
İlk çalışmada kapsam yerel modellerle sınırlıydı; bu bir eksikti. Claude Opus 5.5 referans olarak seçildi (K-52). Bağlayıcı hazır, koşu bekliyor.

## 3. Kapalı kaynaklı bir model referans olabilir miydi?
Evet. Literatürde örneği var: RulePilot, GPT-4o'yu hem bileşen hem taban model olarak kullanıyor [1]. Bizde referans model ince ayar görmeyecek ve "bağımsız başarı" değil, üst
referans noktası olarak okunacak (K-52'deki sınırlarla).

## 4. Parametre büyüklüğünün etkisi nasıl ayrıştırıldı?
**Şu ana kadar ayrıştırılmadı.** Llama (8B) ile Phi (3,8B) ve Gemma (4B) karşılaştırması boyutla birlikte aileyi, eğitim verisini ve sohbet biçimini de
değiştiriyor. Eldeki sonuçlardan "büyük model daha iyidir" sonucu çıkmaz. Üstelik aynı boyutta ince ayarın etkisi büyük: sıfırdan üretimde (yalnız amaç)
geçerli kural sayısı Llama'da 32/51'den 51/51'e, Phi'de 0/51'den 11/51'e çıktı.

## 5. Aynı ailede farklı büyüklükler karşılaştırıldı mı?
**Hayır; bu deney eklendi (K-54).** Gemma 3'ün 1B, 4B ve 12B modelleri aynı görevlerde, eğitimsiz olarak koşulacak. Aile içi karşılaştırmanın literatürde örneği var:
[6], Bloom ve Gemma'nın küçük ve büyük modellerini bu amaçla seçmiş.

## Literatürdeki yakın sonuçlar

| Çalışma | Görev | Modeller | Ölçüm | Bizim için anlamı |
|---|---|---|---|---|
| Sigma-Hunter [5] | Sigma kuralı üretimi | Mistral 7B ve Phi-4 (LoRA), karşılaştırmada Gemma 3 4B, Llama 4, gpt-oss 20B | Sözdizimi, alan uyumu ve dil modeli hakemi; genel puan 8,17. Eğitimsiz en iyi model 7,88, Gemma 3 4B 5,28 | Küçük modelin ince ayarla büyüklere yaklaşabildiğini gösteriyor. Olaylar üzerinde tespit ölçmüyor; bizim ölçümümüz bunu yapıyor |
| RulePilot [1] | SIEM kuralı üretimi ve dönüşümü | GPT-4o, DeepSeek-V3, Llama 3 405B | Metin benzerliği ve Splunk'ta çalıştırma | Büyük modellere dayanıyor; küçük yerel modelleri ve LoRA'yı incelemiyor |
| ATT&CK etiketli kayıtlar [4] | Kayıt sınıflandırma | Qwen2.5 1.5B, Llama 3.2 3B, Phi-4-mini (LoRA) | On ölçüt, taban modele göre | İnce ayar üç modelde de bütün ölçütleri iyileştirmiş; kural yazma görevi değil |
| He ve diğ., 2022 [10] | Kodda hata bulma | CuBERT, GNN | Yapay ve gerçek hata test setleri | **Aşağıya bakınız** |

### Araştırma sorumuzla doğrudan ilgili bulgu
Danışmanın önerdiği soru şudur: küçük modeller yapay hatadan gerçek hataya genelleyebilir mi? He ve diğ. [10] bunu kodda hata **bulma** için inceledi. Yapay hatayla
eğitilen model yapay testte kusursuza yakınken, testteki yapay hatalar GitHub'daki gerçek hatalarla değiştirilince kesinlik %7, duyarlılık %56 düşmüş. Yazarlar nedeni
dağılım farkına bağlıyor ve iki aşamalı eğitim öneriyor: önce yapay, sonra gerçek hata. Bizim ilk gözlemimiz (LoRA yapay bozmada iyi, gerçek hatada değil) aynı yönde;
K-53'teki gerçek örnekli eğitim de aynı fikri Sigma kuralı **onarımında** sınıyor. Fark: biz iki veriyi sırayla değil birlikte veriyoruz. Bu, ayrıca denenebilecek bir seçenektir.

## Kaynaklar
1. Wang ve diğ. *RulePilot: An LLM-Powered Agent for Security Rule Generation.* [arXiv:2511.12224](https://arxiv.org/abs/2511.12224)
2. Grattafiori ve diğ. *The Llama 3 Herd of Models.* [arXiv:2407.21783](https://arxiv.org/abs/2407.21783)
3. Microsoft. *Phi-4-Mini Technical Report.* [arXiv:2503.01743](https://arxiv.org/abs/2503.01743)
4. Niloy ve diğ. *Multi-Source Cybersecurity Logs: An ATT&CK-Labeled Dataset and SLM Evaluation.* [arXiv:2606.18190](https://arxiv.org/abs/2606.18190)
5. Davaslioglu, Kompella. *Sigma-Hunter.* [arXiv:2610.09007](https://arxiv.org/abs/2610.09007)
6. Akhtar, Khan, Parkinson. *Fine-Tuning Small Language Models for Solution-Oriented Windows Event Log Analysis.* [arXiv:2605.06330](https://arxiv.org/abs/2605.06330)
7. Dettmers ve diğ. *QLoRA.* [arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
8. Macháček ve diğ. *The Impact of Fine-tuning Large Language Models on Automated Program Repair.* [arXiv:2507.19909](https://arxiv.org/abs/2507.19909)
9. Silva, Fang, Monperrus. *RepairLLaMA.* [arXiv:2312.15698](https://arxiv.org/abs/2312.15698)
10. He, Beurer-Kellner, Vechev. *On Distribution Shift in Learning-based Bug Detectors.* ICML 2022. [arXiv:2204.10049](https://arxiv.org/abs/2204.10049)
