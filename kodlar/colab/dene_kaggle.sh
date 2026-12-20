# BENIOKU: Kaggle defterini Linux/WSL uzerinde sahte modelle dener (iki kart, sure dolmasi, kaldigi yerden surme). Arguman: proje klasoru.
set -e
R=$1; rm -rf /tmp/kt && mkdir -p /tmp/kt/proje /tmp/kt/girdi && cd /tmp/kt
python3 - "$R" <<'P'
import json,sys,io,zipfile,base64
c=json.load(open(sys.argv[1]+'/colab/sigma_kosu_kaggle.ipynb',encoding='utf-8'))['cells'][1]
s=''.join(c['source']); b=s.split("b64decode('")[1].split("'")[0]
zipfile.ZipFile(io.BytesIO(base64.b64decode(b))).extractall('/tmp/kt/proje')
P
python3 -m venv --without-pip v; curl -s https://bootstrap.pypa.io/get-pip.py -o gp.py; v/bin/python gp.py -q
v/bin/pip -q install pySigma==2.0.1 pySigma-backend-sqlite==2.1.1 PyYAML==6.0.3 click==8.5.0 colorama==0.4.6 prettytable==3.18.0
v/bin/pip -q install --no-deps sigma-cli==3.1.0
cd proje
echo "## 1: kisa sure"; timeout 300 ../v/bin/python -u kodlar/colab/kosu_kaggle.py --cikti /tmp/kt/c1 --girdi /tmp/kt/girdi --bitis $(($(date +%s)+25)) --kart 2 --sahte --sinir 1 --aralik 2 | tail -22
echo "## 2: devam"; rm -rf sonuclar_loglar; mkdir -p ../girdi/eski; cp -r /tmp/kt/c1 ../girdi/eski/
timeout 500 ../v/bin/python -u kodlar/colab/kosu_kaggle.py --cikti /tmp/kt/c2 --girdi /tmp/kt/girdi --bitis $(($(date +%s)+480)) --kart 2 --sahte --sinir 1 --aralik 2 > o2.txt; grep -E "^\[i\]|hazir, sur" o2.txt | head -20; tail -13 o2.txt
for f in /tmp/kt/c2/*/kayit.jsonl; do python3 -c "
import json,sys; r=[json.loads(l) for l in open('$f')]; k=[(x.get('is_id') or x.get('id'),x.get('kosul'),x.get('tekrar')) for x in r]; print(len(k),len(set(k)),end=' | ')"; done; echo; ps aux | grep -c "[d]eney.py" || true
