# hat

Deneyin ortak yapı taşları. Hem prototip hem ana deney bu dosyaları kullanır; her dosya tek bir işten sorumludur.

| Dosya | Ne işe yarar |
|---|---|
| `bozma.py` | Doğru bir kuraldan 5 yolla (değer silme, `contains` kaldırma, alan silme, filtre silme, `all of` → `1 of`) bozuk kopyalar üretir. Modele gösterilecek kuraldan kimlik ve referansları siler. |
| `istem.py` | Modele gidecek mesajı hazırlar: sistem talimatı, Sigma hatırlatması, amaç cümlesi, bozuk kural ve geri bildirim koşulunda FP/FN örnek olaylar. |
| `duzenleme.py` | Modelin "şunu değiştir" listesini okur ve bozuk kurala uygular. İzin verilen 8 işlemi ve modeli bu işlemlerle sınırlayan JSON şemasını tanımlar. |
| `model.py` | Bilgisayardaki Ollama'ya soru gönderip cevabı alır. Test için iki sahte model içerir: biri kuralı değiştirmez, biri orijinal kuralı döndürür. |
| `degerlendir.py` | Bir kuralı olaylar üzerinde çalıştırıp hangilerinin eşleştiğini söyler. Ana deneyde pySigma + SQLite motorunu kullanır. |
| `yedek_motor.py` | Az sayıda Sigma özelliğini tanıyan basit Python eşleştiricisi; yalnızca hızlı ön kontrol içindir, resmi ölçümde kullanılmadı. |
| `metrikler.py` | Etiketli olaylarla puan hesaplar: TP/FN yalnız "hedef", FP/TN yalnız "normal" olaylardan sayılır. Prototip içindir. |
| `calistir.py` | Prototip deneyini çalıştırır (169 olay, 4 görev). `sigma check` denetimi de bu dosyadadır ve ana deney de onu kullanır. |
| `ozet.py` | Prototip koşusunun sonuç tablosunu çıkarır. |
| `ayarlar.yml` | Prototipin ayarları: dosya yolları, model, sıcaklık, tekrar sayısı, motor. |
