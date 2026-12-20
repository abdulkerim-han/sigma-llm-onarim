# BENIOKU: Iki kural surumu arasindaki farki, modelin kullandigi 8 islemlik duzenleme listesine cevirir (K-53).
# cevir(eski, yeni) -> (liste, None) ya da (None, neden). Liste cikar_json + uygula ile calistirilip hedefle karsilastirilir;
# hedefe birebir (sira haric) ulasmayan cift kabul edilmez. Kullanan: kodlar/ince_ayar/veri_hazirla_v2.py
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hat'))
import duzenleme

OZEL = '\0'     # null/true/false: duzenleme bicimi yalniz metin tasir; bu degeri eklemesi gereken cift alinmaz
L = lambda v: [OZEL + str(x) if x is None or isinstance(x, bool) else str(x) for x in (v if isinstance(v, list) else [v])]
haritalar = lambda blok: blok if isinstance(blok, list) else [blok]
def norm_blok(blok):
    """Anahtar, deger ve harita sirasi onemsiz; tek haritali liste = harita."""
    return tuple(sorted(tuple(sorted((a, tuple(sorted(set(L(v))))) for a, v in h.items())) for h in haritalar(blok)))
def norm(det): return ({s: norm_blok(b) for s, b in det.items() if s != 'condition'}, ' '.join(str(det.get('condition')).split()))

def _harita_farki(s, e, y):
    """Ayni secimin iki haritasi arasindaki duzenlemeler."""
    o, eksik, fazla = [], [a for a in y if a not in e], [a for a in e if a not in y]
    for a in list(fazla):                                   # operator / alan degisimi: degerleri en cok ortusen alan
        ad = [(len(set(L(e[a])) & set(L(y[b]))), b) for b in eksik]
        ad = [x for x in ad if x[0] > 0 or (len(L(e[a])) == len(L(y[x[1]])) == 1 and a.split('|')[0] == x[1].split('|')[0])]
        if ad:
            b = max(ad)[1]; o.append(dict(op='rename_field', selection=s, field=a, new_field=b)); eksik.remove(b); fazla.remove(a)
            o += _deger_farki(s, b, L(e[a]), L(y[b]))
    for a in e:
        if a in y: o += _deger_farki(s, a, L(e[a]), L(y[a]))
    o += [dict(op='set_field', selection=s, field=a, values=L(y[a])) for a in eksik]
    return o + [dict(op='remove_field', selection=s, field=a) for a in fazla]
def _deger_farki(s, a, e, y):
    ek, cik = [v for v in y if v not in e], [v for v in e if v not in y]
    if not ek and not cik: return []
    if len(ek) + len(cik) > 3 or len(cik) == len(e): return [dict(op='set_field', selection=s, field=a, values=list(dict.fromkeys(y)))]
    return [dict(op='add_value', selection=s, field=a, value=v) for v in ek] + [dict(op='remove_value', selection=s, field=a, value=v) for v in cik]

def cevir(eski, yeni):
    e, y = eski['detection'], yeni['detection']; o = []
    for s in y:
        if s == 'condition': continue
        if s in e:
            if norm_blok(e[s]) == norm_blok(y[s]): continue
            if isinstance(e[s], dict) and isinstance(y[s], dict): o += _harita_farki(s, e[s], y[s]); continue
            he, hy = haritalar(e[s]), haritalar(y[s])       # liste: alan adlari haritalar arasinda tekrar etmiyorsa alan alan
            ae, ay = [a for h in he for a in h], [a for h in hy for a in h]
            if isinstance(e[s], list) and isinstance(y[s], list) and len(set(ae)) == len(ae) and len(set(ay)) == len(ay) and all(len(h) == 1 for h in he + hy):
                o += _harita_farki(s, {a: v for h in he for a, v in h.items()}, {a: v for h in hy for a, v in h.items()}); continue
        if isinstance(y[s], list) and len(y[s]) > 1: return None, 'liste secimi ifade edilemiyor'
        if s in e: o.append(dict(op='remove_selection', selection=s))
        o.append(dict(op='add_selection', selection=s, fields={a: L(v) for a, v in haritalar(y[s])[0].items()}))
    o += [dict(op='remove_selection', selection=s) for s in e if s != 'condition' and s not in y]
    if norm(e)[1] != norm(y)[1]: o.append(dict(op='set_condition', condition=norm(y)[1]))
    if not o: return None, 'fark yok'
    if OZEL in json.dumps(o, ensure_ascii=False).replace('\\u0000', OZEL): return None, 'null deger ifade edilemiyor'
    if len(o) > 10: return None, '10 duzenlemeden uzun'
    try:
        son = duzenleme.uygula(copy.deepcopy(eski), duzenleme.cikar_json(json.dumps(dict(reason='', edits=o)))[0])
    except duzenleme.DuzenlemeHatasi as h: return None, 'uygulanamadi'
    return (o, None) if norm(son['detection']) == norm(y) else (None, 'hedefe ulasmadi')

