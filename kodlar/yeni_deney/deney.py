# BENIOKU: Danismanin cercevesindeki yeni deney. 8 kural, kurala ozgu hedef/kapsam disi etiketleri ile iki gorev:
#   (1) duzeltme: mevcut kurali duzeltme -> kosullar: amac | geri_bildirim (FP/FN ornekleri, en fazla 3 tur)
#   (2) uretim:   sifirdan kural uretme -> kosullar: aciklama | ornekli (etiketli ornek olaylar) | dongu (ornekli + en fazla 3 tur)
# Ornekler ve geri bildirim yalniz gelistirme (duzeltme) bolumunden; aday kural dogrulama bolumunde secilir;
# nihai olcum test bolumunde. Olcutler: precision, recall, F1, gecerlilik, onarim kazanci (+ ornek kopyalama).
#
# Kullanim (CALISMAMIZ klasorunden, Ollama acik):
#   py -3 kodlar\yeni_deney\deney.py                       # tam deney (iki gorev)
#   py -3 kodlar\yeni_deney\deney.py --sinir 1             # kisa deneme: her gorevden 1 is
#   py -3 kodlar\yeni_deney\deney.py --gorevler veriler\kahin\gorevler_gorulmeyen.json   # 2. test grubu (K-46)
#   py -3 kodlar\yeni_deney\deney.py --devam sonuclar_loglar\yeni_deney_<zaman>   # kesilen deneye devam
#   py -3 kodlar\yeni_deney\deney.py --ozet sonuclar_loglar\yeni_deney_<zaman>    # yalniz ozet tablolari
import argparse, copy, gzip, hashlib, json, os, random, re, statistics, sys, time, collections

KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOD, '..', 'hat'))
import yaml
from degerlendir import Degerlendirici, DonusturmeHatasi
from istem import SISTEM, KAHIN_ALANLARI, istem_kur, yaml_cikar, yapisal_denetim, _olay_metni
import duzenleme
from bozma import yaml_yaz
from model import Ollama
from calistir import sigma_check

