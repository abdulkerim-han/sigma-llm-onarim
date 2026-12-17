# Kurulum ve çalıştırma

Windows 11 ve Python 3.13 ile kullanıldı. Bütün komutlar deponun ana klasöründen, PowerShell'de çalışır.

## 1. Python paketleri
```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 -m pip install --no-deps sigma-cli==3.1.0
$env:PYTHONIOENCODING = "utf-8"
```
sigma-cli 3.1.0 resmî olarak pySigma 2'den eskisini ister. Deneyler bu bileşimle yapıldığı için `--no-deps` gereklidir.

## 2. Modeller
[Ollama](https://ollama.com) kurulduktan sonra:
```powershell
ollama pull llama3.1:8b
ollama pull phi4-mini
ollama pull gemma3:4b
```
İnce ayarlı iki model (4,9 GB ve 2,5 GB) boyutları nedeniyle depoda yoktur. `kodlar/ince_ayar/` altındaki defterlerle Colab'da yeniden
eğitilebilir. Yeniden eğitilen model birebir aynı çıkmayabilir.

GGUF dosyaları `modeller/` klasörüne konduktan sonra:
```powershell
cd modeller
ollama create llama3.1-sigma -f Modelfile_llama3.1-sigma
ollama create phi4-mini-sigma -f Modelfile_phi4-mini-sigma
cd ..
```

## 3. Modelsiz çalışan analizler
Kayıtlı çıktılardan sonuçları yeniden hesaplar:
```powershell
py -3.13 kodlar/analiz/istatistik_v2.py
py -3.13 kodlar/analiz/hata_turu_onarim.py
```

## 4. Deney
```powershell
py -3.13 kodlar/yeni_deney/deney.py --sinir 1 --tekrar 1
py -3.13 kodlar/yeni_deney/deney.py
py -3.13 kodlar/yeni_deney/deney.py --devam sonuclar_loglar/yeni_deney_<zaman>
```
İlki kısa deneme, ikincisi tam deney, üçüncüsü yarıda kalan koşuyu sürdürür. Ayrıntılar: [yeni_deney/BENIOKU.md](kodlar/yeni_deney/BENIOKU.md).
Ekran kartı yetmezse [Colab defteri](colab/BENIOKU.md) kullanılabilir.

## 5. Depoda olmayan veri
SigmaHQ deposunun kopyası eklenmedi. İnce ayar verisini yeniden hazırlamak için
[SigmaHQ/sigma](https://github.com/SigmaHQ/sigma) deposunun `ddf1d4f87fd283513ac1dbf7e178c8a4064047df` sürümünü zip olarak indirip
`veriler/sigmahq_depo/sigma_master.zip` adıyla kaydedin, `rules/windows/process_creation` içindeki kuralları da
`veriler/sigmahq_depo/process_creation/` klasörüne çıkarın.
