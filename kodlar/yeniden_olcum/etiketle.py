# BENIOKU: 8 kural icin her davranisi (bolum, Image, CommandLine) hedef_tanimlari.yml'deki tanima gore
# "hedef" / "kapsam_disi" / "sarmalayici" olarak, gerekcesiyle etiketler. Kural eslesmesi KULLANILMAZ.
# Cikti: etiketler.json.gz (yalniz hedef ve sarmalayici satirlari; listede olmayan her davranis kapsam_disi)
#        etiket_listesi.csv (elle kontrol icin hedef ve sarmalayici satirlari)
# Kullanim: python3 etiketle.py <havuz.jsonl.gz> <bolme.json> <cikti_klasoru>
import sys, os, re, json, gzip, csv, base64, collections

havuz_yolu, bolme_yolu, cikti = sys.argv[1:4]
os.makedirs(cikti, exist_ok=True)
ham = [json.loads(l) for l in gzip.open(havuz_yolu, 'rt', encoding='utf-8')]
bolme = json.load(open(bolme_yolu))

dav = {}
for e in ham:
    b = bolme.get(e['event_id'])
    if b is None:                      # sizinti temizliginde cikarilan olay
        continue
    k = (b, (e.get('Image') or '').lower(), e.get('CommandLine') or '')
    d = dav.setdefault(k, dict(bolum=b, Image=e.get('Image') or '', CommandLine=e.get('CommandLine') or '',
                               OriginalFileName=e.get('OriginalFileName') or '', kullanicilar=set(), olay_sayisi=0))
    d['kullanicilar'].add(e.get('User') or '')
    d['olay_sayisi'] += 1

def ad(d):
    return d['Image'].replace('/', '\\').split('\\')[-1].lower()

def program_mi(d, *adlar):
    return ad(d) in adlar or d['OriginalFileName'].lower() in adlar

def argumanlar(cl):
    cl = cl.strip()
    if cl.startswith('"'):
        j = cl.find('"', 1)
        return cl[j + 1:] if j > 0 else ''
    p = cl.split(None, 1)
    return p[1] if len(p) > 1 else ''

KABUK = ('cmd.exe', 'powershell.exe', 'pwsh.exe', 'powershell_ise.exe', 'wmic.exe', 'cscript.exe', 'wscript.exe')
PS = ('powershell.exe', 'pwsh.exe')
PARAM = r'(?:^|\s)[-/–—](\w+)'          # PowerShell parametreleri -, / veya tire benzeri isaretle yazilabilir

def ps_param(cl, tam_ad, ek=()):
    """Komut satirinda, tam_ad parametresinin kisaltmasi (PowerShell on ek eslesmesi) olan parametreleri ve degerlerini dondurur."""
    out = []
    for m in re.finditer(PARAM + r'(?:\s+(?![-/\u2013\u2014])("[^"]*"|\S+))?', cl):
        p = m.group(1).lower()
        if p in ek or tam_ad.startswith(p):
            out.append((p, (m.group(2) or '').strip('"')))
    return out

def b64_coz(s):
    s = s.strip().strip('"\'')
    if len(s) < 8 or not re.fullmatch(r'[A-Za-z0-9+/=]+', s):
        return None
    try:
        ham_ = base64.b64decode(s + '=' * (-len(s) % 4))
    except Exception:
        return None
    for kod in ('utf-16-le', 'utf-8'):
        try:
            t = ham_.decode(kod)
            if t and sum(ch.isprintable() or ch in '\r\n\t' for ch in t) / len(t) > 0.9:
                return t
        except Exception:
            pass
    return None

# ---------------- olcutler: (etiket, gerekce) ----------------
def net_user_add(d):
    cl = d['CommandLine']
    if program_mi(d, 'net.exe', 'net1.exe'):
        if re.search(r'(?i)\b(local)?group\b', cl):
            return 'kapsam_disi', 'grup islemi; yeni hesap olusturulmuyor'
        if re.search(r'(?i)\buser\b', cl) and re.search(r'(?i)\s/add\b', cl):
            return 'hedef', 'net user ... /add ile yeni hesap olusturuluyor'
        return 'kapsam_disi', 'net komutu yeni kullanici olusturmuyor'
    if ad(d) in KABUK and re.search(r'(?i)\bnet1?(\.exe)?"?\s+user\b[^&|]*\s/add\b', cl):
        return 'sarmalayici', 'net user /add komutunu baslatan ust surec'
    return 'kapsam_disi', 'net.exe/net1.exe degil'