BOLUMLER = ('duzeltme', 'dogrulama', 'test')
GIZLI = {'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}

ap = argparse.ArgumentParser()
ap.add_argument('--kok', default='.')
ap.add_argument('--model', default='llama3.1:8b')
ap.add_argument('--tekrar', type=int, default=3)
ap.add_argument('--tur', type=int, default=3, help='geri bildirim dongusunde en fazla tur')
ap.add_argument('--ornek', type=int, default=5, help='her turda en fazla FP ve FN ornegi')
ap.add_argument('--sozdizimi', type=int, default=2, help='gecersiz cikti icin yeniden deneme')
ap.add_argument('--gorev', default='hepsi', choices=['hepsi', 'duzeltme', 'uretim'])
ap.add_argument('--sinir', type=int, default=0, help='her gorev turunden en fazla bu kadar is (deneme icin)')
ap.add_argument('--motor', default='pysigma', choices=['pysigma', 'yedek'])
ap.add_argument('--sigma', default='modul', help="sigma check: 'modul' (Python modulu) veya 'yok'")
ap.add_argument('--sahte', action='store_true', help='Ollama yerine sahte model (yalniz hat denemesi)')
ap.add_argument('--kurallar', default='', help='virgulle ayrilmis kural adlari (bos: amaclar.yml icindeki hepsi)')
ap.add_argument('--gorevler', default='', help='K-46: 1. grup ve gercek hatalar yerine bu dosyadaki duzeltme gorevleri (tur_grubu=gorulmeyen_bozma)')
ap.add_argument('--devam')
ap.add_argument('--ozet')
a = ap.parse_args()
yol = lambda p: os.path.join(a.kok, p)

# ---------------------------------------------------------------- veri ve etiketler
satirlar = json.load(open(yol('veriler/kahin/degerlendirme_olaylari.json'), encoding='utf-8'))
for i, s in enumerate(satirlar):
    s['event_id'] = f'r{i}'
bolum_of, temsilci, bilgi = {}, {}, {}
for s in satirlar:
    bolum_of.setdefault(s['anahtar'], s['bolum'])
    temsilci.setdefault(s['anahtar'], s)
    bilgi.setdefault(s['anahtar'], (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or ''))
E = json.load(gzip.open(yol('veriler/yeniden_olcum/etiketler.json.gz'), 'rt', encoding='utf-8'))['etiketler']
amaclar = yaml.safe_load(open(os.path.join(KOD, 'amaclar.yml'), encoding='utf-8'))
KURALLAR = list(amaclar)
if a.kurallar:
    istenen = [k.strip() for k in a.kurallar.split(',') if k.strip()]
    bilinmeyen = [k for k in istenen if k not in amaclar]
    if bilinmeyen:
        sys.exit(f'[!] amaclar.yml icinde yok: {bilinmeyen}')
    KURALLAR = istenen
hedef, disari = {}, {}
for k in KURALLAR:
    et = {(s['bolum'], s['Image'].lower(), s['CommandLine']): s['etiket'] for s in E[k]}
    hedef[k] = {a_ for a_, b in bilgi.items() if et.get(b) == 'hedef'}
    disari[k] = {a_ for a_, b in bilgi.items() if et.get(b) == 'sarmalayici'}
gorevler_ham = json.load(open(yol('veriler/kahin/gorevler.json'), encoding='utf-8'))
orijinal = {}
for g in gorevler_ham:
    orijinal.setdefault(g['kural_id'], g['orijinal_yaml'])
# K-30: yeni kurallarin hazir SigmaHQ metni veriler/sigmahq/<kural>.yml dosyasindan okunur (varsa). Metni olmayan
# kuralda duzeltme gorevi ve hazir kural olcumu atlanir; uretim gorevi calisir.
for k in KURALLAR:
    p = yol(os.path.join('veriler', 'sigmahq', f'{k}.yml'))
    if k not in orijinal and os.path.exists(p):
        orijinal[k] = open(p, encoding='utf-8').read()

def olc(eslesen, kural, bolum):
    H = {x for x in hedef[kural] if bolum_of[x] == bolum}
    M = {x for x in eslesen if bolum_of[x] == bolum and x not in disari[kural]}
    tp, fp, fn = len(M & H), len(M - H), len(H - M)
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
    return dict(TP=tp, FP=fp, FN=fn, precision=p, recall=r, F1=f)

def hatalar(eslesen, kural, rnd):
    """Gelistirme (duzeltme) bolumundeki FP ve FN anahtarlari; en fazla a.ornek tanesi secilir."""
    fp = sorted(x for x in eslesen if bolum_of[x] == 'duzeltme' and x not in hedef[kural] and x not in disari[kural])
    fn = sorted(x for x in hedef[kural] if bolum_of[x] == 'duzeltme' and x not in eslesen)
    return (sorted(rnd.sample(fp, min(a.ornek, len(fp)))), sorted(rnd.sample(fn, min(a.ornek, len(fn)))), len(fp), len(fn))

def model_yaml(tam):
    k = yaml.safe_load(tam)
    return yaml_yaz({x: k[x] for x in ('title', 'logsource', 'detection') if x in k})

def degerler(x):
    if isinstance(x, dict):
        for v in x.values(): yield from degerler(v)
    elif isinstance(x, list):
        for v in x: yield from degerler(v)
    elif isinstance(x, str):
        yield x

def kopya_var(metin, gosterilen, kural, baslangic=''):
    """Ornek kopyalama: kural, modele gosterilen bir olayin komut satirindan en az 15 karakterlik bir degeri
    aynen tasiyor ve bu deger test bolumundeki hicbir hedef olayda gecmiyorsa (genellemeyen, ezberlenmis deger)."""
    try:
        det = yaml.safe_load(metin).get('detection', {})
    except Exception:
        return False
    olay = [(temsilci[x].get('CommandLine') or '').lower() for x in gosterilen]
    test_hedef = [(temsilci[x].get('CommandLine') or '').lower() for x in hedef[kural] if bolum_of[x] == 'test']
    for v in degerler({k: v for k, v in det.items() if k != 'condition'}):
        v2 = v.lower().strip('*')
        if len(v2) >= 15 and v2 not in baslangic.lower() and any(v2 in o for o in olay) \
                and not any(v2 in t for t in test_hedef):
            return True
    return False

# ---------------------------------------------------------------- model ve denetim
class Sahte:
    ad = 'sahte'
    yanit_yaml = ''
    def sor(self, sistem, istem, tohum, bicim=None):
        m = json.dumps({'reason': 'sahte', 'edits': []}) if bicim else f"```yaml\n{self.yanit_yaml}\n```"
        return dict(metin=m, sure_sn=0, girdi_token=None, cikti_token=None)

model = Sahte() if a.sahte else Ollama(a.model, 'http://localhost:11434', 0.7, 8192, 1500)
deg = None

def anahtarlar(metin):
    m = deg.calistir(metin)
    return {satirlar[int(eid[1:])]['anahtar'] for eid, v in m.items() if v}

class _TekAnahtarYukleyici(yaml.SafeLoader):
    """YAML ozelligine uygun: ayni eslemede yinelenen anahtar hatadir (safe_load sonuncuyu sessizce alir). K-29."""

def _tek_anahtar_esleme(loader, node, deep=False):
    goruldu = set()
    for k_node, _ in node.value:
        anahtar = loader.construct_object(k_node, deep=deep)
        if anahtar in goruldu:
            raise yaml.constructor.ConstructorError(None, None, f'duplicate key {anahtar!r}', k_node.start_mark)
        goruldu.add(anahtar)
    return loader.construct_mapping(node, deep)

_TekAnahtarYukleyici.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _tek_anahtar_esleme)

