# Onarım Çıktılarının Bağımsız Etiketlerle Yeniden Ölçülmesi

10.11.2026 · Kerim

## Yapılan İş

Danışmanın önerdiği ilk adım uygulanmıştır: 8 kuralın hedef davranışı tanımlanmış, olaylar bu hedeflere göre etiketlenmiş ve ana deneyin mevcut onarım çıktıları, model yeniden çalıştırılmadan bu etiketlerle ölçülmüştür. Bağımsız etiketlerle ölçüldüğünde onarılmış kurallar başlangıç kuralını iyileştirmemiştir: ortalama onarım kazancı amaç koşulunda −0,03, geri bildirim koşulunda −0,16'dır.

1. **Tespit amacının tanımı.** Her kural için yakalanması gereken davranış ve kapsam dışı davranışlar, kuralın başlığı ve açıklamasından yazılmıştır.
2. **Etiketleme.** Verideki 4.147 davranış (bölüm, program, komut satırı), her kural için "hedef" veya "kapsam dışı" olarak, gerekçesiyle etiketlenmiştir. Etiketlemede kuralın eşleşme sonucu kullanılmamıştır. Hedef komutu kendisi çalıştırmayan üst kabuk satırları (örneğin `cmd /c "net user /add ..."`) ölçüme alınmamıştır.
3. **Yeniden ölçüm.** 8 kurala ait 13 görevdeki 78 onarım denemesi, hazır SigmaHQ kuralları ve bozuk başlangıç kuralları, modele gösterilmemiş test bölümünde pySigma ile çalıştırılmıştır. Ana deneyde modele gösterilen FP/FN örnekleri düzeltme bölümünden alınmıştı.

## Hedef Tanımları

Seçilen 8 kural, ana deneyde onarım çıktısı bulunan ve hedef davranışı tek bir komutla tanımlanabilen kurallardır.

| Kural | Yakalanması gereken davranış | Kapsam dışı (örnek) | Testteki hedef sayısı |
| --- | --- | --- | --: |
| New User Created Via Net.EXE | net.exe/net1.exe ile `user ... /add` komutuyla yeni hesap oluşturma | Var olan hesabı gruba ekleme (`net localgroup ... /add`), hesap listeleme | 2 |
| Imports Registry Key From a File | regedit.exe ile bir dosyadaki anahtarların kayıt defterine içe aktarılması | Dışa aktarma (`regedit /E`), argümansız açılış | 1 |
| Scheduled Task Creation Via Schtasks.EXE | Kullanıcı hesabıyla `schtasks /create` | `/delete`, `/run`, `/change`, `/query`; sistem hesabıyla oluşturma | 5 |
| Stop Windows Service Via Sc.EXE | `sc stop` ile hizmet durdurma | sc.exe'nin diğer alt komutları | 1 |
| Suspicious Execution of Powershell with Base64 | PowerShell'in kodlanmış komut parametresiyle (`-EncodedCommand`, `-enc`, `-e` ...) base64 yük verilerek başlatılması | Kodlanmış komut parametresi olmayan PowerShell çalıştırmaları (örneğin `-Encoding`) | 16 |
| PowerShell Base64 Encoded Invoke Keyword | PowerShell komut satırında, çözüldüğünde `Invoke-` çağrısı içeren base64 yük | Yükte Invoke- çağrısı olmayan kodlu PowerShell | 13 |
| Change PowerShell Policies to an Insecure Level | Çalıştırma politikasının Bypass veya Unrestricted düzeyine getirilmesi (`-ExecutionPolicy` parametresi veya `Set-ExecutionPolicy`) | RemoteSigned, Default düzeyleri; parametresiz çalıştırma | 10 |
| Sysmon Configuration Update | `Sysmon64.exe -c <yapılandırma dosyası>` ile yapılandırma güncelleme | Argümansız `-c` (yalnızca mevcut yapılandırmayı gösterir), kurulum (`-i`) | 0 |

Tanımlar `kodlar/yeniden_olcum/hedef_tanimlari.yml`, hedef olarak etiketlenen satırlar gerekçeleriyle `veriler/yeniden_olcum/etiket_listesi.csv` dosyasındadır.

## Hazır Kuralların Başarısı

Hazır SigmaHQ kurallarının 6'sı test bölümünde hatasızdır; iki kuralda gerçek yanlış alarm görülmüştür.

| Kural | Hedef | TP | FP | FN | Precision | Recall | F1 |
| --- | --: | --: | --: | --: | --: | --: | --: |
| New User Created Via Net.EXE | 2 | 2 | 2 | 0 | 0,50 | 1,00 | 0,67 |
| Imports Registry Key From a File | 1 | 1 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| Scheduled Task Creation Via Schtasks.EXE | 5 | 5 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| Stop Windows Service Via Sc.EXE | 1 | 1 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| Suspicious Execution of Powershell with Base64 | 16 | 16 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| PowerShell Base64 Encoded Invoke Keyword | 13 | 13 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| Change PowerShell Policies to an Insecure Level | 10 | 10 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| Sysmon Configuration Update | 0 | 0 | 1 | 0 | 0,00 | – | 0,00 |

- **New User Created Via Net.EXE:** `net localgroup "Remote Desktop Users" /Add DefaultAccount` komutunu yeni hesap oluşturma olarak yakalamaktadır. Kuralın aradığı "user" ve "add" ifadeleri grup adında ve `/Add` anahtarında geçmektedir.
- **Sysmon Configuration Update:** Yalnızca mevcut yapılandırmayı gösteren argümansız `Sysmon64.exe -c` komutunu yapılandırma güncellemesi olarak yakalamaktadır. Test bölümünde bu kuralın hedefi bulunmadığından recall hesaplanamamaktadır.

