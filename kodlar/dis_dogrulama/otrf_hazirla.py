# BENIOKU: OTRF/Security-Datasets olay arsivlerini indirir (K-48), Sysmon surec olusturma olaylarini cikarir.
# Arsivler diske ACILMAZ, bellekte okunur. Kullanim: py -3.13 -I kodlar\dis_dogrulama\otrf_hazirla.py <arsiv_klasoru>
#   -> veriler/otrf/olaylar.json.gz (tum EID 1 olaylari), veriler/otrf/kaynaklar.json (dosya, boyut, sha256, olay sayilari)
import collections, gzip, hashlib, io, json, os, re, sys, tarfile, urllib.request, zipfile
COMMIT = 'd9d40ef123d2c87d5d3df28c96bcab4f0faccc87'
ars = sys.argv[1]; os.makedirs(ars, exist_ok=True)
al = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-client'}), timeout=300).read()
agac = json.loads(al(f'https://api.github.com/repos/OTRF/Security-Datasets/git/trees/{COMMIT}?recursive=1'))['tree']
sec = [x for x in agac if x['type'] == 'blob' and re.search(r'\.(zip|tar\.gz|json)$', x['path']) and (
    re.match(r'datasets/atomic/windows/[^/]+/host/', x['path']) or re.match(r'datasets/compound/windows/apt3/[^/]+\.tar\.gz$', x['path'])
    or re.match(r'datasets/compound/apt29/day\d/[^/]+\.zip$', x['path']))]
print(len(sec), 'arsiv,', round(sum(x['size'] for x in sec) / 1e6, 1), 'MB', flush=True)
ALAN = ['Image', 'CommandLine', 'OriginalFileName', 'ParentImage', 'ParentCommandLine', 'User', 'IntegrityLevel', 'Description', 'Product', 'Company', 'CurrentDirectory', 'Hashes', 'FileVersion', 'LogonId']
olay, kaynak, eid = [], [], collections.Counter()


def icerikler(ad, b):
    if ad.endswith('.zip'):
        z = zipfile.ZipFile(io.BytesIO(b))
        for n in z.namelist():
            if not n.endswith('/'): yield n, z.open(n)
    elif ad.endswith('.tar.gz'):
        t = tarfile.open(fileobj=io.BytesIO(b))
        for m in t:
            if m.isfile(): yield m.name, t.extractfile(m)
    else: yield ad, io.BytesIO(b)


for x in sec:
    p = os.path.join(ars, x['path'].replace('/', '__'))
    if not os.path.exists(p) or os.path.getsize(p) != x['size']:
        b = al(f'https://raw.githubusercontent.com/OTRF/Security-Datasets/{COMMIT}/' + x['path'])
        with open(p, 'wb') as f: f.write(b)
    b = open(p, 'rb').read(); n = bozuk = 0; ic = []
    git = hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest() == x['sha']
    try:
        for ad, f in icerikler(x['path'], b):
            ic.append(ad)
            if not ad.lower().endswith(('.json', '.jsonl', '.log')): continue
            for l in f:
                try: e = json.loads(l)
                except ValueError: bozuk += 1; continue
                if not isinstance(e, dict): continue
                kanal = str(e.get('Channel') or e.get('log_name') or e.get('SourceName') or e.get('source_name') or '')
                i = e.get('EventID', e.get('event_id'))
                if 'sysmon' not in kanal.lower(): continue
                eid[str(i)] += 1
                if str(i) != '1': continue
                d = e.get('event_data') if isinstance(e.get('event_data'), dict) else e
                olay.append(dict({a: d.get(a) for a in ALAN}, kaynak=x['path'], bilgisayar=e.get('Hostname') or e.get('host') or e.get('computer_name') or e.get('Computer'))); n += 1
    except (zipfile.BadZipFile, tarfile.TarError, RuntimeError, OSError) as h: ic.append(f'HATA {type(h).__name__}: {h}')
    kaynak.append(dict(yol=x['path'], boyut=x['size'], sha256=hashlib.sha256(b).hexdigest(), git_ozeti_dogru=git, icerik=ic, eid1=n, bozuk_satir=bozuk))
with gzip.open('veriler/otrf/olaylar.json.gz', 'wt', encoding='utf-8') as f: json.dump(olay, f, ensure_ascii=False)
json.dump(dict(commit=COMMIT, sysmon_eid=dict(eid), dosyalar=kaynak), open('veriler/otrf/kaynaklar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(olay), 'EID 1 olayi | Sysmon olay turleri:', dict(eid.most_common()))
print('git ozeti yanlis:', [k['yol'] for k in kaynak if not k['git_ozeti_dogru']]); print('EID1 olmayan:', [(k['yol'].split('/')[-1], k['icerik'][:2], k['bozuk_satir']) for k in kaynak if not k['eid1']])
