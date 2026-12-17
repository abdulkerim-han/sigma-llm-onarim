# BENIOKU: Prototip deneyini calistirir (169 olay, 4 gorev); sigma check denetimi de buradadir.
"""Dikey dilim: bozulmus kural -> (amac | amac+FP/FN) prompt -> model -> sozdizimi denetimi -> degerlendirme -> kayit.
Kullanim (CALISMAMIZ klasorunden):
    py -3 kodlar/hat/calistir.py kodlar/hat/ayarlar.yml            # gorev uret + deneyi kos
    py -3 kodlar/hat/calistir.py kodlar/hat/ayarlar.yml --yalniz-gorev
Her model cagrisi sonuclar_loglar/kosu_<zaman>/kayit.jsonl'e tam haliyle (prompt, ham yanit, kural, metrikler) yazilir."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time, yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bozma import mutantlar, yaml_yaz, model_icin_yaml
from degerlendir import Degerlendirici, DonusturmeHatasi, desteklenmeyen_modifierlar
from metrikler import hesapla, etiket_bu_kural_icin
from istem import SISTEM, istem_kur, yaml_cikar, yapisal_denetim
from model import model_yap

def yukle_yaml(p):
    with open(p, encoding='utf-8') as f: return yaml.safe_load(f)

def bolum(olaylar, ad):
    return [e for e in olaylar if e['split'] == ad]

def hata_sayisi(r):
    return r['FP'] + r['FN']

def sigma_check(sigma_exe, metin, klasor):
    """sigma_exe: sigma-cli yolu; 'modul' ise exe yerine Python modulu cagrilir (Windows uygulama denetimi
    imzasiz exe'leri engellediginde; bkz. K-19)."""
    if sigma_exe == 'modul':
        komut = [sys.executable, '-c', 'from sigma.cli.main import main; main()', 'check']
    elif not sigma_exe or not shutil.which(sigma_exe) and not os.path.exists(sigma_exe):
        return None, 'sigma-cli bulunamadi'
    else:
        komut = [sigma_exe, 'check']
    p = os.path.join(klasor, 'aday.yml')
    with open(p, 'w', encoding='utf-8') as f: f.write(metin)
    try:
        r = subprocess.run(komut + [p], capture_output=True, text=True, encoding='utf-8', errors='replace')
    except OSError as x:
        return None, f'sigma-cli calistirilamadi: {x}'
    cikti = (r.stdout + r.stderr)[-1500:]
    if sigma_exe == 'modul' and 'ModuleNotFoundError' in cikti:
        return None, 'sigma-cli Python modulu yok'
    return (r.returncode == 0), cikti

def gorev_uret(kurallar, olaylar, deg, kok):
    gorevler = []
    duz, test = bolum(olaylar, 'duzeltme_aday'), bolum(olaylar, 'test_aday')
    for kid, yol in kurallar.items():
        orj = yukle_yaml(os.path.join(kok, yol))
        orj_yaml = yaml_yaz(orj)
        orj_m = deg.calistir(orj_yaml)
        goruldu = set()
        for mut, bilgi in mutantlar(orj):
            mut_yaml = yaml_yaz(mut)
            m = deg.calistir(mut_yaml)
            imza = tuple(sorted(k for k, v in m.items() if v))
            if imza in goruldu or m == orj_m: continue
            rd, rt = hesapla(m, duz, kid), hesapla(m, test, kid)
            if hata_sayisi(rd) == 0 or hata_sayisi(rt) == 0:
                continue      # duzeltmede geri bildirim yok ya da testte olculecek hata yok
            goruldu.add(imza)
            gorevler.append(dict(gorev_id=f'{kid}__{len([g for g in gorevler if g["kural_id"]==kid])+1:02d}',
                                 kural_id=kid, tur='kontrollu_bozma', bozma=bilgi,
                                 orijinal_yaml=orj_yaml, bozuk_yaml=mut_yaml, model_yaml=model_icin_yaml(mut),
                                 orijinal_test=hesapla(orj_m, test, kid), bozuk_duzeltme=rd, bozuk_test=rt))
    return gorevler

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ayar'); ap.add_argument('--kok', default='.')
    ap.add_argument('--yalniz-gorev', action='store_true')
    ap.add_argument('--motor', help='ayardaki motoru gecersiz kil (zircolite|yedek)')
    a = ap.parse_args()
    ayar = yukle_yaml(a.ayar); kok = a.kok
    olaylar = json.load(open(os.path.join(kok, ayar['etiket_dosyasi']), encoding='utf-8'))
    hedefler = yukle_yaml(os.path.join(kok, ayar['hedef_tanimlari']))
    motor = a.motor or ayar['motor']
    kosu = os.path.join(kok, ayar['cikti_klasoru'], time.strftime('kosu_%Y%m%d_%H%M%S'))
    os.makedirs(kosu, exist_ok=True)
    shutil.copy(a.ayar, os.path.join(kosu, 'ayarlar.yml'))
    deg = Degerlendirici(olaylar, motor, os.path.join(kok, ayar.get('zircolite_exe', '')), os.path.join(kosu, 'tmp'))

    gorevler = gorev_uret(ayar['kurallar'], olaylar, deg, kok)
    json.dump(gorevler, open(os.path.join(kosu, 'gorevler.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'[+] {len(gorevler)} onarim gorevi uretildi ({motor} motoru) -> {kosu}')
    for g in gorevler:
        print(f"    {g['gorev_id']:28} {g['bozma']['op']:13} duz FP{g['bozuk_duzeltme']['FP']}/FN{g['bozuk_duzeltme']['FN']}  test FP{g['bozuk_test']['FP']}/FN{g['bozuk_test']['FN']}")
    if a.yalniz_gorev: return

    duz, test = bolum(olaylar, 'duzeltme_aday'), bolum(olaylar, 'test_aday')
    orijinaller = {g['gorev_id']: g['orijinal_yaml'] for g in gorevler}
    kayit = open(os.path.join(kosu, 'kayit.jsonl'), 'a', encoding='utf-8')
    if sigma_check(ayar.get('sigma_exe'), 'title: x', deg.tmp)[0] is None:
        print('[!] UYARI: sigma-cli bulunamadi; yalnizca yapisal denetim yapilacak. ayarlar.yml > sigma_exe tam yolunu kontrol et.')
    k_ust = ayar['geri_bildirim_ust_sinir']
    for mt in ayar['modeller']:
        model = model_yap(mt, ayar, orijinaller)
        for g in gorevler:
            kid = g['kural_id']; hedef = hedefler[kid]['hedef_davranis_en']
            m0 = deg.calistir(g['bozuk_yaml'])
            fp = [e for e in duz if etiket_bu_kural_icin(e, kid) == 'normal' and m0[e['event_id']]][:k_ust]
            fn = [e for e in duz if etiket_bu_kural_icin(e, kid) == 'hedef' and not m0[e['event_id']]][:k_ust]
            orj_test = deg.calistir(g['orijinal_yaml'])
            for kosul in ayar['kosullar']:
                for t in range(ayar['tekrar']):
                    tohum = int(hashlib.sha1(f"{g['gorev_id']}|{t}".encode()).hexdigest()[:8], 16)
                    if hasattr(model, 'gorev'): model.gorev = g['gorev_id']
                    hata = None; denemeler = []; kural_metni = None
                    for d in range(ayar['sozdizimi_deneme'] + 1):
                        istem = istem_kur(kosul, g['model_yaml'], hedef, fp, fn, hata)
                        y = model.sor(SISTEM, istem, tohum + d)
                        metin, degisiklik = yaml_cikar(y['metin'])
                        hata, kd = yapisal_denetim(metin)
                        sc_ok, sc_cikti = (None, None)
                        if not hata:
                            sc_ok, sc_cikti = sigma_check(ayar.get('sigma_exe'), metin, deg.tmp)
                            if sc_ok is False: hata = sc_cikti
                        eslesme = None
                        if not hata:
                            try:
                                eslesme = deg.calistir(metin)
                            except DonusturmeHatasi as x:
                                hata = str(x)
                        denemeler.append(dict(istem=istem, yanit=y, hata=hata, sigma_check=sc_cikti))
                        print(f"      . {g['gorev_id']} {kosul} t{t} deneme{d+1}: {y['sure_sn']} sn, "
                              f"{y.get('cikti_token')} token, bitis={y.get('bitis_nedeni')}, "
                              f"{'GECERLI' if not hata else 'gecersiz: ' + hata.splitlines()[0][:70]}", flush=True)
                        if not hata:
                            kural_metni = metin; break
                    satir = dict(gorev_id=g['gorev_id'], kural_id=kid, model=model.ad, kosul=kosul, tekrar=t,
                                 tohum=tohum, gecerli=kural_metni is not None, deneme_sayisi=len(denemeler),
                                 denemeler=denemeler, degisiklikler=degisiklik if kural_metni else None)
                    if kural_metni:
                        uyari = desteklenmeyen_modifierlar(kd) if motor == 'yedek' else set()
                        m = eslesme
                        satir.update(kural=kural_metni, duzeltme=hesapla(m, duz, kid), test=hesapla(m, test, kid),
                                     test_orijinalle_ayni=all(m[e['event_id']] == orj_test[e['event_id']] for e in test
                                                              if etiket_bu_kural_icin(e, kid) in ('hedef', 'normal')),
                                     yedek_motor_uyarisi=sorted(uyari))
                    kayit.write(json.dumps(satir, ensure_ascii=False) + '\n'); kayit.flush()
                    tr = satir.get('test', {})
                    print(f"  {model.ad:14} {g['gorev_id']:28} {kosul:13} t{t} gecerli={satir['gecerli']} "
                          f"test FP{tr.get('FP','-')}/FN{tr.get('FN','-')} F1={tr.get('f1')}")
    kayit.close()
    print('[+] Bitti. Ozet icin: py -3 kodlar/hat/ozet.py', kosu)

if __name__ == '__main__':
    main()
