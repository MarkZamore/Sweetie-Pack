"""Read the complete public release, including every archived member."""
import os, json, hashlib, zipfile, io, urllib.request, concurrent.futures, time
from pathlib import Path
base='https://github.com/MarkZamore/Sweetie-Pack/releases/download/pack-latest/'
def digest(b):return hashlib.sha256(b).hexdigest()
def fetch(name,sha,size):
    assert name==Path(name).name and name.isascii()
    for n in range(4):
        try:
            with urllib.request.urlopen(base+name+'?verify='+str(time.time_ns()),timeout=60) as stream:
                body=stream.read(size+1)
            assert len(body)<=size and digest(body)==sha
            return body
        except Exception:
            if n==3:raise
            time.sleep(3)
raw=fetch('pack-manifest.json',os.environ['EXPECTED_SHA'],8*1024*1024)
m=json.loads(raw)
assert m['revision']==os.environ['GITHUB_SHA'] and m['packId']=='minecraft-26'
assert m['files']==sorted(json.loads(Path('tools/distribution-lock.json').read_bytes()),key=lambda x:x['path'])
pins={r['path']:r for r in m['files']}
assert sorted(p for a in m['assets'] for p in a['covers'])==sorted(pins)
def check(k,b):
    assert len(b)==pins[k]['sizeBytes'] and digest(b)==pins[k]['sha256'],k
    if k.startswith('launcher/') or k=='portable-pack.json':assert b==Path(k).read_bytes()
def download(a):
    b=fetch(a['name'],a['sha256'],a['sizeBytes'])
    assert len(b)==a['sizeBytes']
    if a['kind']=='jar':
        assert len(a['covers'])==1
        check(a['covers'][0],b)
    else:
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            assert sorted(z.namelist())==sorted(a['covers'])
            for k in z.namelist():check(k,z.read(k))
    return len(b)
with concurrent.futures.ThreadPoolExecutor(6) as pool:total=sum(pool.map(download,m['assets']))
a=m['library']
b=fetch(a['name'],a['sha256'],a['sizeBytes'])
assert len(b)==a['sizeBytes']
with zipfile.ZipFile(io.BytesIO(b)) as z:
    assert sorted(z.namelist())==['library.json','preview.jpg']
    assert z.read('preview.jpg')==Path('library/preview.jpg').read_bytes()
    c=json.loads(z.read('library.json'))
    assert c['revision']==m['revision'] and c['name']==c['relativePath']=='Sweetie Pack' and c['id']==m['packId']
    links=json.loads(Path('library/mod-pages.json').read_bytes())
    ids={x['id']:x['version'] for x in json.loads(Path('library/loaded-mods.json').read_bytes())['mods']}
    mods=[x for x in c['mods'] if x['isLoadedMod']]
    assert len(mods)==m['modCount']==len(ids)
    for x in mods:
        assert x['websiteAvailable'] and x['websiteUrl']==links[x['id']] and x['version']==ids[x['id']]
assert Path('launcher/options-default.txt').read_text()=='skipMultiplayerWarning:true\n'
print('PUBLIC PASS',m['revision'],digest(raw),len(m['assets']),total,len(pins),len(ids),a['sha256'])
