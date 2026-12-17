# BENIOKU: K-51. Splunk attack_data gunluklerini bellekte okur, yeni kategorilerin olaylarini tekillestirip saklar; ham dosya yazilmaz.
# Kesilirse ayni komut kaldigi dosyadan surer. Kullanim: py -3.13 -I -X utf8 kodlar\yeni_kategori\splunk_al.py
#   -> veriler/yeni_kategori/parca/<oid>.json.gz ve splunk_ozet.json
import collections, concurrent.futures as cf, gzip, hashlib, html, json, os, re, urllib.parse, urllib.request
K = 'veriler/yeni_kategori'; I = json.load(open(f'{K}/splunk_isaretciler.json', encoding='utf-8')); ESIK = 50_000_000
tek = {}
for x in I['dosyalar']:
    if 'oid' in x and x['boyut'] <= ESIK: tek.setdefault(x['oid'], dict(x, yollar=[]))['yollar'].append(x['yol'])
os.makedirs(f'{K}/parca', exist_ok=True)
SYS = {'3', '11', '12', '13', '14'}
TUT = ('Image', 'TargetObject', 'Details', 'EventType', 'NewName', 'TargetFilename', 'User', 'Protocol', 'Initiated', 'DestinationIp', 'DestinationHostname', 'DestinationPort',
       'DestinationPortName', 'DestinationIsIpv6', 'SourcePort', 'SourceIp', 'ServiceName', 'ImagePath', 'ServiceType', 'StartType', 'AccountName')
DISI = ('SourcePort', 'SourceIp')           # tekillestirme anahtarina girmez
def olaylar(s):
    for m in re.finditer(r'<Event[ >].*?</Event>', s, re.S):
        x = m.group(); e = re.search(r'<EventID[^>]*>(\d+)</EventID>', x)
        if not e: continue
        ch = re.search(r'<Channel>([^<]*)', x); d = {a: html.unescape(v or '') for a, v in re.findall(r"<Data Name=['\"](\w+)['\"](?:/>|>([^<]*)</Data>)", x)}
        yield e[1], (ch[1] if ch else ''), d
    if '<Event' in s: return
    for b in re.split(r'(?m)^(?=\d\d/\d\d/\d{4} \d\d:\d\d:\d\d(?:\.\d+)? [AP]M\s*$)', s):   # WinEventLog metin bicimi
        e = re.search(r'(?m)^EventCode=(\d+)', b)
        if not e: continue
        ch = re.search(r'(?m)^LogName=(.*)', b); d = {a.replace(' ', ''): v.strip() for a, v in re.findall(r'(?m)^\s*([A-Z][\w ]+?):[ \t]+(.*)$', b)}
        if e[1] == '7045': d = {**d, 'ImagePath': d.get('ServiceFileName', ''), 'StartType': d.get('ServiceStartType', ''), 'AccountName': d.get('ServiceAccount', '')}
        yield e[1], (ch[1] if ch else ''), d
def isle(x):
    p = f"{K}/parca/{x['oid'][:20]}.json.gz"
    if os.path.exists(p): return json.load(gzip.open(p, 'rt', encoding='utf-8'))['ozet']
    for dene in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(f"https://media.githubusercontent.com/media/splunk/attack_data/{I['commit']}/" + urllib.parse.quote(x['yollar'][0]), headers={'User-Agent': 'research-client'}), timeout=180).read()
            if hashlib.sha256(b).hexdigest() == x['oid']: break
            h = 'ozet yanlis'
        except Exception as e: h = str(e)
    else: return dict(yol=x['yollar'][0], hata=h)
    s = b.decode('utf-16' if b[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', 'replace'); n, T = collections.Counter(), {}
    for i, ch, d in olaylar(s):
        n[i] += 1; c = ch.lower()
        if not (i in SYS and 'sysmon' in c or i == '7045' and 'sysmon' not in c): continue
        o = {a: d[a] for a in TUT if a in d}; k = json.dumps([i, {a: v for a, v in o.items() if a not in DISI}], sort_keys=True)
        T.setdefault(k, dict(o, EventID=i, n=0))['n'] += 1
    oz = dict(yol=x['yollar'][0], oid=x['oid'], boyut=len(b), eid=dict(n), tekil=dict(collections.Counter(o['EventID'] for o in T.values())))
    with gzip.open(p + '.yeni', 'wt', encoding='utf-8') as f: json.dump(dict(ozet=oz, olaylar=list(T.values())), f, ensure_ascii=False)
    os.replace(p + '.yeni', p); return oz
L = sorted(tek.values(), key=lambda x: x['boyut']); r = []
with cf.ThreadPoolExecutor(3) as p:
    for j, o in enumerate(p.map(isle, L), 1):
        r.append(o)
        if j % 50 == 0: print(j, '/', len(L), flush=True)
json.dump(dict(commit=I['commit'], esik=ESIK, dosyalar=r), open(f'{K}/splunk_ozet.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
e, t = collections.Counter(), collections.Counter()
for o in r: e.update(o.get('eid', {})); t.update(o.get('tekil', {}))
print('dosya', len(r), 'hata', [(o['yol'], o['hata']) for o in r if 'hata' in o][:5], '| hic olay ayristirilamayan', sum(not o.get('eid') for o in r if 'hata' not in o))
for i, ad in (('12', 'Registry'), ('13', 'Registry'), ('14', 'Registry'), ('3', 'Network'), ('11', 'File'), ('7045', 'Service')):
    print(f"{ad:9} EID {i:5} olay {e[i]:8} | dosya ici tekil {t[i]:7} | dosya {sum(i in o.get('tekil', {}) for o in r):4} | klasor {len({o['yol'].rsplit('/', 1)[0] for o in r if i in o.get('tekil', {})}):4}")
print('EID 1:', e['1'])
