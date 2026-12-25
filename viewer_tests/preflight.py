"""Check every packet before a panel is made."""
import base64, hashlib, io, json, wave
from pathlib import Path


def read(path):return json.loads(path.read_text(encoding='utf8'))


def verify(cache):
 manifest=read(cache.parent/'media/private/manifest.json')
 for k,v in manifest['films'].items():
  for f,h in [(Path(v['source']),v['sha256']),(cache.parent/'media/private'/k/'full.mp4',v['normalized'])]:
   with f.open('rb') as fd:assert hashlib.file_digest(fd,'sha256').hexdigest()==h,k
  for j,(a,b) in enumerate(v['segments']):
   g=cache/k/('%02d.json'%j);im,au=read(g)
   assert g.stat().st_size<1000000 and base64.b64decode(im).startswith(b'\xff\xd8')
   with wave.open(io.BytesIO(base64.b64decode(au))) as f:assert abs(f.getnframes()/f.getframerate()-(b-a))<.2
  assert sum((cache/k/name).stat().st_size for name in ['00.json','01.json'])<1000000
 print('Verified',len(manifest['films']),'original and normalized hashes and packet sets')