## Onarım Çıktılarının Yeniden Ölçümü

Geri bildirim koşulunda geçerli kural oranı %36, geçerli kuralların test F1 ortalaması 0,04 ve onarım kazancı −0,16 olmuştur; amaç koşulunda kurallar başlangıç düzeyinde kalmıştır.

| Koşul | Geçerlilik | Precision | Recall | F1 | Başlangıç F1 | Onarım kazancı |
| --- | --: | --: | --: | --: | --: | --: |
| Amaç | 25/39 (%64) | 0,33 | 0,60 | 0,27 | 0,27 | −0,03 |
| Geri bildirim | 14/39 (%36) | 0,21 | 0,26 | 0,04 | 0,27 | −0,16 |

Precision, Recall, F1 ve onarım kazancı geçerli çıktılar üzerinden ortalamadır; onarım kazancı = onarılmış kuralın F1'i − başlangıç (bozuk) kuralın F1'i. Geçerli çıktıların amaç koşulunda 6'sı başlangıç kuralını iyileştirmiş, 13'ü değiştirmemiş, 6'sı kötüleştirmiştir; geri bildirim koşulunda bu sayılar 1, 8 ve 5'tir. Hiçbir onarılmış kural testte F1 = 1'e ulaşmamıştır.

**Kural bazında (test bölümü)**

| Kural | Koşul | Geçerli | Precision | Recall | F1 | Başlangıç F1 | Onarım kazancı |
| --- | --- | --: | --: | --: | --: | --: | --: |
| New User Created Via Net.EXE | Amaç | 8/9 | 0,29 | 0,88 | 0,36 | 0,28 | 0,06 |
| New User Created Via Net.EXE | Geri bildirim | 3/9 | 0,04 | 0,33 | 0,03 | 0,28 | −0,26 |
| Suspicious Execution of Powershell with Base64 | Amaç | 7/9 | 0,64 | 0,55 | 0,41 | 0,51 | −0,17 |
| Suspicious Execution of Powershell with Base64 | Geri bildirim | 3/9 | 1,00 | 0,02 | 0,04 | 0,51 | −0,47 |
| Stop Windows Service Via Sc.EXE | Amaç | 5/6 | 0,02 | 0,20 | 0,01 | 0,02 | −0,01 |
| Stop Windows Service Via Sc.EXE | Geri bildirim | 3/6 | 0,02 | 0,33 | 0,01 | 0,02 | 0,00 |
| PowerShell Base64 Encoded Invoke Keyword | Amaç | 1/3 | 0,22 | 1,00 | 0,37 | 0,37 | 0,00 |
| PowerShell Base64 Encoded Invoke Keyword | Geri bildirim | 1/3 | 0,23 | 1,00 | 0,37 | 0,37 | 0,01 |
| Change PowerShell Policies to an Insecure Level | Amaç | 0/3 | – | – | – | 0,00 | – |
| Change PowerShell Policies to an Insecure Level | Geri bildirim | 1/3 | – | 0,00 | 0,00 | 0,00 | 0,00 |
| Imports Registry Key From a File | Amaç | 1/3 | – | 0,00 | 0,00 | 0,00 | 0,00 |
| Imports Registry Key From a File | Geri bildirim | 1/3 | – | 0,00 | 0,00 | 0,00 | 0,00 |
| Scheduled Task Creation Via Schtasks.EXE | Amaç | 1/3 | 0,50 | 1,00 | 0,67 | 0,67 | 0,00 |
| Scheduled Task Creation Via Schtasks.EXE | Geri bildirim | 0/3 | – | – | – | 0,67 | – |
| Sysmon Configuration Update | Amaç | 2/3 | 0,00 | – | 0,00 | 0,00 | 0,00 |
| Sysmon Configuration Update | Geri bildirim | 2/3 | 0,00 | – | 0,00 | 0,00 | 0,00 |

“–”: geçerli çıktı yok ya da kural hiçbir olay yakalamadığı için değer tanımsız. Deneme bazında sonuçlar `sonuclar_loglar/yeniden_olcum/denemeler.csv` dosyasındadır.

## Değerlendirme ve Sonraki Adım

Bağımsız etiketlerle yapılan ölçüm, orijinal kurala göre yapılan önceki ölçümle aynı yönde sonuç vermiştir: FP/FN örnekleri gösterilen model kuralları iyileştirmemiş, daha düşük geçerlilik ve daha düşük F1 üretmiştir.

- **Daralma ve genişleme.** Geri bildirim koşulunda bazı kurallar aşırı daralmış, bazıları aşırı genişlemiştir.
  - Kodlanmış PowerShell kuralı neredeyse hiçbir hedefi yakalayamayacak kadar daralmıştır (Recall = 0,02).
  - net user kuralı çok sayıda kapsam dışı olayı yakalayacak kadar genişlemiştir (Precision = 0,04).
- **Sınırlılıklar.**
  - Ölçüm 8 kural ve 78 denemeyle sınırlıdır.
  - Bazı kuralların test bölümünde yalnızca 1–2 hedef olayı vardır; Sysmon kuralının testte hedefi yoktur.
  - Etiketlerin ikinci bir kişi tarafından `etiket_listesi.csv` üzerinden kontrol edilmesi uygun olacaktır.
- **Sonraki adım.** Değerlendirme düzeni bu küçük deneyde doğrulandıktan sonra daha fazla kurala ve sıfırdan kural üretimi görevine geçilecektir.
