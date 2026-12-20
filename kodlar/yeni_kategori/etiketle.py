# BENIOKU: K-51 ek 4. 5 yeni kuralin olaylarini hedef_tanimlari.yml'e gore etiketler. Sigma kurali calistirmaz.
# Bolme klasor duzeyinde (K-51 ek 2); ayni sade davranis gelistirmede varsa dogrulama ve testten, dogrulamada varsa testten cikar.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\etiketle.py > sonuclar_loglar\yeni_kategori_etiket.txt
#   -> veriler/yeni_kategori/olaylar.json.gz (tekil olaylar, bolum, hedef oldugu kurallar) ve etiket_listesi.csv (hedefler + yakin kapsam disi)
import collections, csv, glob, gzip, hashlib, json, re, sys
sys.path.insert(0, 'kodlar/yeni_kategori'); from sade import sade
B = json.load(open('veriler/kahin/bolme.json', encoding='utf-8')); eski = collections.defaultdict(set)
for l in gzip.open('veriler/havuz.jsonl.gz', 'rt', encoding='utf-8'):
    i = re.search(r'"event_id": ?"([^"]+)"', l)[1]; eski[re.search(r'"_source": ?"([^"]+)"', l)[1].rsplit('/', 1)[0]].add(B.get(i))
SIRA = ('duzeltme', 'dogrulama', 'test')
def bolum(k):
    for b in SIRA:
        if b in eski.get(k, ()): return b
    h = int(hashlib.sha1(k.encode()).hexdigest(), 16) % 10; return 'duzeltme' if h < 4 else 'dogrulama' if h < 6 else 'test'
norm = lambda p: re.sub(r'\\{2,}', r'\\', p.replace('/', '\\')).strip()
def yazilabilir(p):
    p = re.sub(r'^\\\?\?\\', '', norm(p).lower())
    if re.search(r'^[a-z]:\\programdata\\(microsoft\\windows defender|chocolatey|package cache)\\', p): return False
    return bool(re.search(r'^([a-z]:|%systemdrive%)\\(users\\[^\\]+\\|programdata\\|perflogs\\|\$recycle\.bin\\|windows\\(tasks|tracing)\\)|\\te?mp\\|^%(temp|tmp|appdata|localappdata|public|programdata|userprofile)%\\', p))
def hizmet_programi(p):   # ImagePath'in calistirilan program parcasi
    p = norm(p)
    if p.startswith('"'): return p[1:].split('"')[0]
    m = re.match(r'(?i)(.+?\.(exe|sys|dll|com|bat|cmd|scr))(?=[\s"]|\.|$)', p); return m[1] if m else p
SISTEM = {x + '.exe' for x in 'svchost lsass csrss winlogon services smss wininit explorer taskhost taskhostw spoolsv conhost dllhost rundll32 regsvr32 runtimebroker lsm lsaiso userinit dwm ctfmon sihost searchindexer werfault cmd powershell wuauclt'.split()}
YERI = re.compile(r'^[a-z]:\\(windows\\(system32|syswow64|winsxs|softwaredistribution|servicing|installer|prefetch)\\|windows\\explorer\.exe$|\$windows|\$winreagent|program files( \(x86\))?\\)')
KURAL = dict(R1='registry_set_asep_reg_keys_modification_currentversion', N1='net_connection_win_susp_initiated_uncommon_or_suspicious_locations',
             F1='file_event_win_startup_folder_file_write', F3='file_event_win_creation_system_file', S1='win_system_susp_service_installation_folder')
RUN = re.compile(r'\\currentversion\\(run|runonce|runonceex|runservices|runservicesonce|policies\\explorer\\run)\\')
IC = re.compile(r'(127\.|::1$|0:0:0:0:0:0:0:1$)')
kendi = lambda e: bool(e.get('DestinationIp')) and e.get('DestinationIp') == e.get('SourceIp')
def etiket(e):
    """-> ({hedef kodlari}, {kod: yakin kapsam disi ya da 'OLCUM DISI: ...' nedeni})"""
    i, H, Y = e['EventID'], set(), {}; im = e.get('Image') or ''
    if i in ('12', '13', '14'):
        t, d = norm(e.get('TargetObject') or '').lower(), (e.get('Details') or '').strip()
        if RUN.search(t):
            if i != '13': Y['R1'] = 'deger yazma degil (EID %s)' % i
            elif d in ('', '(Empty)', 'Binary Data') or re.match(r'[DQ]WORD', d): Y['R1'] = 'bos ya da sayisal deger'
            else: H.add('R1')
        elif i == '13' and re.search(r'\\(run|runonce|runonceex|startupapproved)(\\|$)', t): Y['R1'] = 'benzer adli baska yol'
    elif i == '3':
        ic = IC.match(e.get('DestinationIp') or '')
        if yazilabilir(im):
            if (e.get('Initiated') or '').lower() != 'true': Y['N1'] = 'gelen baglanti'
            elif ic: Y['N1'] = 'makinenin kendisine'
            elif kendi(e): Y['N1'] = 'OLCUM DISI: makinenin kendi IP adresi'   # Sigma iki alani karsilastiramaz
            else: H.add('N1')
        elif re.search(r'(?i)^[a-z]:\\(?!windows\\|program files)', im): Y['N1'] = 'yazilabilir listede olmayan klasor'
    elif i == '11':
        f = norm(e.get('TargetFilename') or '').lower(); ad = f.rsplit('\\', 1)[-1]
        if '\\start menu\\programs\\startup\\' in f:
            if ad == 'desktop.ini': Y['F1'] = 'desktop.ini'
            else: H.add('F1')
        elif 'startup' in f: Y['F1'] = 'benzer adli baska yol'
        if ad in SISTEM:
            if YERI.search(f): Y['F3'] = 'sistem klasoru'
            else: H.add('F3')
        elif re.search(r'(svc?host|svhost|lsas|csrs|winlogon|explorer|taskhost|rundll|conhost|dwm|werfault)', ad): Y['F3'] = 'adi benzer ya da .exe degil'
    elif i == '7045':
        p = e.get('ImagePath') or ''
        if yazilabilir(hizmet_programi(p)): H.add('S1')
        elif re.match(r'(?i)^(\.?[\\/])?(downloads[\\/])?[\w.]+\.sys$', p): Y['S1'] = 'OLCUM DISI: yol eksik, klasor belirsiz'
        elif re.search(r'(?i)users|temp|programdata|appdata|perflogs', p): Y['S1'] = 'yol parametrede geciyor'
        else: Y['S1'] = 'baska klasor'
    return H, Y
