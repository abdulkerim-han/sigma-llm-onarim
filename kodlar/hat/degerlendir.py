# BENIOKU: Bir kurali olaylar uzerinde calistirip hangilerinin eslestigini dondurur (ana deneyde pySigma + SQLite).
"""Kurali olaylar uzerinde calistirip event_id -> eslesti mi? sozlugu dondurur.
motor='zircolite' resmi degerlendiricidir; 'yedek' yalnizca hizli on kontrol ve test icindir
(windash, re, base64offset gibi modifier'lari desteklemez; desteklenmeyen modifier'da 'eslesmedi' der)."""
import json, os, subprocess, tempfile, yaml
from yedek_motor import SigmaEngine

YEDEK_DESTEKLI = {'contains', 'endswith', 'startswith', 'all'}

def desteklenmeyen_modifierlar(kural):
    bulunan = set()
    det = kural.get('detection', {}) if isinstance(kural, dict) else {}
    def gez(b):
        if isinstance(b, dict):
            for k, v in b.items():
                for m in k.split('|')[1:]:
                    if m not in YEDEK_DESTEKLI: bulunan.add(m)
                gez(v)
        elif isinstance(b, list):
            for x in b: gez(x)
    for k, v in det.items():
        if k != 'condition': gez(v)
    return bulunan

class DonusturmeHatasi(Exception):
    pass

PROTOTIP_ALANLARI = ['EventID', 'Image', 'CommandLine', 'OriginalFileName', 'ParentImage', 'User', 'event_id']

class Degerlendirici:
    """alanlar=None: prototipin sabit alan listesi. alanlar='hepsi': olaydaki tum alanlar (gizli_alanlar haric;
    referans kural deneyi, kurallar Description, IntegrityLevel gibi alanlara da bakiyor)."""
    def __init__(self, olaylar, motor='yedek', zircolite_exe=None, calisma_klasoru=None, alanlar=None, gizli_alanlar=()):
        self.olaylar = olaylar
        self.motor = motor
        self.zexe = zircolite_exe
        self.tmp = calisma_klasoru or tempfile.mkdtemp(prefix='degerlendir_')
        os.makedirs(self.tmp, exist_ok=True)
        def sec(e):
            if alanlar == 'hepsi':
                return {k: v for k, v in e.items() if k not in gizli_alanlar}
            return {k: e[k] for k in (alanlar or PROTOTIP_ALANLARI)}
        if motor == 'zircolite':
            self.olay_dosyasi = os.path.join(self.tmp, 'olaylar.json')
            with open(self.olay_dosyasi, 'w', encoding='utf-8') as f:
                json.dump([sec(e) for e in olaylar], f, ensure_ascii=False)
        elif motor == 'pysigma':
            # Gelistirme/test icin: Zircolite'in kullandigi pySigma + SQLite yolunun aynisi, exe olmadan.
            import re, sqlite3
            from sigma.backends.sqlite import sqliteBackend
            satirlar = [sec(e) for e in olaylar]
            kol = sorted({k for s in satirlar for k in s})
            self.db = sqlite3.connect(':memory:')
            self.db.create_function('regexp', 2, lambda p, x: 1 if x is not None and re.search(p, x) else 0)
            self.db.execute('CREATE TABLE logs (rid INTEGER, ' + ', '.join(f'"{c}" TEXT COLLATE NOCASE' for c in kol) + ')')
            self.db.executemany(f'INSERT INTO logs VALUES (?, {",".join("?" * len(kol))})',
                                [[i] + [None if s.get(c) is None else str(s.get(c)) for c in kol] for i, s in enumerate(satirlar)])
            self.be = sqliteBackend()

    def calistir(self, kural_yaml):
        if self.motor == 'pysigma':
            from sigma.collection import SigmaCollection
            try:
                q = self.be.convert(SigmaCollection.from_yaml(kural_yaml))
            except Exception as x:
                raise DonusturmeHatasi(f'pySigma kurali donusturemedi: {type(x).__name__}: {str(x)[:200]}')
            if not q:
                raise DonusturmeHatasi('pySigma kurali donusturemedi (bos sorgu).')
            sorgu = q[0].replace('<TABLE_NAME>', 'logs').replace('SELECT *', 'SELECT rid', 1)
            try:
                eslesen = {r[0] for r in self.db.execute(sorgu)}
            except Exception as x:
                raise DonusturmeHatasi(f'Sorgu calismadi: {str(x)[:200]}')
            return {ev['event_id']: i in eslesen for i, ev in enumerate(self.olaylar)}
        if self.motor == 'yedek':
            try:
                e = SigmaEngine(kural_yaml)
                return {ev['event_id']: bool(e.matches(ev)) for ev in self.olaylar}
            except Exception as x:
                raise DonusturmeHatasi(f'Yedek motor kurali isleyemedi: {type(x).__name__}')
        kural_yolu = os.path.join(self.tmp, 'kural.yml')
        cikti = os.path.join(self.tmp, 'cikti.json')
        for p in (kural_yolu, cikti):
            if os.path.exists(p): os.remove(p)
        with open(kural_yolu, 'w', encoding='utf-8') as f:
            f.write(kural_yaml)
        r = subprocess.run([self.zexe, '--events', self.olay_dosyasi, '--rules', kural_yolu, '--outfile', cikti],
                           capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
        eslesen = set()
        if 'Converted 0 rules' in (r.stdout + r.stderr):
            # Kural Sigma olarak gecerli ama motor donusturemiyor (or. anahtar kelime listesi). Bu bir
            # model hatasidir, hattin cokmesi degil: cagiran tarafa ozel istisna ile bildirilir (K-15).
            raise DonusturmeHatasi('Zircolite kurali donusturemedi (orn. alan adi olmayan anahtar kelime listesi).')
        if os.path.exists(cikti):
            with open(cikti, encoding='utf-8') as f:
                veri = json.load(f)
            for d in veri:
                for m in d.get('matches', []):
                    # Zircolite kendi alan listesinde olmayan alanlari (event_id) dondurmez; row_id girdideki
                    # 1'den baslayan siradir. Komut satiriyla capraz kontrol edilir (sessiz eslesme kaybini onler).
                    ev = self.olaylar[int(m['row_id']) - 1]
                    if (m.get('CommandLine') or '') != (ev.get('CommandLine') or ''):
                        raise RuntimeError(f"Zircolite row_id={m['row_id']} olay sirasiyla uyusmuyor")
                    eslesen.add(ev['event_id'])
                if d.get('count', 0) and not eslesen:
                    raise RuntimeError('Zircolite eslesme bildirdi ama hicbiri olaylara baglanamadi')
        elif r.returncode != 0:
            raise RuntimeError('Zircolite hatasi: ' + (r.stderr or r.stdout)[-800:])
        return {ev['event_id']: ev['event_id'] in eslesen for ev in self.olaylar}
