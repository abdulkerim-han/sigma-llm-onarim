# BENIOKU: Ince ayar (K-37) icin sizintisiz egitim verisi uretir. SigmaHQ process_creation kurallarindan,
# degerlendirmedeki 17 kural, onceki calismadaki 31 kural ve bunlarin "yakin akrabalari" cikarilir. Istemler
# deney.py'deki istemlerle birebir ayni fonksiyonlarla kurulur. Olay ornekleri YALNIZ gelistirme (duzeltme)
# bolumunden alinir; dogrulama ve test olaylari hicbir istemde yer almaz.
#
# Ornek turleri (sohbet bicimi: system / user / assistant):
#   uretim_aciklama : amac -> kural YAML
#   uretim_ornekli  : amac + gelistirme ornekleri (kuralin eslestigi / eslesmedigi) -> kural YAML
#   uretim_dongu    : amac + ornekler + onceki (bozuk) kural + FP/FN -> dogru kural YAML
#   duzeltme_amac   : bozuk kural + amac -> bozmayi geri alan JSON duzenleme listesi
#   duzeltme_gb     : bozuk kural + amac + FP/FN (yalanci: orijinal ile bozuk kuralin gelistirme farki) -> JSON
#   duzeltme_dogru  : bozulmamis kural + amac -> bos duzenleme listesi (az sayida)
#
# Kullanim (PROJE_NIHAI klasorunden):
#   py -3 kodlar\ince_ayar\veri_hazirla.py
# Cikti: veriler/ince_ayar/egitim.jsonl, dogrulama.jsonl, kural_listesi.json, ozet.json
import collections, copy, json, os, random, re, sys, tempfile
import yaml

KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOD, '..', 'hat'))
from degerlendir import Degerlendirici, DonusturmeHatasi
from istem import SISTEM, KAHIN_ALANLARI, istem_kur, yaml_cikar, yapisal_denetim, _olay_metni
import duzenleme
from bozma import mutantlar, model_icin_yaml, yaml_yaz

TOHUM = 20261128
ORNEK = 5                       # deney.py --ornek varsayilani
DOGRU_ORANI = 0.08              # bos duzenleme listesi ornegi orani
DOGRULAMA_ORANI = 0.05          # kural bazinda ayrilan dogrulama payi
SISTEM_URETIM = ("You are a detection engineer. You write Sigma rules for Windows process_creation logs. "
                 "Reply with exactly one Sigma rule inside a ```yaml code block. The rule must contain title, "
                 "logsource (category: process_creation, product: windows) and detection.\n\n" + SISTEM.split('\n\n', 1)[1])
