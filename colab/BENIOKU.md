# Colab koşusu

`sigma_kosu_tek_dosya.ipynb`, eğitimde görülmeyen hata türlerini (model başına 492 deneme) ve gerçek geçmiş hataları (108 deneme) beş modelle koşturur.
Kod ve veri defterin içindedir.

1. Defteri [Colab](https://colab.research.google.com)'a yükleyin, çalışma zamanını **T4 GPU** yapın.
2. İnce ayarlı modellerin iki GGUF dosyasını Drive'da `sigma_kosu` klasörüne koyun.
3. Hücreleri sırayla çalıştırın ve Drive iznini verin.

Sonuçlar dakikada bir Drive'daki `sigma_kosu` klasörüne yazılır. Oturum koparsa hücreleri yeniden çalıştırın, koşu kaldığı yerden sürer.

Paket kaynak koddan `py -3.13 kodlar/colab/paket_olustur.py` ile yeniden üretilir.