def yinelenen_anahtar(metin):
    try:
        yaml.load(metin.split('\n---\n')[0], Loader=_TekAnahtarYukleyici)
    except yaml.constructor.ConstructorError as e:
        if 'duplicate key' in str(e):
            return (f'YAML error: {e}\nEach key may appear only once in a mapping; put all values of a field in one '
                    'list, or use separate named selections combined in the condition.')
    except yaml.YAMLError:
        pass   # diger YAML hatalari yapisal_denetim'de raporlanir
    return None

def denetle(metin):
    hata = yinelenen_anahtar(metin)
    if hata:
        return hata, None
    hata, _ = yapisal_denetim(metin)
    if hata:
        return hata, None
    if a.sigma != 'yok':
        ok, sc = sigma_check(a.sigma, metin, deg.tmp)
        if ok is False:
            return 'sigma check: ' + sc[-600:], None
    try:
        return None, anahtarlar(metin)
    except DonusturmeHatasi as x:
        return str(x)[:600], None

SISTEM_URETIM = ("You are a detection engineer. You write Sigma rules for Windows process_creation logs. "
                 "Reply with exactly one Sigma rule inside a ```yaml code block. The rule must contain title, "
                 "logsource (category: process_creation, product: windows) and detection.\n\n" + SISTEM.split('\n\n', 1)[1])
ALAN_LISTESI = 'Image, OriginalFileName, CommandLine, ParentImage, ParentCommandLine, User'

def olaylar_metni(baslik, anahtar_listesi):
    return baslik + '\n' + '\n'.join(f"  - event {i+1}:\n{_olay_metni(temsilci[x], KAHIN_ALANLARI)}"
                                      for i, x in enumerate(anahtar_listesi))

def istem_uretim(amac, ornek_h=(), ornek_d=(), onceki=None, fp=(), fn=(), hata=None):
    p = [f"Write a Sigma rule that detects the following behavior in Windows process creation (Sysmon Event ID 1) logs:\n{amac}",
         f"Available log fields: {ALAN_LISTESI}."]
    if ornek_h:
        p.append(olaylar_metni('Example events that the rule MUST match (target behavior):', ornek_h))
    if ornek_d:
        p.append(olaylar_metni('Example events that the rule must NOT match (out of scope):', ornek_d))
    if onceki:
        p.append(f"Your previous rule:\n```yaml\n{onceki.strip()}\n```")
        if fn: p.append(olaylar_metni('On development events your previous rule MISSED these target events. It MUST match them:', fn))
        if fp: p.append(olaylar_metni('On development events your previous rule MATCHED these out-of-scope events. It must NOT match them:', fp))
        p.append('Revise the rule. Do not just list these exact strings; the rule should generalize to unseen variants of the same behavior.')
    elif ornek_h or ornek_d:
        p.append('Do not just list these exact strings; the rule should generalize to unseen variants of the same behavior.')
    if hata:
        p.append(f"Your previous answer was not a valid Sigma rule. Error:\n{hata}\nReturn a corrected, valid rule.")
    return '\n\n'.join(p)

