# BENIOKU: K-51 ek 2. Kuraldan bagimsiz davranis tanimlariyla bolum basina destek sayar. Sigma kurali ve model calistirmaz; etiket degildir.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\destek_say.py > sonuclar_loglar\yeni_kategori_destek.txt
import collections, glob, gzip, hashlib, json, re, sys
sys.path.insert(0, 'kodlar/yeni_kategori'); from sade import sade
B = json.load(open('veriler/kahin/bolme.json', encoding='utf-8')); eski = collections.defaultdict(set)
for l in gzip.open('veriler/havuz.jsonl.gz', 'rt', encoding='utf-8'):
    i = re.search(r'"event_id": ?"([^"]+)"', l)[1]; eski[re.search(r'"_source": ?"([^"]+)"', l)[1].rsplit('/', 1)[0]].add(B.get(i))
def bolum(k):
    for b in ('duzeltme', 'dogrulama', 'test'):
        if b in eski.get(k, ()): return b
    h = int(hashlib.sha1(k.encode()).hexdigest(), 16) % 10; return 'duzeltme' if h < 4 else 'dogrulama' if h < 6 else 'test'
YAZ = re.compile(r'(?i)(\\users\\public\\|\\appdata\\|\\temp\\|^["\']?[a-z]:\\temp\\|\\downloads\\|/downloads/|\\desktop\\|\\users\\[^\\]+\\(documents|music|pictures|videos)\\|\\programdata\\|\\perflogs\\|\\\$recycle\.bin\\|\\windows\\(tasks|tracing)\\|\\users\\[^\\]+\\[^\\]+$)')
SISTEM = {x + '.exe' for x in 'svchost lsass csrss winlogon services smss wininit explorer taskhost taskhostw spoolsv conhost dllhost rundll32 regsvr32 runtimebroker lsm lsaiso userinit dwm ctfmon sihost searchindexer werfault cmd powershell wuauclt'.split()}
SI = {'psexec': 'psexec', 'procdump': 'procdump', 'sdelete': 'sdelete', 'system monitor': 'sysmon', 'process explorer': 'procexp', 'process monitor': 'procmon', 'autoruns': 'autoruns', 'pskill': 'pskill', 'pslist': 'pslist', 'psloggedon': 'psloggedon', 'psservice': 'psservice', 'handle': 'handle', 'active directory explorer': 'adexplorer', 'streams': 'streams', 'accesschk': 'accesschk', 'psinfo': 'psinfo', 'psgetsid': 'psgetsid', 'whois': 'whois', 'tcpview': 'tcpview', 'strings': 'strings', 'livekd': 'livekd', 'sigcheck': 'sigcheck'}
def tani(e):
    i, im, ad = e['EventID'], (e.get('Image') or ''), (e.get('Image') or '').lower().rsplit('\\', 1)[-1]
    if i == '13':
        t, d = (e.get('TargetObject') or '').lower(), (e.get('Details') or '')
        if re.search(r'\\currentversion\\(run|runonce|runonceex|runservices|runservicesonce|policies\\explorer\\run)\\', t) and d not in ('', '(Empty)', 'Binary Data') and not d.startswith(('DWORD', 'QWORD')): yield 'R1'
        if re.search(r'\\winlogon\\(shell|userinit|notify|taskman|system)|image file execution options\\[^\\]+\\debugger$|silentprocessexit\\[^\\]+\\monitorprocess$|\\windows\\appinit_dlls$', t) and d not in ('', '(Empty)'): yield 'R2'
        m = re.search(r'\\sysinternals\\([^\\]+)\\eulaaccepted$', t)
        if m and not ad.startswith(SI.get(m[1], m[1].replace(' ', ''))): yield 'R3'
    elif i == '3' and (e.get('Initiated') or '').lower() == 'true':
        if YAZ.search(im) and not re.search(r'(?i)^c:\\programdata\\(microsoft|chocolatey|package cache)\\', im): yield 'N1'
        if ad in ('wscript.exe', 'cscript.exe'): yield 'N2'
    elif i == '11':
        f = (e.get('TargetFilename') or '').lower(); fa = f.rsplit('\\', 1)[-1]
        if '\\start menu\\programs\\startup\\' in f and fa != 'desktop.ini': yield 'F1'
        if f.startswith('c:\\users\\public\\') and re.search(r'\.(exe|dll|scr|com|bat|cmd|ps1|vbs|vbe|js|jse|hta|wsf|cpl|msi)$', f): yield 'F2'
        if fa in SISTEM and not re.search(r'^c:\\(windows\\(system32|syswow64|winsxs|softwaredistribution|servicing|installer|prefetch|explorer\.exe)|\$windows|program files)', f): yield 'F3'
    elif i == '7045':
        p = e.get('ImagePath') or ''
        if YAZ.search(p) and 'windows defender' not in p.lower(): yield 'S1'
        if re.search(r'(?i)(%comspec%|\bcmd(\.exe)?["\s]|powershell|pwsh|wscript|cscript|mshta|rundll32|regsvr32|\.(ps1|vbs|bat|cmd|js)\b)', p): yield 'S2'
AL = {'13': ('Image', 'TargetObject', 'Details'), '3': ('Image', 'DestinationPort'), '11': ('Image', 'TargetFilename'), '7045': ('ServiceName', 'ImagePath')}
H = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set))); kb, nd = collections.Counter(), 0
for p in sorted(glob.glob('veriler/yeni_kategori/parca/*.json.gz')):
    j = json.load(gzip.open(p, 'rt', encoding='utf-8')); k = j['ozet']['yol'].rsplit('/', 1)[0]; b = bolum(k); nd += 1
    for e in j['olaylar']:
        for t in tani(e): H[t][b][tuple(sade(e.get(a) or '', a) for a in AL[e['EventID']])].add(k)
print('dosya', nd)
for t in ('R1', 'R2', 'R3', 'N1', 'N2', 'F1', 'F2', 'F3', 'S1', 'S2'):
    d, v, s = (H[t][b] for b in ('duzeltme', 'dogrulama', 'test')); v2 = {z: k for z, k in v.items() if z not in d}; s2 = {z: k for z, k in s.items() if z not in d and z not in v}
    g = lambda x: f"{len(x)} davranis/{len(set().union(set(), *x.values()))} klasor"
    uy = len(s2) >= 3 and len(set().union(set(), *s2.values())) >= 2 and len(d) >= 2
    print(f"\n{t}: gelistirme {g(d)} | dogrulama {g(v2)} | test {g(s2)} (tekrar cikmadan {len(s)}) -> {'UYGUN' if uy else 'KESIF'}")
    for b, x in (('G', d), ('D', v2), ('T', s2)):
        for z in sorted(x)[:6 if b == 'T' else 3]: print(f"   {b} {len(x[z])} kl. " + ' | '.join(q[:90] for q in z))
