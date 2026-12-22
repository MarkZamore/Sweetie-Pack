"""Validate the exact author stage and approved active payload before publication."""
from pathlib import Path
import io, zipfile, argparse, json, hashlib, runpy, subprocess, sys
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--stage',type=Path,required=True)
parser.add_argument('--verify-only',action='store_true')
parser.add_argument('--output',type=Path)
args=parser.parse_args()
tools=Path('tools').resolve()
sys.path.insert(0,str(tools/'PackData/CurseForge'))
import release_overlay, stage_release, pack_library
def read(p):return json.loads(p.read_bytes())
def require(ok,msg):
    if not ok: raise ValueError(msg)
stage=args.stage.resolve()
author=read(root/'tools/upstream-lock.json')
release_overlay.same_author(read(root/'tools/upstream-client-lock.json'),author)
release_overlay.verify_stage(stage,root,author)
receipt=read(stage/'intake.json')
require(receipt['overlay']==read(root/'tools/overlay-receipt.json'),'Review overlay changes')
require(hashlib.sha256((stage/'intake.json').read_bytes()).hexdigest()==read(root/'library/loaded-mods.json')['upstreamLockSha256'],'Recheck loaded mods')
inventory=read(root/'tools/distribution-lock.json')
actual={p.relative_to(stage/'game').as_posix():p for p in (stage/'game').rglob('*') if p.is_file()}
require(set(actual)=={r['path'] for r in inventory} and len(actual)==len(inventory),'Unexpected active inventory')
for row in inventory:
    file=actual[row['path']]
    require(file.stat().st_size==row['sizeBytes'] and hashlib.sha256(file.read_bytes()).hexdigest()==row['sha256'],str(file))
require(actual['launcher/options-default.txt'].read_bytes()==b'skipMultiplayerWarning:true\n','Check warning seed')
verify=runpy.run_path(str(root/'tools/experimental-warnings/policy.py'))['verify']
verify(root)
runpy.run_path(str(root/'tools/network_logging_policy.py'))['verify'](root)
subprocess.run([sys.executable,'-B',root/'tools/qa/controls.py'],check=True)
revision=subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip()
require(not subprocess.check_output(['git','-C',root,'status','--porcelain']),'Commit reviewed source first')
with zipfile.ZipFile(io.BytesIO(pack_library.build_library(stage/'game',revision,metadata_root=root))) as bundle:
    card=json.loads(bundle.read('library.json'))
require(card['name']=='Sweetie Pack' and card['relativePath']==card['name'] and card['id']=='minecraft-26','Wrong card')
require(sum(x['isLoadedMod'] for x in card['mods'])==len(read(root/'library/loaded-mods.json')['mods']),'Unexpected loaded mod count')
if not args.verify_only:
    if not args.output:parser.error('--output required')
    manifest=stage_release.build_release(root,stage,args.output,revision,card['id'])
    verify(root,manifest)
    require(manifest['files']==sorted(inventory,key=lambda x:x['path']),'Published inventory differs')
print('PASS',revision,len(actual))