def uret(istem_fn, tohum, denemeler):
    """Uretim: model tam kural yazar. Gecersizse hata mesajiyla en fazla a.sozdizimi kez yeniden istenir."""
    hata = None
    for d in range(a.sozdizimi + 1):
        istem = istem_fn(hata)
        y = model.sor(SISTEM_URETIM, istem, tohum + d)
        metin, _ = yaml_cikar(y['metin'])
        hata, es = denetle(metin)
        denemeler.append(dict(istem=istem, yanit=y, hata=hata))
        if not hata:
            return metin, es
    return None, None

def duzelt(mevcut, amac, kosul, fp, fn, tohum, denemeler):
    """Duzeltme: model JSON duzenleme listesi verir, duzenlemeler mevcut kurala kodla uygulanir (K-21, K-22)."""
    hata = None
    for d in range(a.sozdizimi + 1):
        istem = istem_kur(kosul, mevcut, amac, [temsilci[x] for x in fp], [temsilci[x] for x in fn], None, kip='kahin')
        istem += '\n\n' + duzenleme.ISTEM_SONU_JSON
        if hata:
            istem += f"\n\nYour previous edits could not be applied or produced an invalid rule. Error:\n{hata}\nReturn corrected edits."
        y = model.sor(duzenleme.SISTEM_DUZENLEME_JSON, istem, tohum + d, bicim=duzenleme.SEMA)
        edits = None
        try:
            edits, neden = duzenleme.cikar_json(y['metin'])
            metin = yaml_yaz(duzenleme.uygula(yaml.safe_load(mevcut), edits))
            hata = None
        except duzenleme.DuzenlemeHatasi as x:
            metin, hata = None, str(x)
        es = None
        if not hata:
            hata, es = denetle(metin)
        denemeler.append(dict(istem=istem, yanit=y, hata=hata, duzenlemeler=edits))
        if not hata:
            return metin, es, edits
    return None, None, None

def sec(adaylar, kural):
    """Aday kural secimi dogrulama bolumunde: en yuksek F1 (esitlikte erken tur)."""
    if not adaylar:
        return None
    return max(adaylar, key=lambda c: (c['dogrulama']['F1'] if c['dogrulama']['F1'] is not None else -1, -c['tur']))

def aday(tur, metin, es, kural, **ek):
    return dict(tur=tur, metin=metin, gelistirme=olc(es, kural, 'duzeltme'), dogrulama=olc(es, kural, 'dogrulama'),
                _es=es, **ek)

# ---------------------------------------------------------------- isler
def isler_duzeltme():
    out = []
    if a.gorevler:
        return [dict(gorev='duzeltme', is_id=g['gorev_id'], kural_id=g['kural_id'], tur_grubu='gercek_gecmis' if g.get('tur') == 'gercek_gecmis' else 'gorulmeyen_bozma',   # K-50: 3b grubu
                     baslangic=g['model_yaml'], bozma=g['bozma'])
                for g in json.load(open(yol(a.gorevler), encoding='utf-8')) if g['kural_id'] in KURALLAR]
    for k in KURALLAR:   # gercek hata: hazir kural gelistirmede hata yapiyorsa
        if k not in orijinal:
            continue
        out.append(dict(gorev='duzeltme', is_id=f'gercek__{k}', kural_id=k, tur_grubu='gercek_hata', baslangic=model_yaml(orijinal[k])))
    for g in gorevler_ham:   # kontrollu bozma gorevleri
        if g['kural_id'] in KURALLAR:
            out.append(dict(gorev='duzeltme', is_id=g['gorev_id'], kural_id=g['kural_id'], tur_grubu='kontrollu_bozma',
                            baslangic=g['model_yaml'], bozma=g['bozma']))
    return out

def isler_uretim():
    return [dict(gorev='uretim', is_id=f'uretim__{k}', kural_id=k, tur_grubu='uretim') for k in KURALLAR]