ALAN_LISTESI = 'Image, OriginalFileName, CommandLine, ParentImage, ParentCommandLine, User'
GIZLI = {'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}

rnd = random.Random(TOHUM)
kok = os.path.join(KOD, '..', '..')
yol = lambda p: os.path.join(kok, p)

# ---------------------------------------------------------------- deney.py ile ayni istemler
def olaylar_metni(baslik, olaylar):
    return baslik + '\n' + '\n'.join(f"  - event {i+1}:\n{_olay_metni(e, KAHIN_ALANLARI)}" for i, e in enumerate(olaylar))

def istem_uretim(amac, ornek_h=(), ornek_d=(), onceki=None, fp=(), fn=()):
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
    return '\n\n'.join(p)

def istem_duzeltme(kosul, mevcut, amac, fp=(), fn=()):
    return istem_kur(kosul, mevcut, amac, fp, fn, None, kip='kahin') + '\n\n' + duzenleme.ISTEM_SONU_JSON

# ---------------------------------------------------------------- haric tutulan kurallar
amaclar = yaml.safe_load(open(yol('kodlar/yeni_deney/amaclar.yml'), encoding='utf-8'))
gorevler = json.load(open(yol('veriler/kahin/gorevler.json'), encoding='utf-8'))
HARIC = set(amaclar) | {g['kural_id'] for g in gorevler}
klasor = yol('veriler/sigmahq_depo/process_creation')
kurallar = {}
for f in sorted(os.listdir(klasor)):
    ad = f[len('proc_creation_win_'):-4] if f.startswith('proc_creation_win_') else f[:-4]
    try:
        k = yaml.safe_load(open(os.path.join(klasor, f), encoding='utf-8'))
    except yaml.YAMLError:
        continue
    if isinstance(k, dict) and isinstance(k.get('detection'), dict):
        kurallar[ad] = k
bulunamayan = sorted(HARIC - set(kurallar))

def degerler(x):
    if isinstance(x, dict):
        for kk, v in x.items():
            yield from ((kk, d) for _, d in degerler_alan(kk, v))
    return

def degerler_alan(alan, v):
    if isinstance(v, list):
        for d in v: yield alan, str(d)
    else:
        yield alan, str(v)

def imza(kural):
    """Kuralin Image disindaki tespit degerleri (kucuk harf, >= 5 karakter)."""
    out = set()
    for s, blok in kural['detection'].items():
        if s in ('condition', 'timeframe'): continue
        bloklar = blok if isinstance(blok, list) else [blok]
        for b in bloklar:
            if not isinstance(b, dict): continue
            for alan, v in b.items():
                if alan.split('|')[0] in ('Image', 'OriginalFileName'): continue
                for _, d in degerler_alan(alan, v):
                    d = d.strip().lower()
                    if len(d) >= 5: out.add(d)
    return out

haric_imza = set()
haric_id = set()
for ad in HARIC & set(kurallar):
    haric_imza |= imza(kurallar[ad])
    haric_id.add(kurallar[ad].get('id'))
    for r in kurallar[ad].get('related') or []:
        haric_id.add(r.get('id'))
akraba = {}
for ad, k in kurallar.items():
    if ad in HARIC: continue
    ortak = imza(k) & haric_imza
    ilgili = k.get('id') in haric_id or any((r or {}).get('id') in haric_id for r in k.get('related') or [])
    if ortak or ilgili:
        akraba[ad] = sorted(ortak)[:5] + (['related-id'] if ilgili else [])
aday = {ad: k for ad, k in kurallar.items() if ad not in HARIC and ad not in akraba}

# Istemde "Available log fields" yalniz ALAN_LISTESI'ni soyluyor; hedef kural baska alan (Description, Hashes,
# Product, IntegrityLevel...) kullaniyorsa model listede olmayan alani kullanmayi ogrenir. Bu kurallar cikarilir.
IZINLI_ALAN = {a.strip() for a in ALAN_LISTESI.split(',')}
def alanlar(kural):
    out = set()
    for s, blok in kural['detection'].items():
        if s in ('condition', 'timeframe'): continue
        for b in (blok if isinstance(blok, list) else [blok]):
            if isinstance(b, dict):
                out |= {x.split('|')[0] for x in b}
            else:
                out.add('<anahtar_kelime>')   # alan adi olmayan anahtar kelime aramasi
    return out
alan_disi = {ad: sorted(alanlar(k) - IZINLI_ALAN) for ad, k in aday.items() if alanlar(k) - IZINLI_ALAN}
aday = {ad: k for ad, k in aday.items() if ad not in alan_disi}

# ---------------------------------------------------------------- gelistirme olaylari (yalniz 'duzeltme' bolumu)
satirlar = json.load(open(yol('veriler/kahin/degerlendirme_olaylari.json'), encoding='utf-8'))
temsilci = {}
for s in satirlar:
    if s['bolum'] == 'duzeltme':
        temsilci.setdefault(s['anahtar'], s)
gelistirme = list(temsilci.values())
for i, s in enumerate(gelistirme):
    s['event_id'] = f'g{i}'
deg = Degerlendirici(gelistirme, 'pysigma', None, tempfile.mkdtemp(prefix='ince_ayar_'), alanlar='hepsi', gizli_alanlar=GIZLI)

def eslesen(kural_yaml):
    m = deg.calistir(kural_yaml)
    return {gelistirme[int(e[1:])]['anahtar'] for e, v in m.items() if v}

def amac_yaz(k):
    """Tespit amaci: SigmaHQ aciklamasindan, tespit degerlerini saymadan (tek cumle cogunlukla)."""
    d = ' '.join(str(k.get('description') or k.get('title') or '').split())
    d = re.sub(r'^Detects?\b', 'Detect', d)
    if not d.startswith('Detect'):
        d = 'Detect ' + d[0].lower() + d[1:] if d else 'Detect ' + str(k.get('title', ''))
    return d

# ---------------------------------------------------------------- ters duzenleme (bozmayi geri alir)
NEDEN = {
    'deger_sil': lambda b: (f"The rule misses part of the target behavior: '{b['deger']}' is missing from {b['alan']} in {b['secim']}."
                            if b['yon'] == 'daraltir' else
                            f"The rule is too broad: {b['alan']} in {b['secim']} no longer requires '{b['deger']}'."),
    'modifier_sil': lambda b: f"{b['alan'].replace('|contains', '')} in {b['secim']} requires an exact match, so variants of the target behavior are missed; it needs the contains modifier.",
    'alan_sil': lambda b: f"The rule is too broad: selection {b['secim']} no longer checks {b['alan']}.",
    'filtre_sil': lambda b: f"The rule is too broad: the exclusion '{b['parca']}' was removed from the condition.",
    'hepsi_birine': lambda b: f"The condition only requires one of {b['parca']} instead of all of them, so the rule is too broad.",
}

def ters(orj, b):
    det = orj['detection']
    if b['op'] == 'deger_sil':
        return [{'op': 'add_value', 'selection': b['secim'], 'field': b['alan'], 'value': b['deger']}]
    if b['op'] == 'modifier_sil':
        return [{'op': 'rename_field', 'selection': b['secim'], 'field': b['alan'].replace('|contains', ''), 'new_field': b['alan']}]
    if b['op'] == 'alan_sil':
        v = det[b['secim']][b['alan']]
        return [{'op': 'set_field', 'selection': b['secim'], 'field': b['alan'], 'values': [str(x) for x in (v if isinstance(v, list) else [v])]}]
    if b['op'] in ('filtre_sil', 'hepsi_birine'):
        return [{'op': 'set_condition', 'condition': str(det['condition'])}]
    return None

def ayni(a, b):
    return yaml.safe_load(yaml_yaz(a)) == yaml.safe_load(yaml_yaz(b))

def mesaj(sistem, kullanici, cevap, tur, kural):
    return dict(tur=tur, kural=kural, messages=[{'role': 'system', 'content': sistem},
                                                 {'role': 'user', 'content': kullanici},
                                                 {'role': 'assistant', 'content': cevap}])

def ornek_olaylar(es_orj, rnd_):
    H = sorted(es_orj)
    progs = {(temsilci[x].get('Image') or '').lower().split('\\')[-1] for x in H}
    D = [x for x in temsilci if x not in es_orj]
    benzer = [x for x in D if (temsilci[x].get('Image') or '').lower().split('\\')[-1] in progs]
    oh = sorted(rnd_.sample(H, min(ORNEK, len(H))))
    od = sorted(rnd_.sample(benzer, min(ORNEK, len(benzer))))
    if len(od) < ORNEK:
        od += sorted(rnd_.sample([x for x in D if x not in od], ORNEK - len(od)))
    return [temsilci[x] for x in oh], [temsilci[x] for x in od]

# ---------------------------------------------------------------- ornekleri uret
ornekler, atilan = [], collections.Counter()
kural_listesi = sorted(aday)
rnd.shuffle(kural_listesi)
n_dog = max(1, int(len(kural_listesi) * DOGRULAMA_ORANI))
dogrulama_kurallari = set(kural_listesi[:n_dog])
for ad in sorted(aday):
    k = aday[ad]
    ls = k.get('logsource') or {}
    if ls.get('category') != 'process_creation' or ls.get('product') != 'windows':
        atilan['logsource'] += 1; continue
    orj_model = model_icin_yaml(k)
    hata, _ = yapisal_denetim(orj_model)
    if hata:
        atilan['yapi'] += 1; continue
    try:
        es_orj = eslesen(orj_model)
    except DonusturmeHatasi:
        atilan['donusturme'] += 1; continue
    r = random.Random(f'{TOHUM}|{ad}')
    amac = amac_yaz(k)
    cevap_yaml = f"```yaml\n{orj_model.strip()}\n```"
    ornekler.append(mesaj(SISTEM_URETIM, istem_uretim(amac), cevap_yaml, 'uretim_aciklama', ad))
    oh, od = ([], [])
    if es_orj:
        oh, od = ornek_olaylar(es_orj, r)
        ornekler.append(mesaj(SISTEM_URETIM, istem_uretim(amac, oh, od), cevap_yaml, 'uretim_ornekli', ad))
    # bozmalar: dogrulanan (ters duzenleme orijinale donduren) mutantlardan rastgele biri
    gecerli_mut = []
    for m, b in mutantlar(copy.deepcopy(k)):
        ed = ters(k, b)
        if not ed: continue
        try:
            geri = duzenleme.uygula(yaml.safe_load(model_icin_yaml(m)), ed)
        except duzenleme.DuzenlemeHatasi:
            continue
        if ayni(geri, yaml.safe_load(orj_model)):
            gecerli_mut.append((m, b, ed))
    if not gecerli_mut:
        atilan['mutant_yok'] += 1
    else:
        m, b, ed = r.choice(gecerli_mut)
        mut_model = model_icin_yaml(m)
        cevap_json = json.dumps({'reason': NEDEN[b['op']](b), 'edits': ed}, ensure_ascii=False)
        ornekler.append(mesaj(duzenleme.SISTEM_DUZENLEME_JSON, istem_duzeltme('amac', mut_model, amac), cevap_json, 'duzeltme_amac', ad))
        try:
            es_mut = eslesen(mut_model)
        except DonusturmeHatasi:
            es_mut = None
        if es_mut is not None:
            fp = sorted(es_mut - es_orj); fn = sorted(es_orj - es_mut)
            if fp or fn:
                fp_e = [temsilci[x] for x in sorted(r.sample(fp, min(ORNEK, len(fp))))]
                fn_e = [temsilci[x] for x in sorted(r.sample(fn, min(ORNEK, len(fn))))]
                ornekler.append(mesaj(duzenleme.SISTEM_DUZENLEME_JSON, istem_duzeltme('geri_bildirim', mut_model, amac, fp_e, fn_e),
                                      cevap_json, 'duzeltme_gb', ad))
                if oh:
                    ornekler.append(mesaj(SISTEM_URETIM, istem_uretim(amac, oh, od, mut_model, fp_e, fn_e), cevap_yaml, 'uretim_dongu', ad))
    if r.random() < DOGRU_ORANI:
        cevap_bos = json.dumps({'reason': 'The rule already matches the detection goal; no change is needed.', 'edits': []}, ensure_ascii=False)
        ornekler.append(mesaj(duzenleme.SISTEM_DUZENLEME_JSON, istem_duzeltme('amac', orj_model, amac), cevap_bos, 'duzeltme_dogru', ad))

# ---------------------------------------------------------------- sizinti denetimi
kahin_test = {s['anahtar'] for s in satirlar if s['bolum'] in ('dogrulama', 'test')}
test_cl = {(s.get('CommandLine') or '') for s in satirlar if s['bolum'] in ('dogrulama', 'test') and len(s.get('CommandLine') or '') >= 20}
# D-1 ile ayni olcut: gelistirme olaylarinda (CommandLine/ParentCommandLine) alt dizgi olarak gecen genel dizgiler
# (or. "C:\Windows\System32\cmd.exe") sizinti sayilmaz; yalniz test/dogrulamaya ozgu komut satirlari aranir.
gel_cl = [(s.get('CommandLine') or '') for s in gelistirme] + [(s.get('ParentCommandLine') or '') for s in gelistirme]
ozel_test_cl = {c for c in test_cl if not any(c in g for g in gel_cl)}
sizinti = 0
for o in ornekler:
    u = o['messages'][1]['content']
    for cl in ozel_test_cl:
        if cl in u:
            sizinti += 1; break
assert not (HARIC & {o['kural'] for o in ornekler}), 'haric kural egitime girdi'

# ---------------------------------------------------------------- yaz
cikti = yol('veriler/ince_ayar')
os.makedirs(cikti, exist_ok=True)
egit = [o for o in ornekler if o['kural'] not in dogrulama_kurallari]
dogr = [o for o in ornekler if o['kural'] in dogrulama_kurallari]
rnd.shuffle(egit)
for ad_, liste in (('egitim.jsonl', egit), ('dogrulama.jsonl', dogr)):
    with open(os.path.join(cikti, ad_), 'w', encoding='utf-8') as f:
        for o in liste:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
json.dump(dict(haric=sorted(HARIC), haric_bulunamayan=bulunamayan, akraba=akraba, alan_disi=alan_disi,
               egitim_kurallari=sorted({o['kural'] for o in egit}), dogrulama_kurallari=sorted(dogrulama_kurallari)),
          open(os.path.join(cikti, 'kural_listesi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
oz = dict(sigmahq_kural=len(kurallar), haric=len(HARIC & set(kurallar)), akraba=len(akraba), alan_disi=len(alan_disi), aday=len(aday),
          atilan=dict(atilan), ornek=len(ornekler), egitim=len(egit), dogrulama=len(dogr),
          tur=dict(collections.Counter(o['tur'] for o in ornekler)), gelistirme_olayi=len(gelistirme),
          sizinti_test_komut_satiri=sizinti)
json.dump(oz, open(os.path.join(cikti, 'ozet.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(oz, ensure_ascii=False, indent=1))
