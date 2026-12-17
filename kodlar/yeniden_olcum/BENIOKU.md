# yeniden_olcum

Danışmanın önerdiği ilk adım: 8 kuralın hedef davranışını tanımlamak, olayları bu hedeflere göre etiketlemek ve ana deneyin mevcut onarım çıktılarının başarısını bu etiketlerle yeniden ölçmek. Model yeniden çalıştırılmaz.

| Dosya | Ne işe yarar |
|---|---|
| `hedef_tanimlari.yml` | 8 kuralın hedef davranışı ve kapsam dışı davranışları (kuralın başlık ve açıklamasından yazıldı). |
| `etiketle.py` | Her davranışı her kural için `hedef` / `kapsam_disi` / `sarmalayici` olarak, gerekçesiyle etiketler. Kural eşleşmesini kullanmaz. |
| `yeniden_olc.py` | Ana deneydeki onarılmış kuralları, bozuk kuralları ve hazır SigmaHQ kurallarını bu etiketlerle test bölümünde ölçer: Precision, Recall, F1, geçerlilik, onarım kazancı. |

Çalıştırma (CALISMAMIZ klasöründen):

```
py -3 kodlar\yeniden_olcum\etiketle.py veriler\havuz.jsonl.gz veriler\kahin\bolme.json veriler\yeniden_olcum
py -3 kodlar\yeniden_olcum\yeniden_olc.py
```

Çıktı: `sonuclar_loglar\yeniden_olcum\` (`ozet.json`, `denemeler.csv`).
