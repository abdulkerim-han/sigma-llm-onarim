# BENIOKU: K-51 ek 2. 50 MB ustundeki Splunk gunluklerini akisla (dusuk bellek, tek tek) okur; cikti bicimi splunk_al.py ile ayni.
# Dosya ici tekrar sayisi (n) tutulmaz, 1 yazilir. Kesilirse ayni komut kaldigi dosyadan surer.
# Kullanim: py -3.13 -I -X utf8 kodlar\yeni_kategori\splunk_al_buyuk.py [--sina]   (--sina: 12 kucuk dosyada eski ciktiyla karsilastirir, yazmaz)
import codecs, collections, gzip, hashlib, html, json, os, re, sys, time, urllib.parse, urllib.request
K = 'veriler/yeni_kategori'; I = json.load(open(f'{K}/splunk_isaretciler.json', encoding='utf-8')); ESIK = 50_000_000; SINA = '--sina' in sys.argv
SYS = {'3', '11', '12', '13', '14'}; DISI = ('SourcePort', 'SourceIp')
TUT = ('Image', 'TargetObject', 'Details', 'EventType', 'NewName', 'TargetFilename', 'User', 'Protocol', 'Initiated', 'DestinationIp', 'DestinationHostname', 'DestinationPort',
       'DestinationPortName', 'DestinationIsIpv6', 'SourcePort', 'SourceIp', 'ServiceName', 'ImagePath', 'ServiceType', 'StartType', 'AccountName')
XML = re.compile(r'<Event[ >].*?</Event>', re.S); BAS = re.compile(r'(?m)^(?=\d\d/\d\d/\d{4} \d\d:\d\d:\d\d(?:\.\d+)? [AP]M\s*$)')
def xml(x):
    e = re.search(r'<EventID[^>]*>(\d+)</EventID>', x)
    if not e: return
    ch = re.search(r'<Channel>([^<]*)', x)
    d = {a: html.unescape(v or '') for a, v in re.findall(r"<Data Name=['\"](\w+)['\"](?:/>|>([^<]*)</Data>)", x)} if e[1] in SYS or e[1] == '7045' else {}
    return e[1], (ch[1] if ch else ''), d
def metin(b):
    e = re.search(r'(?m)^EventCode=(\d+)', b)
    if not e: return
    ch = re.search(r'(?m)^LogName=(.*)', b); d = {a.replace(' ', ''): v.strip() for a, v in re.findall(r'(?m)^\s*([A-Z][\w ]+?):[ \t]+(.*)$', b)}
    if e[1] == '7045': d = {**d, 'ImagePath': d.get('ServiceFileName', ''), 'StartType': d.get('ServiceStartType', ''), 'AccountName': d.get('ServiceAccount', '')}
    return e[1], (ch[1] if ch else ''), d
def akis(yol, oz):
    r = urllib.request.urlopen(urllib.request.Request(f"https://media.githubusercontent.com/media/splunk/attack_data/{I['commit']}/" + urllib.parse.quote(yol), headers={'User-Agent': 'research-client'}), timeout=180)
    dec, t, bic = None, '', None
    while True:
        b = r.read(1 << 20); oz['h'].update(b); oz['n'] += len(b)
        if dec is None: dec = codecs.getincrementaldecoder('utf-16' if b[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8')('replace')
        t += dec.decode(b, not b); bic = bic or ('xml' if '<Event' in t else None)
        if bic == 'xml' or '<Event' in t:
            son = 0
            for m in XML.finditer(t): son = m.end(); yield xml(m.group())
            t = t[son:]
        else:
            p = BAS.split(t); t = p.pop() if b else ''
            for x in p if b else p: yield metin(x)
        if not b: return
def isle(x, yaz):
    oz = dict(h=hashlib.sha256(), n=0); say, tek, gor, L = collections.Counter(), collections.Counter(), set(), []
    p = f"{K}/parca/{x['oid'][:20]}.json.gz"; f = gzip.open(p + '.yeni', 'wt', encoding='utf-8') if yaz else None
    if f: f.write('{"olaylar": [')
    for o in akis(x['yol'], oz):
        if not o: continue
        i, ch, d = o; say[i] += 1; c = ch.lower()
        if not (i in SYS and 'sysmon' in c or i == '7045' and 'sysmon' not in c): continue
        e = {a: d[a] for a in TUT if a in d}; k = json.dumps([i, {a: v for a, v in e.items() if a not in DISI}], sort_keys=True); s = hashlib.sha1(k.encode()).digest()
        if s in gor: continue
        gor.add(s); tek[i] += 1; e = dict(e, EventID=i, n=1)
        if f: f.write((', ' if len(gor) > 1 else '') + json.dumps(e, ensure_ascii=False))
        else: L.append(k)
    if oz['h'].hexdigest() != x['oid']: raise ValueError('ozet yanlis')
    o = dict(yol=x['yol'], oid=x['oid'], boyut=oz['n'], eid=dict(say), tekil=dict(tek))
    if f: f.write('], "ozet": ' + json.dumps(o, ensure_ascii=False) + '}'); f.close(); os.replace(p + '.yeni', p)
    return o, L
D = {x['oid']: x for x in I['dosyalar'] if 'oid' in x}.values()
if SINA:
    kucuk = sorted((x for x in D if x['boyut'] <= ESIK and os.path.exists(f"{K}/parca/{x['oid'][:20]}.json.gz")), key=lambda x: x['boyut']); iyi = 0
    for x in kucuk[40:480:40] + [x for x in kucuk if 'system' in x['yol'].rsplit('/', 1)[1] and x['boyut'] > 2e5][:3]:
        o, L = isle(x, False); e = json.load(gzip.open(f"{K}/parca/{x['oid'][:20]}.json.gz", 'rt', encoding='utf-8'))
        E = sorted(json.dumps([z['EventID'], {a: v for a, v in z.items() if a not in DISI + ('EventID', 'n')}], sort_keys=True) for z in e['olaylar'])
        ok = o['eid'] == e['ozet']['eid'] and sorted(L) == E; iyi += ok; print('AYNI' if ok else 'FARKLI', len(E), x['boyut'] // 1000, 'KB', x['yol'][9:])
    print('ayni', iyi); sys.exit()
B = sorted((x for x in D if x['boyut'] > ESIK), key=lambda x: x['boyut'])
for j, x in enumerate(B, 1):
    if os.path.exists(f"{K}/parca/{x['oid'][:20]}.json.gz"): continue
    for dene in range(4):
        try: o, _ = isle(x, True); print(f"{time.strftime('%H:%M')} {j}/{len(B)} {x['boyut'] // 10**6} MB tekil {o['tekil']} {x['yol'][9:]}", flush=True); break
        except Exception as h: print('HATA', x['yol'], repr(h)[:150], flush=True); time.sleep(20)
print('BITTI')
