# BENIOKU: Dogru bir kuraldan 5 yolla bozuk kopyalar uretir ve modele gosterilecek kuraldan kimlik/referanslari siler.
"""Kontrollu bozma: dogru calisan bir SigmaHQ kuralindan, hata yapan ama orijinali bilinen
"onarim gorevleri" uretir. Hoca talimati: bu gorevler gercek kural hatalarindan AYRI raporlanir.

Operatorler (AutoSpec terminolojisinin tersi olarak dusunulebilir):
  deger_sil      : liste degerli bir alandan tek deger cikarir        -> daraltir (FN uretir)
  modifier_sil   : 'contains' modifier'ini kaldirir (tam eslesme)      -> daraltir (FN)
  alan_sil       : cok alanli bir secimden bir alani (AND terimi) siler -> genisletir (FP)
  filtre_sil     : condition'dan 'and not <filtre>' kismini kaldirir    -> genisletir (FP)
  hepsi_birine   : 'all of X*' -> '1 of X*'                              -> genisletir (FP)
"""
import copy, re, yaml

def _secimler(det):
    return [k for k in det if k not in ('condition', 'timeframe')]

def _alan_ogeleri(blok):
    """Bir secim blogundaki (dict ya da dict listesi) her alan icin (yol, anahtar, deger) dondurur."""
    if isinstance(blok, dict):
        for k, v in blok.items():
            yield (None, k, v)
    elif isinstance(blok, list):
        for i, alt in enumerate(blok):
            if isinstance(alt, dict):
                for k, v in alt.items():
                    yield (i, k, v)

def _ayarla(blok, yol, anahtar, yeni=None, sil=False, yeni_anahtar=None):
    hedef = blok if yol is None else blok[yol]
    if sil:
        del hedef[anahtar]
        return
    if yeni_anahtar:
        hedef[yeni_anahtar] = hedef.pop(anahtar)
    else:
        hedef[anahtar] = yeni

def mutantlar(kural):
    det = kural['detection']
    for s in _secimler(det):
        for yol, k, v in list(_alan_ogeleri(det[s])):
            if isinstance(v, list) and len(v) >= 2:
                for i, deger in enumerate(v):
                    m = copy.deepcopy(kural)
                    _ayarla(m['detection'][s], yol, k, yeni=[x for j, x in enumerate(v) if j != i])
                    yield m, dict(op='deger_sil', secim=s, alan=k, deger=str(deger),
                               yon='genisletir' if '|all' in k else 'daraltir')
            if '|contains' in k and '|all' not in k:
                m = copy.deepcopy(kural)
                _ayarla(m['detection'][s], yol, k, yeni_anahtar=k.replace('|contains', ''))
                yield m, dict(op='modifier_sil', secim=s, alan=k, yon='daraltir')
        blok = det[s]
        if isinstance(blok, dict) and len(blok) >= 2:
            for k in list(blok):
                m = copy.deepcopy(kural)
                del m['detection'][s][k]
                yield m, dict(op='alan_sil', secim=s, alan=k, yon='genisletir')
    cond = str(det.get('condition', ''))
    m_f = re.search(r'\s+and\s+not\s+(1 of \w+\*|\w+)', cond)
    if m_f:
        m = copy.deepcopy(kural)
        m['detection']['condition'] = cond.replace(m_f.group(0), '')
        yield m, dict(op='filtre_sil', parca=m_f.group(0).strip(), yon='genisletir')
    for hep in re.findall(r'all of (\w+\*)', cond):
        m = copy.deepcopy(kural)
        m['detection']['condition'] = cond.replace(f'all of {hep}', f'1 of {hep}', 1)
        yield m, dict(op='hepsi_birine', parca=hep, yon='genisletir')

def yaml_yaz(kural):
    return yaml.safe_dump(kural, sort_keys=False, allow_unicode=True, width=1000)

MODEL_ALANLARI = ('title', 'logsource', 'detection')

def model_icin_yaml(kural):
    """Modele gosterilen kural: yalnizca title/logsource/detection. id, references, author vb. cikarilir;
    boylece model SigmaHQ kimliginden orijinal kurali 'hatirlayamaz' (veri kirlenmesi onlemi, karar K-06)."""
    return yaml_yaz({k: kural[k] for k in MODEL_ALANLARI if k in kural})