def ornek_sec(kural):
    """Uretim icin gelistirme bolumunden sabit ornekler: hedefler + hedefe en cok benzeyen kapsam disi olaylar
    (ayni program adi), yetmezse rastgele kapsam disi olaylar."""
    rnd = random.Random('ornek|' + kural)
    H = sorted(x for x in hedef[kural] if bolum_of[x] == 'duzeltme')
    D = sorted(x for x in bolum_of if bolum_of[x] == 'duzeltme' and x not in hedef[kural] and x not in disari[kural])
    progs = {bilgi[x][1].split('\\')[-1] for x in H}
    benzer = [x for x in D if bilgi[x][1].split('\\')[-1] in progs]
    oh = sorted(rnd.sample(H, min(a.ornek, len(H))))
    od = sorted(rnd.sample(benzer, min(a.ornek, len(benzer))))
    if len(od) < a.ornek:
        kalan = [x for x in D if x not in od]
        od += sorted(rnd.sample(kalan, a.ornek - len(od)))
    return oh, od

def calis_duzeltme(isi, kosul, t, tohum):
    k, amac = isi['kural_id'], amaclar[isi['kural_id']]
    es0 = anahtarlar(isi['baslangic'])
    bas = {b: olc(es0, k, b) for b in BOLUMLER}
    rnd = random.Random(f"{isi['is_id']}|{t}")
    turlar, adaylar, mevcut, es_mevcut, gosterilen = [], [], isi['baslangic'], es0, set()
    for tur in range(1, (a.tur if kosul == 'geri_bildirim' else 1) + 1):
        fp, fn, nfp, nfn = hatalar(es_mevcut, k, rnd) if kosul == 'geri_bildirim' else ([], [], 0, 0)
        if kosul == 'geri_bildirim' and tur > 1 and not (fp or fn):
            break   # gelistirmede hata kalmadi
        gosterilen |= set(fp) | set(fn)
        den = []
        metin, es, edits = duzelt(mevcut, amac, kosul, fp, fn, tohum + 100 * tur, den)
        turlar.append(dict(tur=tur, fp_gosterilen=len(fp), fn_gosterilen=len(fn), gelistirme_fp=nfp, gelistirme_fn=nfn,
                           denemeler=den, kural=metin, duzenlemeler=edits))
        if metin is None:
            break
        adaylar.append(aday(tur, metin, es, k, duzenlemeler=edits))
        mevcut, es_mevcut = metin, es
    s = sec(adaylar, k)
    sonuc = dict(baslangic=bas, turlar=turlar, gecerli=s is not None)
    if s:
        sonuc.update(secilen_tur=s['tur'], kural=s['metin'], duzenlemeler=s['duzenlemeler'],
                     test=olc(s['_es'], k, 'test'), gelistirme=s['gelistirme'], dogrulama=s['dogrulama'],
                     kopya=kopya_var(s['metin'], gosterilen, k, isi['baslangic']))
        if sonuc['test']['F1'] is not None and bas['test']['F1'] is not None:
            sonuc['onarim_kazanci'] = sonuc['test']['F1'] - bas['test']['F1']
    return sonuc

def calis_uretim(isi, kosul, t, tohum):
    k, amac = isi['kural_id'], amaclar[isi['kural_id']]
    oh, od = ornek_sec(k) if kosul != 'aciklama' else ([], [])
    rnd = random.Random(f"{isi['is_id']}|{t}")
    turlar, adaylar, onceki, es_onceki, gosterilen = [], [], None, None, set(oh) | set(od)
    for tur in range(1, (a.tur if kosul == 'dongu' else 1) + 1):
        fp, fn = [], []
        if tur > 1 and onceki is not None:
            fp, fn, _, _ = hatalar(es_onceki, k, rnd)
            if not (fp or fn):
                break
            gosterilen |= set(fp) | set(fn)
        den = []
        # tur 1'in tohumu 'ornekli' kosuluyla ayni: dongu, ornekli ciktisindan baslar ve sonra duzeltir
        metin, es = uret(lambda h: istem_uretim(amac, oh, od, onceki, fp, fn, h), tohum + 100 * tur, den)
        turlar.append(dict(tur=tur, fp_gosterilen=len(fp), fn_gosterilen=len(fn), denemeler=den, kural=metin))
        if metin is not None:
            adaylar.append(aday(tur, metin, es, k))
            onceki, es_onceki = metin, es
        elif onceki is None:
            continue   # ilk tur gecersizse sonraki tur yeniden uretmeyi dener
    s = sec(adaylar, k)
    sonuc = dict(turlar=turlar, gecerli=s is not None, ornek_hedef=len(oh), ornek_kapsam_disi=len(od))
    if s:
        sonuc.update(secilen_tur=s['tur'], kural=s['metin'], test=olc(s['_es'], k, 'test'),
                     gelistirme=s['gelistirme'], dogrulama=s['dogrulama'],
                     kopya=kopya_var(s['metin'], gosterilen, k) if gosterilen else False)
    return sonuc

