# Varyasyonlar ve test verisinin ATT&CK eşlemesi (danışman değerlendirmesi, madde 8 ve 9)

Sayılar: `sonuclar_loglar/atak_esleme.txt`. Kural teknikleri SigmaHQ kurallarının kendi etiketlerinden okundu.

## Varyasyon alt grupları hangi gerçek davranışı temsil ediyor?

Her olay iki şeyi birlikte temsil eder: kuralın hedeflediği davranış (kuralın tekniği) ve komutun yazılış biçimi (alt grup).

| Alt grup | Temsil ettiği durum | ATT&CK karşılığı |
|---|---|---|
| temel | Komutun olağan yazılışı | Kuralın kendi tekniği |
| sıra | Aynı komutun parametre sırası farklı; çoğu araç kabul eder | Ayrı teknik değil; olağan kullanım farkı |
| harf | Büyük/küçük harf karışımı | T1027.010 (harf değişimi açıkça sayılır) |
| boşluk | Fazladan boşluk ya da sekme | T1027.010 (boşluk kullanımı açıkça sayılır) |
| kodlama: komut gizleme | Base64, ters tırnak, `^`, farklı tire işareti (v2'de 5 olay) | T1027.010 |
| kodlama: ad değiştirme | Programın başka adla çalıştırılması (v2'de 12 olay) | T1036.003 |
| yol | Tam yol, göreli yol, SysWOW64, dizin dolaşma | Dizin dolaşma T1027.010; tam yol olağan kullanım farkı |
| zincir | Aynı satırda birden çok komut | T1059.003 (Windows komut kabuğu) bağlamı |
| benzer zararsız | Aynı aracın hedef olmayan kullanımı | Yok; yanlış alarm sınaması |

T1027.010 (Command Obfuscation) tanımı attack.mitre.org sayfasından 16.12.2026'da okundu. Kural × alt grup sayıları log dosyasındadır.

**Sınır:** Olaylar sentetiktir. Eşleme, gerçek saldırılarda bu yazılışların ne sıklıkta görüldüğünü göstermez.

## Saldırı tekniklerinin bölümlere dağılımı

Test hedeflerindeki 19 tekniğin 18'i geliştirme bölümünde de var. Test hedeflerinin yarıdan çoğu iki teknikte toplanıyor:
T1027.004 (csc, 89 davranış) ve T1059.001 (PowerShell). Yani test, aynı saldırı ailelerinin **yeni örneklerini** ölçer;
hiç görülmemiş saldırı ailelerine genellemeyi ölçmez. Yalnız T1112 geliştirmede yok; T1685'in testte hedefi yok.