def regedit_import_keys(d):
    cl = d['CommandLine']
    if program_mi(d, 'regedit.exe'):
        arg = argumanlar(cl)
        if re.search(r'(?i)(^|\s)[/-][ea](\s|$)', arg):
            return 'kapsam_disi', 'regedit /e veya /a: disa aktarma'
        dosya = [t for t in re.findall(r'"[^"]+"|\S+', arg) if not re.match(r'^[/-]\w$', t)]
        if dosya:
            return 'hedef', f'regedit dosyadan ice aktariyor: {dosya[0][:60]}'
        return 'kapsam_disi', 'regedit argumansiz (arayuz) acilmis'
    if ad(d) in KABUK and re.search(r'(?i)\bregedit(\.exe)?"?\s+[^&|]*\.reg\b', cl) \
            and not re.search(r'(?i)regedit(\.exe)?"?\s+[/-][ea]\s', cl):
        return 'sarmalayici', 'regedit ice aktarmasini baslatan ust surec'
    return 'kapsam_disi', 'regedit.exe degil'

def schtasks_creation(d):
    cl = d['CommandLine']
    if program_mi(d, 'schtasks.exe'):
        if re.search(r'(?i)(^|\s)[/-]create\b', cl):
            kul = [u for u in d['kullanicilar'] if not re.search(r'(?i)AUTHORI|AUTORI', u)]
            if kul:
                return 'hedef', f'schtasks /create, kullanici hesabi: {kul[0]}'
            return 'kapsam_disi', 'schtasks /create ama sistem hesabiyla (tanim disi)'
        return 'kapsam_disi', 'schtasks /create degil'
    if ad(d) in KABUK and re.search(r'(?i)schtasks(\.exe)?"?\s[^&|]*[/-]create\b', cl):
        return 'sarmalayici', 'schtasks /create komutunu baslatan ust surec'
    return 'kapsam_disi', 'schtasks.exe degil'

def sc_stop_service(d):
    cl = d['CommandLine']
    if program_mi(d, 'sc.exe'):
        if re.search(r'(?i)^(\\\\\S+\s+)?stop(\s|$)', argumanlar(cl).strip()):
            return 'hedef', 'sc stop ile hizmet durduruluyor'
        return 'kapsam_disi', 'sc.exe baska bir alt komutla calisiyor'
    if ad(d) in KABUK and re.search(r'(?i)\bsc(\.exe)?"?\s+(\\\\\S+\s+)?stop\s', cl):
        return 'sarmalayici', 'sc stop komutunu baslatan ust surec'
    return 'kapsam_disi', 'sc.exe degil'

def _kodlu(cl):
    """-EncodedCommand (ve kisaltmalari, -ec) ile verilen base64 yukleri."""
    return [(p, v) for p, v in ps_param(cl, 'encodedcommand', ek=('ec',)) if re.fullmatch(r'[A-Za-z0-9+/=]{8,}', v or '')]

def powershell_encode(d):
    cl = d['CommandLine']
    if program_mi(d, *PS):
        k = _kodlu(cl)
        if k:
            return 'hedef', f'-{k[0][0]} parametresiyle base64 yuk ({len(k[0][1])} karakter)'
        return 'kapsam_disi', 'kodlanmis komut parametresi yok'
    if ad(d) in KABUK and re.search(r'(?i)\b(powershell|pwsh)(\.exe)?"?\s', cl) and _kodlu(cl):
        return 'sarmalayici', 'kodlanmis PowerShell surecini baslatan ust surec'
    return 'kapsam_disi', 'powershell.exe/pwsh.exe degil'

def _invoke_yuku(cl):
    for tok in re.findall(r'[A-Za-z0-9+/]{16,}={0,2}', cl):
        t = b64_coz(tok)
        if t and re.search(r'(?i)invoke-', t):
            return t
    return None

def powershell_base64_invoke(d):
    cl = d['CommandLine']
    if program_mi(d, *PS):
        t = _invoke_yuku(cl)
        if t:
            m = re.search(r'(?i)invoke-\w+', t)
            return 'hedef', f'base64 yuk cozuldugunde {m.group(0)} cagrisi iceriyor'
        return 'kapsam_disi', 'cozulen base64 yukte Invoke- cagrisi yok'
    if ad(d) in KABUK and re.search(r'(?i)\b(powershell|pwsh)(\.exe)?"?\s', cl) and _invoke_yuku(cl):
        return 'sarmalayici', 'Invoke- iceren kodlu PowerShell surecini baslatan ust surec'
    return 'kapsam_disi', 'powershell.exe/pwsh.exe degil'

