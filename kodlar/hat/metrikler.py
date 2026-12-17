# BENIOKU: Etiketli olaylarla TP/FP/FN/F1 hesaplar (prototip icin).
"""v1 metrik tanimi.
 - TP/FN yalnizca label=='hedef' olaylar uzerinden,
 - FP/TN yalnizca label=='normal' olaylar uzerinden hesaplanir.
 - kapsam_disi / sarmalayici / belirsiz olaylar ana metriklere girmez; eslesme sayilari ayrica raporlanir.
 - Havuz modu: diger kurallarin olaylari da kullanilir; baska kurala ait 'normal' olaylar normal,
   diger etiketler bu kural icin 'kapsam_disi' sayilir (eslesirse elle incelemek uzere listelenir)."""

def etiket_bu_kural_icin(ev, kural_id):
    if ev['target_rule_id'] == kural_id:
        return ev['label']
    return 'normal' if ev['label'] == 'normal' else 'kapsam_disi'

def hesapla(eslesme, olaylar, kural_id):
    """eslesme: event_id -> bool"""
    tp=fp=fn=tn=0; diger={}
    for ev in olaylar:
        lab = etiket_bu_kural_icin(ev, kural_id); m = eslesme[ev['event_id']]
        if lab == 'hedef':
            tp += m; fn += (not m)
        elif lab == 'normal':
            fp += m; tn += (not m)
        else:
            d = diger.setdefault(lab, [0, 0]); d[0] += m; d[1] += 1
    p = tp/(tp+fp) if tp+fp else None
    r = tp/(tp+fn) if tp+fn else None
    f1 = (2*p*r/(p+r) if p is not None and r is not None and p+r else (0.0 if r is not None else None))
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, precision=p, recall=r, f1=f1,
                kapsam_disi_eslesen={k: f'{v[0]}/{v[1]}' for k, v in diger.items()})