# ---------------------------------------------------------------- secim adi degisiklikleri (anlami degistirmeyen yeniden adlandirma)
import fnmatch, itertools, re
def _kosul(kosul, adlar):
    """condition metnini {secim adi: bool} sozlugu alan fonksiyona cevirir; desteklenmeyen bicimde None."""
    def grup(m):
        s = [a for a in adlar if m.group(2) == 'them' or fnmatch.fnmatchcase(a, m.group(2))]
        return '(' + (' and ' if m.group(1) == 'all' else ' or ').join(f'D[{a!r}]' for a in s) + ')' if s else '(BOS)'
    k = ' '.join(str(kosul).split()); parca = []
    for t in re.findall(r"(?:1|any|all) of [\w*]+|[()]|[\w]+|\S", k, re.I):
        m = re.fullmatch(r'(1|any|all) of ([\w*]+)', t, re.I)
        if m: parca.append(grup(re.fullmatch(r'(1|any|all) of ([\w*]+)', t.replace('ALL of', 'all of').replace('All of', 'all of'))or m))
        elif t.lower() in ('and', 'or', 'not') or t in '()': parca.append(t.lower())
        elif t in adlar: parca.append(f'D[{t!r}]')
        else: return None
    try: kod = compile(' '.join(parca), 'k', 'eval')
    except SyntaxError: return None
    return None if 'BOS' in ' '.join(parca) else (lambda D: bool(eval(kod, {'D': D})))
def _esit(f, g, n):
    return f is not None and g is not None and n <= 12 and all(f(b) == g(b) for b in itertools.product((False, True), repeat=n))
secimler = lambda d: [s for s in d if s != 'condition']
def _oz(a, vs):
    """Alan + degerlerin yazimdan bagimsiz hali: operator sirasi ve harf onemsiz; *x* = contains, *x = endswith, x* = startswith."""
    ad, *op = a.split('|'); op = set(op); kal = tuple(sorted(op - {'contains', 'startswith', 'endswith'}))
    if 're' in op: return (ad, tuple(sorted(op)), tuple(sorted(set(L(vs)))))
    on, art = ('*' if op & {'contains', 'endswith'} else ''), ('*' if op & {'contains', 'startswith'} else '')
    v = {re.sub(r'(?<!\\)\*+', '*', on + x.lower() + art) for x in L(vs)}
    return (ad, kal if len(v) > 1 else tuple(k for k in kal if k != 'all'), tuple(sorted(v)))
def _kucuk(d): return {s: tuple(sorted({tuple(sorted(_oz(a, v) for a, v in h.items())) for h in haritalar(d[s])})) for s in secimler(d)}
def yazim_koru(eski, yeni):
    """Yeni surumde yalniz yazimi degisen alan/degerleri (ayni _oz) eski yazimiyla birakir; gercek degisiklik kalir."""
    e, y = eski['detection'], copy.deepcopy(yeni['detection'])
    for s in secimler(y):
        if s not in e: continue
        E = {_oz(a, v): (a, v) for h in haritalar(e[s]) for a, v in h.items()}
        def don(h):
            n = {}
            for a, v in h.items():
                a2, v2 = E.get(_oz(a, v), (a, v)); n[a2 if a2 not in n and (a2 == a or a2 not in h) else a] = v2
            return n if len(n) == len(h) else h
        y[s] = [don(h) for h in y[s]] if isinstance(y[s], list) else don(y[s])
        if {_oz(a, v) for h in haritalar(y[s]) for a, v in h.items()} != {_oz(a, v) for h in haritalar(yeni['detection'][s]) for a, v in h.items()}: y[s] = yeni['detection'][s]
    return dict(yeni, detection=y)

def ad_koru(eski, yeni):
    """Yeni surumde yalniz adi degisen secimlere eski adini geri verir; kosulun anlami ayni kalmazsa yeni surum oldugu gibi doner."""
    e, y = eski['detection'], yeni['detection']; ke, ky = _kucuk(e), _kucuk(y); esle = {}
    deger = lambda b: {v for h in b for *_, vs in h for v in vs}
    bosE = [s for s in ke if s not in ky]
    for s in [s for s in ky if s not in ke]:
        ad = sorted(((1.0 if ke[t] == ky[s] else len(deger(ke[t]) & deger(ky[s])) / max(1, len(deger(ke[t]) | deger(ky[s])))), t) for t in bosE)
        if ad and ad[-1][0] >= 0.5: esle[s] = ad[-1][1]; bosE.remove(ad[-1][1])
    if not esle: return yeni
    Y = secimler(y); yeniad = [esle.get(s, s) for s in Y]; f = _kosul(y['condition'], Y); F = lambda b: f(dict(zip(Y, b)))
    degis = re.sub(r'\w+(?!\*)', lambda m: esle.get(m.group(0), m.group(0)), str(y['condition']))
    for c in (e['condition'], y['condition'], degis):
        g = _kosul(c, yeniad)
        if f and g and _esit(F, lambda b: g(dict(zip(yeniad, b))), len(Y)):
            return dict(yeni, detection={**{esle.get(s, s): y[s] for s in Y}, 'condition': c})
    return yeni

def es_anlamli(eski, yeni):
    """Yalniz bicim farki: ayni bloklar (harf buyuklugu onemsiz) ve ayni mantik."""
    ke, ky = _kucuk(eski['detection']), _kucuk(yeni['detection'])
    if set(ke.values()) != set(ky.values()): return False
    v = sorted(set(ke.values())); fe, fy = _kosul(eski['detection']['condition'], list(ke)), _kosul(yeni['detection']['condition'], list(ky))
    if not fe or not fy: return False
    return _esit(lambda b: fe({s: b[v.index(k)] for s, k in ke.items()}), lambda b: fy({s: b[v.index(k)] for s, k in ky.items()}), len(v))