def powershell_set_policies_to_unsecure_level(d):
    cl = d['CommandLine']
    def politika(c):
        for p, v in ps_param(c, 'executionpolicy', ek=('ep',)):
            if len(p) >= 2 and v.lower() in ('bypass', 'unrestricted'):
                return p, v
        m = re.search(r'(?i)Set-ExecutionPolicy\b[^;|&]*?\b(Bypass|Unrestricted)\b', c)
        return ('Set-ExecutionPolicy', m.group(1)) if m else None
    if program_mi(d, 'powershell.exe', 'pwsh.exe', 'powershell_ise.exe'):
        pv = politika(cl)
        if pv:
            return 'hedef', f'{pv[0]} {pv[1]}'
        return 'kapsam_disi', 'Bypass/Unrestricted calistirma politikasi parametresi yok'
    if ad(d) in KABUK and re.search(r'(?i)\b(powershell|pwsh)(\.exe)?"?\s', cl) and politika(cl):
        return 'sarmalayici', 'politika parametreli PowerShell surecini baslatan ust surec'
    return 'kapsam_disi', 'PowerShell degil'

def sysinternals_sysmon_config_update(d):
    cl = d['CommandLine']
    if re.fullmatch(r'sysmon(64)?a?\.exe', ad(d)):
        m = re.search(r'(?i)(?:^|\s)[-/]c(?:\s+("[^"]+"|\S+))?\s*$', argumanlar(cl))
        if m and m.group(1):
            return 'hedef', f'sysmon -c ile yapilandirma guncelleniyor: {m.group(1)[:60]}'
        if m:
            return 'kapsam_disi', 'argumansiz -c: yalnizca gecerli yapilandirmayi gosterir'
        return 'kapsam_disi', 'yapilandirma guncellemesi yok (kurulum/kaldirma/argumansiz)'
    if ad(d) in KABUK and re.search(r'(?i)sysmon(64)?(\.exe)?"?\s+[-/]c\s+\S', cl):
        return 'sarmalayici', 'sysmon -c komutunu baslatan ust surec'
    return 'kapsam_disi', 'Sysmon degil'

# ---------------- K-30: kapsam genisletme (13.11.2026), 9 yeni kural ----------------
TIRE = '-/–—―'          # -, /, en/em tire, yatay cubuk: Windows araclari hepsini kabul eder

def _alt_komut(cl):
    """Uzak sunucu (\\\\ad) atlandiktan sonraki ilk argumani kucuk harfle dondurur."""
    a = argumanlar(cl).strip()
    a = re.sub(r'^\\\\\S+\s+', '', a)
    return a.split(None, 1)[0].lower() if a else ''

def susp_local_system_owner_account_discovery(d):
    cl = d['CommandLine']
    if program_mi(d, 'whoami.exe', 'quser.exe', 'qwinsta.exe'):
        return 'hedef', f'{ad(d)} ile oturum/kullanici bilgisi listeleniyor'
    if program_mi(d, 'query.exe'):
        if re.search(r'(?i)\b(user|session)\b', cl):
            return 'hedef', 'query user/session ile oturumlar listeleniyor'
        return 'kapsam_disi', 'query.exe kullanici/oturum sorgusu degil'
    if program_mi(d, 'cmdkey.exe'):
        if re.search(rf'(?i)(^|\s)[{TIRE}]l(ist)?\b', argumanlar(cl)):
            return 'hedef', 'cmdkey /list ile kayitli kimlik bilgileri listeleniyor'
        return 'kapsam_disi', 'cmdkey listeleme degil'
    if program_mi(d, 'wmic.exe'):
        if re.search(r'(?i)\buseraccount\b', cl) and re.search(r'(?i)\b(get|list)\b', cl):
            return 'hedef', 'wmic useraccount ile hesaplar listeleniyor'
        return 'kapsam_disi', 'wmic kullanici hesabi listelemesi degil'
    if program_mi(d, 'net.exe', 'net1.exe'):
        m = re.search(r'(?i)\buser\b(.*)$', cl)
        if not m or re.search(r'(?i)\b(local)?group\b', cl[:m.start()]):
            return 'kapsam_disi', 'net user komutu degil'
        kalan = m.group(1)
        if re.search(rf'(?i)(^|\s)[{TIRE}]\w', kalan):
            return 'kapsam_disi', 'net user anahtarli (/add, /delete, /domain, /active ...): listeleme degil'
        konum = re.findall(r'"[^"]*"|\S+', kalan)
        if len(konum) <= 1:
            return 'hedef', 'net user ile yerel hesaplar listeleniyor/goruntuleniyor'
        return 'kapsam_disi', 'net user <hesap> <parola>: parola degistirme'
    if ad(d) in KABUK and re.search(r'(?i)\b(whoami|quser|qwinsta)\b|wmic(\.exe)?"?\s+useraccount', cl):
        return 'sarmalayici', 'hesap kesfi komutunu baslatan ust surec'
    return 'kapsam_disi', 'hesap kesfi araci degil'