AL = {'12': ('Image', 'TargetObject', 'EventType'), '13': ('Image', 'TargetObject', 'Details'), '14': ('Image', 'TargetObject', 'NewName'),
      '3': ('Image', 'Initiated', 'DestinationIp', 'DestinationPort'), '11': ('Image', 'TargetFilename'), '7045': ('ServiceName', 'ImagePath')}
def davranis(e):
    i, v = e['EventID'], []
    for a in AL[i]:
        x = e.get(a) or ''
        if a == 'DestinationIp': x = 'ic' if IC.match(x) else 'kendi' if kendi(e) else 'dis'
        v.append(sade(x, a))
    return (i, *v)
D = {}
for p in sorted(glob.glob('veriler/yeni_kategori/parca/*.json.gz')):
    j = json.load(gzip.open(p, 'rt', encoding='utf-8')); k = j['ozet']['yol'].rsplit('/', 1)[0]; b = bolum(k)
    for e in j['olaylar']:
        z = davranis(e); H, Y = etiket(e)
        o = D.setdefault(z, dict(bolumler=set(), klasorler=set(), n=0, hedef=H, yakin=Y, olay=e, bl=b, celiski=False))
        o['celiski'] |= o['hedef'] != H
        if SIRA.index(b) < SIRA.index(o['bl']): o.update(olay=e, bl=b)
        o['bolumler'].add(b); o['klasorler'].add((b, k)); o['n'] += e.get('n', 1)
out = []
for z, o in D.items():
    b = o['bl']   # en erken bolum kazanir: sonraki bolumlerden cikar
    e = {a: v for a, v in o['olay'].items() if a != 'n'}
    out.append(dict(olay=e, bolum=b, hedef=sorted(KURAL[x] for x in o['hedef']), kod=sorted(o['hedef']), yakin=o['yakin'], olcum_disi=[KURAL[c] for c, v in o['yakin'].items() if v.startswith('OLCUM DISI')], n=o['n'],
                    klasor=sorted({k for bb, k in o['klasorler'] if bb == b}), anahtar=hashlib.sha1(repr(z).encode()).hexdigest()[:16]))
out.sort(key=lambda x: (x['olay']['EventID'], x['anahtar']))
if __name__ == '__main__':
    print('tekil davranis', len(out), '| ayni sade davranista celisen etiket', sum(o['celiski'] for o in D.values()))
    for c in KURAL:
        for b in SIRA:
            x = [o for o in out if o['bolum'] == b and c in o['kod']]; y = [o for o in out if o['bolum'] == b and c in o['yakin']]
            print(f"{c} {b:10} hedef {len(x):4} davranis / {len({k for o in x for k in o['klasor']}):3} klasor | yakin kapsam disi {len(y):5} {dict(collections.Counter(o['yakin'][c] for o in y))}")
        T = [o for o in out if o['bolum'] == 'test' and c in o['kod']]; G = sum(o['bolum'] == 'duzeltme' and c in o['kod'] for o in out)
        print(f"  {c} kabul olcutu (test >=3 davranis, >=2 klasor; gelistirme >=2): {'SAGLANDI' if len(T) >= 3 and len({k for o in T for k in o['klasor']}) >= 2 and G >= 2 else 'SAGLANMADI'}")
    for g, i in (('Registry', ('12', '13', '14')), ('Network', ('3',)), ('File', ('11',)), ('Service', ('7045',))):
        print(g, {b: sum(o['olay']['EventID'] in i and o['bolum'] == b for o in out) for b in SIRA})
    json.dump(out, gzip.open('veriler/yeni_kategori/olaylar.json.gz', 'wt', encoding='utf-8'), ensure_ascii=False)
    with open('veriler/yeni_kategori/etiket_listesi.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['kod', 'bolum', 'etiket', 'neden', 'EventID', 'Image', 'alan1', 'alan2', 'klasor'])
        for c in KURAL:
            for o in out:
                e = o['olay']; a = [e.get(x) or '' for x in AL[e['EventID']] if x not in ('Image',)]
                if c in o['kod'] or c in o['yakin']:
                    w.writerow([c, o['bolum'], 'hedef' if c in o['kod'] else 'olcum_disi' if KURAL[c] in o['olcum_disi'] else 'kapsam_disi', o['yakin'].get(c, ''), e['EventID'], e.get('Image', ''), a[0], ' | '.join(a[1:]), ';'.join(o['klasor'])[:200]])
