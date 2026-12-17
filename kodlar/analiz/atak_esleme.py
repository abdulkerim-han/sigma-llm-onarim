# BENIOKU: (1) Test hedeflerinin ATT&CK teknigi x bolum dagilimi, (2) varyasyon olaylarinin kural teknigine eslenmesi.
# Teknikler SigmaHQ kurallarinin kendi etiketlerinden okunur. Kullanim: py -3.13 kodlar\analiz\atak_esleme.py > sonuclar_loglar\atak_esleme.txt
import collections, glob, gzip, json, os, re, sys
import yaml
sys.stdout.reconfigure(encoding='utf-8')
G = {os.path.basename(p)[:-4]: open(p, encoding='utf-8').read() for p in glob.glob('veriler/sigmahq/*.yml')}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')): G.setdefault(g['kural_id'], g['orijinal_yaml'])
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
T = {k: [t[7:].upper() for t in yaml.safe_load(G[k]).get('tags', []) if re.match(r'attack\.t\d', t)] for k in E}
B = ('duzeltme', 'dogrulama', 'test'); say = {k: collections.Counter(s['bolum'] for s in E[k] if s['etiket'] == 'hedef') for k in E}
print(f'{"kural":44}{"teknik":34}' + ''.join(f'{b:>11}' for b in B))
for k in E: print(f'{k:44}{",".join(T[k]):34}' + ''.join(f'{say[k][b]:>11}' for b in B))
tek = collections.defaultdict(collections.Counter)
for k in E:
    for t in T[k]: tek[t].update(say[k])
print('\nTeknik basina hedef davranis (bir kuralin birden cok teknigi olabilir)')
for t, c in sorted(tek.items()): print(f'{t:12}' + ''.join(f'{c[b]:>11}' for b in B) + ('   testte yok' if not c['test'] else '') + ('   gelistirmede yok' if not c['duzeltme'] else ''))
print('Testteki teknik:', sum(c['test'] > 0 for c in tek.values()), '| bunlardan gelistirmede de olan:', sum(c['test'] > 0 and c['duzeltme'] > 0 for c in tek.values()))
O = json.load(open('veriler/varyasyon/olaylar_v2.json', encoding='utf-8')); V = collections.defaultdict(collections.Counter)
for x in O:
    for a in x['alt_grup']: V[x['niyet_kural']][a] += 1
A = ['temel', 'sira', 'harf', 'yol', 'bosluk', 'kodlama', 'zincir', 'diger', 'benzer_zararsiz']
print(f'\nVaryasyon olaylari: kural (teknik) x alt grup\n{"":80}' + ''.join(f'{a[:9]:>10}' for a in A))
for k in V: print(f'{k + " (" + ",".join(T[k]) + ")":80}' + ''.join(f'{V[k][a]:>10}' for a in A))
