# BENIOKU: Bilgisayardaki Ollama'ya soru gonderip cevabi alir; test icin iki sahte model icerir.
"""Model istemcileri. Yalnizca standart kutuphane kullanir (Ollama HTTP API)."""
import json, time, urllib.request, urllib.error

class Ollama:
    def __init__(self, ad, url='http://localhost:11434', sicaklik=0.7, num_ctx=8192, en_fazla_token=1500):
        self.ad, self.url, self.sicaklik, self.num_ctx = ad, url.rstrip('/'), sicaklik, num_ctx
        self.en_fazla_token = en_fazla_token

    def sor(self, sistem, istem, tohum, bicim=None):
        govde = {
            'model': self.ad, 'stream': False,
            'messages': [{'role': 'system', 'content': sistem}, {'role': 'user', 'content': istem}],
            'options': {'temperature': self.sicaklik, 'seed': tohum, 'num_ctx': self.num_ctx,
                        'num_predict': self.en_fazla_token},   # kosan uretimi keser (bkz. K-13)
        }
        if bicim is not None:
            govde['format'] = bicim   # JSON semasi: Ollama uretimi bu yapiyla sinirlar (K-22)
        govde = json.dumps(govde).encode()
        t0 = time.time()
        req = urllib.request.Request(self.url + '/api/chat', data=govde, headers={'Content-Type': 'application/json'})
        # K-49 ek 2: llama-server istem onbellegini RAM'de biriktirip sanal bellegi tuketiyor; her 60 istekte model bellekten bosaltilir.
        self.istek = getattr(self, 'istek', 0) + 1
        if self.istek % 60 == 0:
            try:
                urllib.request.urlopen(urllib.request.Request(self.url + '/api/generate', data=json.dumps(dict(model=self.ad, keep_alive=0)).encode(),
                                                              headers={'Content-Type': 'application/json'}), timeout=120).read()
                time.sleep(5)
            except OSError as x:
                print(f'    [i] model bosaltilamadi: {x}', flush=True)
        # K-34: Ollama zaman zaman tek bir istege 500 donuyor (or. bellek, model yeniden yukleme). Ayni istek ayni
        # tohumla bekleyerek en fazla 3 kez daha gonderilir; yine olmazsa hata yukari iletilir (--devam ile surdurulur).
        for deneme, bekle in enumerate((10, 30, 90, None)):
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    yanit = json.loads(r.read())
                break
            except (urllib.error.HTTPError, urllib.error.URLError, ConnectionError, TimeoutError) as x:   # TimeoutError: K-49 ek 2
                kod = getattr(x, 'code', None)
                govde_hata = b''
                if kod is not None:
                    try:
                        govde_hata = x.read()[:500]
                        print(f'    [!] Ollama yanit govdesi: {govde_hata!r}', flush=True)
                    except Exception:
                        pass
                # K-35: "token repeat limit reached" = model ayni belirteci dongude uretti (bozuk cikti). Denemeler
                # tukenirse kosu durmaz; bos yanit donulur ve deneme gecersiz sayilir.
                if bekle is None and b'repeat limit' in govde_hata:
                    return dict(metin='', sure_sn=round(time.time() - t0, 2), girdi_token=None,
                                cikti_token=None, bitis_nedeni='tekrar_siniri')
                if bekle is None or (kod is not None and kod < 500):
                    raise
                print(f'    [!] Ollama hatasi ({kod or x}); {bekle} sn sonra yeniden deneniyor', flush=True)
                time.sleep(bekle)
        return dict(metin=yanit['message']['content'], sure_sn=round(time.time() - t0, 2),
                    girdi_token=yanit.get('prompt_eval_count'), cikti_token=yanit.get('eval_count'),
                    bitis_nedeni=yanit.get('done_reason'))

class Sahte:
    """Hatti modelsiz test etmek icin. kimlik: kurali aynen dondurur; kahin: orijinal kurali dondurur."""
    def __init__(self, tur, orijinaller):
        self.ad, self.tur, self.orijinaller = f'sahte_{tur}', tur, orijinaller
        self.gorev = None
    def sor(self, sistem, istem, tohum, bicim=None):
        import re
        if self.tur == 'kahin':
            y = self.orijinaller[self.gorev]
        else:
            y = re.search(r"Current rule:\n```yaml\n(.*?)```", istem, re.S).group(1)
        return dict(metin=f"```yaml\n{y}\n```\nCHANGES:\n- (sahte model)", sure_sn=0, girdi_token=None, cikti_token=None)

def model_yap(tanim, ayar, orijinaller=None):
    if tanim['saglayici'] == 'ollama':
        return Ollama(tanim['ad'], ayar['ollama_url'], ayar['sicaklik'], ayar['num_ctx'], ayar.get('en_fazla_token', 1500))
    return Sahte(tanim['saglayici'].replace('sahte_', ''), orijinaller)
