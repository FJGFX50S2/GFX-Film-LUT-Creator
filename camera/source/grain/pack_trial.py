# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import sys,struct,zlib,hashlib,json,numpy as np
sys.path.insert(0,'audit-trial')
from audit_static import *
src=Path('pair');out=Path('trial-pair');out.mkdir(exist_ok=True)
a=Path('ram/exit.bin').read_bytes();b=bytearray(Path('ram/menu-linked.bin').read_bytes())
assert b[0x8993f0:0x899400]==bytes(16) and b[0x89b1c0:0x89b1c4]==bytes(4)
struct.pack_into('<I',b,0x8993f0,1);b=bytes(b);Path('ram/trial.bin').write_bytes(b)
f=(src/'FFBOOT.BIN').read_bytes();oldi=(src/'FFINIT.BIN').read_bytes();prof=profile_for_pair(oldi,f);assert sha256(a)==prof['ram']
d=np.flatnonzero(np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8))
allow=[(int(lo,0),int(hi,0)) for lo,hi in json.loads(Path('menu-writes.json').read_text())]+[(0x89bc80,0x89beb0),(0x89bf00,0x89bf80),(0x2199c54,0x2199c58),(0x8993f0,0x8993f4)]
assert all(any(lo<=x<hi for lo,hi in allow) for x in d)
spans=[(at,at+len(q)) for at,q in parse_records(f)];spans.extend((int(x[0]),int(x[-1])+1) for x in np.split(d,np.flatnonzero(np.diff(d)>1)+1))
m=[]
for lo,hi in sorted(spans):
 if m and lo<=m[-1][1]+8:m[-1]=(m[-1][0],max(m[-1][1],hi))
 else:m.append((lo,hi))
raw=bytearray();stock=bytearray(Path('ram/stock.bin').read_bytes())
assert sha256(stock)=='693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d'
for lo,hi in m:
 chunk=b[lo:hi];raw+=struct.pack('<II',lo,len(chunk))+chunk+bytes((-len(chunk))%4);stock[lo:hi]=chunk
raw+=bytes(8);assert stock==b
boot=bytearray(f[:0xe000]);struct.pack_into('<I',boot,0x7d4,len(raw));struct.pack_into('<2I',boot,0xc0c,len(raw),len(raw));boot+=raw;boot+=bytes((-len(boot))%4096)
init=bytearray(oldi);struct.pack_into('<2I',init,0x4784,len(boot),zlib.crc32(boot))
assert init[:0x4784]==oldi[:0x4784] and init[0x478c:]==oldi[0x478c:]
assert len(parse_records(boot))==len(m)
(out/'FFBOOT.BIN').write_bytes(boot);(out/'FFINIT.BIN').write_bytes(init)
info=dict(name='A12U-SILVERGRAIN-LT-ON-TRIAL',base_ram=prof['ram'],ram=sha256(b),init=sha256(init),boot=sha256(boot),boot_len=len(boot),n=len(raw),count=len(m),crc=zlib.crc32(boot),changed_bytes=len(d),compressed=False,scope='2.0.18 independent trial; LT default on; silver default off; no fitter or official release changes')
(out/'manifest.json').write_text(json.dumps(info,indent=2));print(info)
