# BENIOKU: K-56. Yeni kategorilerin (Registry, Network, File, Service) olaylari, kural bilgisi ve logsource -> EventID eslemesi.
# deney_kategori.py ve gorev_kur_kategori.py bunu kullanir. Model calistirmaz.
import gzip, json, os, sys
import yaml

KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOD, '..', 'hat'))

# kural -> (kod, kategori bilgisi). Kurallar K-51 ek 4 kabul olcutunu saglayan bes kural.
_REG = dict(logsource={'category': 'registry_set', 'product': 'windows'}, olay='Windows registry value set (Sysmon Event ID 13)',
            alanlar=['EventType', 'Image', 'TargetObject', 'Details', 'User'])
_NET = dict(logsource={'category': 'network_connection', 'product': 'windows'}, olay='Windows network connection (Sysmon Event ID 3)',
            alanlar=['Image', 'User', 'Protocol', 'Initiated', 'SourceIp', 'SourcePort', 'DestinationIp', 'DestinationHostname', 'DestinationPort'])
_FILE = dict(logsource={'category': 'file_event', 'product': 'windows'}, olay='Windows file creation (Sysmon Event ID 11)',
             alanlar=['Image', 'TargetFilename', 'User'])
_SVC = dict(logsource={'product': 'windows', 'service': 'system'}, olay='Windows service installation (System log, Event ID 7045)',
            alanlar=['Provider_Name', 'EventID', 'ServiceName', 'ImagePath', 'ServiceType', 'StartType', 'AccountName'])
KURALLAR = {
    'registry_set_asep_reg_keys_modification_currentversion': dict(kod='R1', **_REG),
    'net_connection_win_susp_initiated_uncommon_or_suspicious_locations': dict(kod='N1', **_NET),
    'file_event_win_startup_folder_file_write': dict(kod='F1', **_FILE),
    'file_event_win_creation_system_file': dict(kod='F3', **_FILE),
    'win_system_susp_service_installation_folder': dict(kod='S1', **_SVC),
}


def olaylar(kok='.'):
    """-> satirlar (olay alanlari + anahtar, bolum, event_id), hedef {kural: anahtarlar}, olcum_disi {kural: anahtarlar}, yakin {kural: anahtarlar}"""
    ham = json.load(gzip.open(os.path.join(kok, 'veriler/yeni_kategori/olaylar.json.gz'), 'rt', encoding='utf-8'))
    satirlar, hedef, disari, yakin = [], {k: set() for k in KURALLAR}, {k: set() for k in KURALLAR}, {k: set() for k in KURALLAR}
    for i, o in enumerate(ham):
        s = dict(o['olay'], anahtar=o['anahtar'], bolum=o['bolum'], event_id=f'r{i}')
        if s['EventID'] == '7045':
            s['Provider_Name'] = 'Service Control Manager'   # kural_tara.py ile ayni: System gunlugunun saglayicisi
        satirlar.append(s)
        for k, b in KURALLAR.items():
            if k in o['hedef']: hedef[k].add(o['anahtar'])
            if k in o['olcum_disi']: disari[k].add(o['anahtar'])
            elif b['kod'] in o['yakin']: yakin[k].add(o['anahtar'])
    return satirlar, hedef, disari, yakin


def logsource_olaylari(metin):
    """Kuralin logsource'u hangi olay kimliklerine bakar (SIEM'deki eslemeyle). (EventID kumesi, ek suzgec) ya da (set(), None)."""
    try:
        ls = yaml.safe_load(metin.split('\n---\n')[0]).get('logsource') or {}
    except Exception:
        return set(), None
    if not isinstance(ls, dict) or str(ls.get('product', 'windows')).lower() != 'windows':
        return set(), None
    c, sv = str(ls.get('category') or '').lower(), str(ls.get('service') or '').lower()
    if c == 'registry_set': return {'13'}, None
    if c == 'registry_add': return {'12'}, lambda e: e.get('EventType') == 'CreateKey'
    if c == 'registry_delete': return {'12'}, lambda e: str(e.get('EventType', '')).startswith('Delete')
    if c == 'registry_rename': return {'14'}, None
    if c == 'registry_event': return {'12', '13', '14'}, None
    if c == 'network_connection': return {'3'}, None
    if c == 'file_event': return {'11'}, None
    if not c and sv == 'system': return {'7045'}, None
    return set(), None


def eslesen_anahtarlar(deg, satirlar, metin):
    """Kurali tum olaylarda calistirir, logsource'un bakmadigi olaylari atar; eslesen anahtar kumesi."""
    eid, suz = logsource_olaylari(metin)
    m = deg.calistir(metin)
    out = set()
    for e, v in m.items():
        if not v: continue
        s = satirlar[int(e[1:])]
        if s['EventID'] in eid and (suz is None or suz(s)):
            out.add(s['anahtar'])
    return out


def sigmahq_metni(kural, kok='.'):
    for a in json.load(gzip.open(os.path.join(kok, 'veriler/yeni_kategori/kural_adaylari.json.gz'), 'rt', encoding='utf-8')):
        if a['ad'] == kural:
            return a['yaml']
    raise KeyError(kural)
