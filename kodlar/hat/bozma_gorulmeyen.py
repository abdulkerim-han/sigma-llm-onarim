# BENIOKU: Egitimde GORULMEYEN kontrollu bozma turleri (K-46, 2. test grubu). bozma.py'deki 5 islem burada kullanilmaz.
import copy, re
from bozma import _secimler, _alan_ogeleri, _ayarla

EKLER = {'ParentImage|endswith': '\\explorer.exe', 'ParentImage|contains': '\\Microsoft Office\\', 'User|contains': 'SYSTEM'}
ALAN = {'Image': 'ParentImage', 'CommandLine': 'ParentCommandLine'}


def _liste(v):
    return list(v) if isinstance(v, list) else [v]


def _harf_degistir(s):
    """Ortaya en yakin, farkli iki komsu harfin yerini degistirir; yoksa None."""
    yer = [i for i in range(len(s) - 1) if s[i].isalpha() and s[i + 1].isalpha() and s[i].lower() != s[i + 1].lower()]
    if len(s.strip()) < 4 or not yer:
        return None
    i = min(yer, key=lambda j: abs(j - len(s) / 2))
    return s[:i] + s[i + 1] + s[i] + s[i + 2:]


def _kisalt(alan, s):
    """Degeri asiri genel parcasina kisaltir: endswith -> uzanti; contains -> ilk iki karakter."""
    if '|endswith' in alan:
        m = re.search(r'\.\w+$', s)
        return m.group(0) if m and m.group(0) != s else None
    if '|contains' in alan and len(s.strip()) >= 4:
        return s[:2]
    return None


def mutantlar_gorulmeyen(kural):
    """(bozuk_kural, bozma_bilgisi) uretir; bozma_bilgisi['op'] K-46'daki tur adidir."""
    det = kural['detection']
    cond = str(det.get('condition', ''))
    kop = lambda: copy.deepcopy(kural)
    for s in _secimler(det):
        filtre = s.startswith('filter')
        for yol, k, v in list(_alan_ogeleri(det[s])):
            temel, *mod = k.split('|')
            bilgi = dict(secim=s, alan=k)
            if 're' in mod:
                continue
            yeni = None
            if 'endswith' in mod:
                yeni = k.replace('|endswith', '|startswith')
            elif 'contains' in mod and 'all' in mod:
                yeni = k.replace('|all', '')
            elif 'contains' in mod and 'windash' not in mod:
                yeni = k.replace('|contains', '|startswith')
            hedef = det[s] if yol is None else det[s][yol]
            if yeni and yeni not in hedef:
                m = kop(); _ayarla(m['detection'][s], yol, k, yeni_anahtar=yeni)
                yield m, dict(bilgi, op='yanlis_operator', yeni=yeni)
            if temel in ALAN:
                yeni = '|'.join([ALAN[temel]] + mod)
                if yeni not in hedef:
                    m = kop(); _ayarla(m['detection'][s], yol, k, yeni_anahtar=yeni)
                    yield m, dict(bilgi, op='yanlis_alan', yeni=yeni)
            if filtre:
                continue
            for op, fn in (('deger_kisaltma', lambda d: _kisalt(k, d)), ('yazim_hatasi', _harf_degistir)):
                for i, d in enumerate(_liste(v)):
                    y = fn(d) if isinstance(d, str) else None
                    if y and y != d:
                        m = kop(); l = _liste(v); l[i] = y
                        _ayarla(m['detection'][s], yol, k, yeni=l if isinstance(v, list) else y)
                        yield m, dict(bilgi, op=op, deger=d, yeni=y)
        if not filtre and isinstance(det[s], dict):
            for alan, deger in EKLER.items():
                if alan not in det[s]:
                    m = kop(); m['detection'][s][alan] = deger
                    yield m, dict(op='fazladan_kosul', secim=s, alan=alan, deger=deger)
    for eski, yeni in (('1 of ', 'all of '), (' or ', ' and '), (' and not ', ' and '), (' and not ', ' or not ')):
        for e in re.finditer(re.escape(eski), cond):
            c = cond[:e.start()] + yeni + cond[e.end():]
            m = kop(); m['detection']['condition'] = c
            yield m, dict(op='baglac_degisimi', parca=f'{eski.strip()} -> {yeni.strip()}', yeni=c)
