# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import sys,struct,zlib,hashlib,json,numpy as np
sys.path.insert(0,'audit/verification')
from audit_static import *
src=Path('pair-u');out=Path('u-v7-pair');out.mkdir(exist_ok=True)
a=Path('ram/base-u.bin').read_bytes();b=Path('ram/u-v7.bin').read_bytes()
f=(src/'FFBOOT.BIN').read_bytes();oldi=(src/'FFINIT.BIN').read_bytes();prof=profile_for_pair(oldi,f);assert sha256(a)==prof['ram']
d=np.flatnonzero(np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8))
allow=[(int(lo,0),int(hi,0)) for lo,hi in json.loads(Path('u-v7-writes.json').read_text())]
assert all(any(lo<=x<hi for lo,hi in allow) for x in d)
spans=[(at,at+len(q)) for at,q in parse_records(f)];spans.extend((int(x[0]),int(x[-1])+1) for x in np.split(d,np.flatnonzero(np.diff(d)>1)+1))
m=[]
for lo,hi in sorted(spans):
 if m and lo<=m[-1][1]+8:m[-1]=(m[-1][0],max(m[-1][1],hi))
 else:m.append((lo,hi))
raw=bytearray();stock=bytearray(Path('ram/preoverlay.bin').read_bytes())
stock[0x598:0x59c]=struct.pack('<I',0xe30b3394);stock[0x1f000:0x1f008]=bytes(8)
assert sha256(stock)=='693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d'
for lo,hi in m:
 chunk=b[lo:hi];raw+=struct.pack('<II',lo,len(chunk))+chunk+bytes((-len(chunk))%4);stock[lo:hi]=chunk
raw+=bytes(8);assert stock==b
boot=bytearray(f[:0xe000]);struct.pack_into('<I',boot,0x7d4,len(raw));struct.pack_into('<2I',boot,0xc0c,len(raw),len(raw));boot+=raw;boot+=bytes((-len(boot))%4096)
init=bytearray(oldi);struct.pack_into('<2I',init,0x4784,len(boot),zlib.crc32(boot))
assert init[:0x4784]==oldi[:0x4784] and init[0x478c:]==oldi[0x478c:]
assert len(parse_records(boot))==len(m)
(out/'FFBOOT.BIN').write_bytes(boot);(out/'FFINIT.BIN').write_bytes(init)
info=dict(name='A12U-LT-shortcut-IQ-research',base_ram=prof['ram'],ram=sha256(b),init=sha256(init),boot=sha256(boot),boot_len=len(boot),n=len(raw),count=len(m),crc=zlib.crc32(boot),changed_bytes=len(d),compressed=False,scope='2.0.18 trial; no effects or fitter changes')
(out/'manifest.json').write_text(json.dumps(info,indent=2));print(info)