_INDIR = (r'(?i)downloadstring|downloaddata|downloadfile|net\.webclient|invoke-webrequest|\biwr\b|\birm\b|'
          r'invoke-restmethod|xmlhttp|\.load\(\s*[\'"]https?:|start-bitstransfer')
_CALISTIR = r'(?i)\b(iex|invoke-expression)\b'

def _beşik(cl):
    c = cl.replace('`', '')
    return bool(re.search(_INDIR, c) and re.search(_CALISTIR, c))

def powershell_download_iex(d):
    cl = d['CommandLine']
    if program_mi(d, *PS):
        if _beşik(cl):
            return 'hedef', 'uzak icerik indirilip IEX/Invoke-Expression ile bellekte calistiriliyor'
        return 'kapsam_disi', 'indir-ve-calistir (download cradle) yok'
    if ad(d) in KABUK and re.search(r'(?i)\b(powershell|pwsh)(\.exe)?"?\s', cl) and _beşik(cl):
        return 'sarmalayici', 'indir-calistir PowerShell surecini baslatan ust surec'
    return 'kapsam_disi', 'powershell.exe/pwsh.exe degil'

def cmd_del_execution(d):
    cl = d['CommandLine']
    if program_mi(d, 'cmd.exe'):
        if re.search(r'(?i)(^|[\s&|("])(del|erase)\s+\S', argumanlar(cl)):
            return 'hedef', 'cmd yerlesik del/erase komutuyla dosya siliniyor'
        return 'kapsam_disi', 'del/erase komutu yok'
    return 'kapsam_disi', 'cmd.exe degil'

def sc_create_service(d):
    cl = d['CommandLine']
    if program_mi(d, 'sc.exe'):
        if _alt_komut(cl) == 'create':
            return 'hedef', 'sc create ile yeni hizmet olusturuluyor'
        return 'kapsam_disi', f'sc.exe baska alt komut: {_alt_komut(cl) or "(yok)"}'
    if ad(d) in KABUK and re.search(r'(?i)\bsc(\.exe)?"?\s+(\\\\\S+\s+)?create\s', cl):
        return 'sarmalayici', 'sc create komutunu baslatan ust surec'
    return 'kapsam_disi', 'sc.exe degil'

def _certutil_indir(cl):
    return re.search(rf'(?i)(^|\s)[{TIRE}](urlcache|verifyctl|url)\b', cl) and re.search(r'(?i)\b(https?|ftp)://', cl)

def certutil_download(d):
    cl = d['CommandLine']
    if program_mi(d, 'certutil.exe'):
        if _certutil_indir(cl):
            return 'hedef', 'certutil urlcache/verifyctl/url ile uzak dosya cekiliyor'
        return 'kapsam_disi', 'certutil indirme yapmiyor (decode, encode, backupdb, addstore ...)'
    if ad(d) in KABUK and re.search(r'(?i)\bcertutil(\.exe)?"?\s', cl) and _certutil_indir(cl):
        return 'sarmalayici', 'certutil indirmesini baslatan ust surec'
    return 'kapsam_disi', 'certutil.exe degil'

def _bits_indir(cl):
    if re.search(rf'(?i)(^|\s)[{TIRE}]transfer\b', cl):
        return 'transfer'
    if re.search(rf'(?i)(^|\s)[{TIRE}](addfile|download)\b', cl) and re.search(r'(?i)\b(https?|ftp)://', cl):
        return 'addfile + URL'
    return None