KOSULLAR = {'duzeltme': ['amac', 'geri_bildirim'], 'uretim': ['aciklama', 'ornekli', 'dongu']}

# ---------------------------------------------------------------- ozet
def ozet(klasor):
    satir = [json.loads(l) for l in open(os.path.join(klasor, 'kayit.jsonl'), encoding='utf-8')]
    hazir = json.load(open(os.path.join(klasor, 'hazir_kurallar.json'), encoding='utf-8'))
    ort = lambda v: (round(statistics.mean(x for x in v if x is not None), 3) if any(x is not None for x in v) else None)
    f2 = lambda v: '-' if v is None else f'{v:.2f}'
    sonuc = {'hazir_kurallar_test': hazir, 'gruplar': {}}
    print(f"\nHazir SigmaHQ kurallari (test bolumu):")
    for k, h in hazir.items():
        print(f"  {k:44} P={f2(h['precision'])} R={f2(h['recall'])} F1={f2(h['F1'])} (FP={h['FP']} FN={h['FN']})")
    for gorev in ('duzeltme', 'uretim'):
        xs = [s for s in satir if s['gorev'] == gorev]
        if not xs:
            continue
        print(f"\n{'KURAL DUZELTME' if gorev == 'duzeltme' else 'SIFIRDAN KURAL URETME'} (test bolumu; P/R/F1/kazanc gecerli ciktilar uzerinden)")
        anahtar = (lambda s: (s['tur_grubu'], s['kosul'])) if gorev == 'duzeltme' else (lambda s: ('uretim', s['kosul']))
        g = collections.defaultdict(list)
        for s in xs:
            g[anahtar(s)].append(s)
        for key in sorted(g):
            ys = g[key]; gec = [s for s in ys if s['gecerli']]
            o = dict(deneme=len(ys), gecerli=len(gec),
                     precision=ort([s['test']['precision'] for s in gec]), recall=ort([s['test']['recall'] for s in gec]),
                     F1=ort([s['test']['F1'] for s in gec]), kopya=sum(1 for s in gec if s.get('kopya')),
                     ortalama_tur=ort([len(s['turlar']) for s in ys]))
            if gorev == 'duzeltme':
                o['baslangic_F1'] = ort([s['baslangic']['test']['F1'] for s in ys])
                o['onarim_kazanci'] = ort([s.get('onarim_kazanci') for s in gec])
                o['is_sayisi'] = len({s['is_id'] for s in ys})
            sonuc['gruplar']['|'.join(key) if gorev == 'duzeltme' else f'uretim|{key[1]}'] = o
            ek = (f" baslangic_F1={f2(o['baslangic_F1'])} kazanc={f2(o['onarim_kazanci'])} is={o['is_sayisi']}" if gorev == 'duzeltme' else '')
            print(f"  {'/'.join(key):34} gecerli={o['gecerli']:3}/{o['deneme']:<3} P={f2(o['precision'])} R={f2(o['recall'])} "
                  f"F1={f2(o['F1'])}{ek} kopya={o['kopya']} tur={f2(o['ortalama_tur'])}")
        # kural bazinda
        kk = collections.defaultdict(list)
        for s in xs:
            kk[(s['kural_id'], s['kosul'])].append(s)
        sonuc['gruplar'][f'{gorev}_kural_bazinda'] = {
            '|'.join(key): dict(deneme=len(v), gecerli=sum(s['gecerli'] for s in v),
                                F1=ort([s['test']['F1'] for s in v if s['gecerli']]),
                                kazanc=ort([s.get('onarim_kazanci') for s in v if s['gecerli']]) if gorev == 'duzeltme' else None)
            for key, v in sorted(kk.items())}
    json.dump(sonuc, open(os.path.join(klasor, 'ozet.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"\n-> {os.path.join(klasor, 'ozet.json')}")

if a.ozet:
    ozet(a.ozet); sys.exit()

# ---------------------------------------------------------------- calistir
kosu = a.devam or yol(os.path.join('sonuclar_loglar', time.strftime('yeni_deney_%Y%m%d_%H%M%S')))
os.makedirs(kosu, exist_ok=True)
deg = Degerlendirici(satirlar, a.motor, None, os.path.join(kosu, 'tmp'), alanlar='hepsi', gizli_alanlar=GIZLI)
if a.sigma != 'yok' and sigma_check(a.sigma, 'title: x', deg.tmp)[0] is None:
    print("[!] sigma check calismiyor; --sigma yok ile yalnizca yapisal denetim + donusturme yapilir."); sys.exit(1)

hazir = {}
for k in KURALLAR:
    if k in orijinal:
        hazir[k] = olc(anahtarlar(orijinal[k]), k, 'test')
eksik = [k for k in KURALLAR if k not in orijinal]
if eksik:
    print(f"[i] SigmaHQ metni yok, duzeltme ve hazir kural olcumu atlaniyor: {', '.join(eksik)}", flush=True)
json.dump(hazir, open(os.path.join(kosu, 'hazir_kurallar.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(vars(a), open(os.path.join(kosu, 'ayarlar.json'), 'w'), indent=1)

isler = []
if a.gorev in ('hepsi', 'duzeltme'):
    d = isler_duzeltme()
    # gercek hata isi yalnizca hazir kural gelistirmede hata yapiyorsa gecerli
    d = [x for x in d if x['tur_grubu'] != 'gercek_hata' or any(hatalar(anahtarlar(x['baslangic']), x['kural_id'], random.Random(0))[2:])]
    isler += d[:a.sinir] if a.sinir else d
if a.gorev in ('hepsi', 'uretim') and not a.gorevler:
    u = isler_uretim()
    isler += u[:a.sinir] if a.sinir else u

kayit_yolu = os.path.join(kosu, 'kayit.jsonl')
bitmis = set()
if os.path.exists(kayit_yolu):
    for l in open(kayit_yolu, encoding='utf-8'):
        s = json.loads(l); bitmis.add((s['is_id'], s['kosul'], s['tekrar']))
toplam = sum(len(KOSULLAR[i['gorev']]) for i in isler) * a.tekrar
sayac, t0 = len(bitmis), time.time()
print(f"[+] {len(isler)} is ({sum(i['gorev']=='duzeltme' for i in isler)} duzeltme, {sum(i['gorev']=='uretim' for i in isler)} uretim), "
      f"{toplam} kosu -> {kosu}", flush=True)
with open(kayit_yolu, 'a', encoding='utf-8') as kayit:
    for isi in isler:
        if a.sahte:
            model.yanit_yaml = model_yaml(orijinal[isi['kural_id']]) if isi['kural_id'] in orijinal else \
                'title: sahte\nlogsource:\n  category: process_creation\n  product: windows\ndetection:\n  s:\n    Image|endswith: \\x.exe\n  condition: s\n'
        for kosul in KOSULLAR[isi['gorev']]:
            for t in range(a.tekrar):
                if (isi['is_id'], kosul, t) in bitmis:
                    continue
                tohum = int(hashlib.sha1(f"{isi['is_id']}|{t}".encode()).hexdigest()[:8], 16)
                t1 = time.time()
                if isi['gorev'] == 'duzeltme':
                    r = calis_duzeltme(isi, kosul, t, tohum)
                else:
                    r = calis_uretim(isi, kosul, t, tohum)
                s = dict(gorev=isi['gorev'], is_id=isi['is_id'], kural_id=isi['kural_id'], tur_grubu=isi['tur_grubu'],
                         bozma=isi.get('bozma'), model=model.ad, kosul=kosul, tekrar=t, tohum=tohum,
                         hazir_test=hazir.get(isi['kural_id']), sure_sn=round(time.time() - t1, 1), **r)
                kayit.write(json.dumps(s, ensure_ascii=False) + '\n'); kayit.flush()
                sayac += 1
                tf = (s.get('test') or {}).get('F1')
                print(f"  [{sayac}/{toplam}] {isi['is_id'][:46]:46} {kosul:13} t{t} "
                      f"{'GECERLI' if s['gecerli'] else 'gecersiz':8} tur={len(s['turlar'])} test F1="
                      f"{'-' if tf is None else round(tf, 2)} | {(time.time() - t0) / 60:.0f} dk", flush=True)
ozet(kosu)