def bitsadmin_download(d):
    cl = d['CommandLine']
    if program_mi(d, 'bitsadmin.exe'):
        t = _bits_indir(cl)
        if t:
            return 'hedef', f'bitsadmin {t} ile dosya indiriliyor'
        return 'kapsam_disi', 'bitsadmin is yonetimi (create, resume, complete, setnotifycmdline ...), indirme yok'
    if ad(d) in KABUK and re.search(r'(?i)\bbitsadmin(\.exe)?"?\s', cl) and _bits_indir(cl):
        return 'sarmalayici', 'bitsadmin indirmesini baslatan ust surec'
    return 'kapsam_disi', 'bitsadmin.exe degil'

_GECICI = r'(?i)\\(temp|tmp|appdata|users\\public|programdata|windows\\temp)\\|%temp%|%appdata%'

def csc_susp_dynamic_compilation(d):
    cl = d['CommandLine']
    if program_mi(d, 'csc.exe'):
        if re.search(_GECICI, cl):
            return 'hedef', 'csc.exe gecici/kullanici klasorundeki kodu derliyor (anlik derleme)'
        return 'kapsam_disi', 'csc.exe gecici/kullanici klasoru disinda derleme (yazilim derleme)'
    return 'kapsam_disi', 'csc.exe degil'

def hostname_execution(d):
    if program_mi(d, 'hostname.exe'):
        return 'hedef', 'hostname araci calistirildi'
    return 'kapsam_disi', 'hostname.exe degil'

def _hive_dok(cl):
    return re.search(r'(?i)\b(save|export)\b', cl) and \
        re.search(r'(?i)\b(hklm|hkey_local_machine)\\+(sam|system|security)\b(?!\\)', cl)

def reg_dumping_sensitive_hives(d):
    cl = d['CommandLine']
    if program_mi(d, 'reg.exe'):
        if _hive_dok(cl):
            return 'hedef', 'reg save/export ile SAM/SYSTEM/SECURITY kovani dosyaya yaziliyor'
        return 'kapsam_disi', 'hassas kovan disa aktarimi degil'
    if ad(d) in KABUK and re.search(r'(?i)\breg(\.exe)?"?\s', cl) and _hive_dok(cl):
        return 'sarmalayici', 'kovan disa aktarimini baslatan ust surec'
    return 'kapsam_disi', 'reg.exe degil'

OLCUTLER = {f.__name__: f for f in (net_user_add, regedit_import_keys, schtasks_creation, sc_stop_service,
                                    powershell_encode, powershell_base64_invoke,
                                    powershell_set_policies_to_unsecure_level, sysinternals_sysmon_config_update,
                                    susp_local_system_owner_account_discovery, powershell_download_iex, cmd_del_execution,
                                    sc_create_service, certutil_download, bitsadmin_download,
                                    csc_susp_dynamic_compilation, hostname_execution, reg_dumping_sensitive_hives)}

etiketler, say = {}, collections.Counter()
for kural, f in OLCUTLER.items():
    satir = []
    for (b, _, _), d in dav.items():
        et, ger = f(d)
        say[(kural, b, et)] += 1
        if et != 'kapsam_disi':
            satir.append(dict(bolum=b, Image=d['Image'], CommandLine=d['CommandLine'], etiket=et, gerekce=ger))
    etiketler[kural] = satir

with gzip.open(os.path.join(cikti, 'etiketler.json.gz'), 'wt', encoding='utf-8') as fp:
    json.dump(dict(davranis_sayisi=len(dav), varsayilan='kapsam_disi', etiketler=etiketler), fp, ensure_ascii=False)
with open(os.path.join(cikti, 'etiket_listesi.csv'), 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.writer(fp)
    w.writerow(['kural', 'bolum', 'etiket', 'program', 'CommandLine', 'gerekce'])
    for kural, satir in etiketler.items():
        for s in sorted(satir, key=lambda x: (x['bolum'], x['etiket'], x['CommandLine'])):
            w.writerow([kural, s['bolum'], s['etiket'], s['Image'].split('\\')[-1], s['CommandLine'][:1000], s['gerekce']])

print(f'{len(dav)} davranis etiketlendi')
print(f'{"kural":44}' + ''.join(f'{b:>22}' for b in ('duzeltme', 'dogrulama', 'test')) + '   (hedef/sarmalayici)')
for kural in OLCUTLER:
    print(f'{kural:44}' + ''.join(f'{say[(kural, b, "hedef")]:>16}/{say[(kural, b, "sarmalayici")]:<5}'
                                  for b in ('duzeltme', 'dogrulama', 'test')))
