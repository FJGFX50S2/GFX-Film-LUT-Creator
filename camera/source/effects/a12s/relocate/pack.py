# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import hashlib,struct,zlib,json,numpy as np
p=Path('A11src/delta-lab/raw-candidate');q=Path('relocate/package');q.mkdir(exist_ok=True)
a=Path('A11src/delta-lab/raw-candidate/integrated-restored.bin').read_bytes();b=Path('relocate/target.bin').read_bytes();f=(p/'FFBOOT.BIN').read_bytes();n=struct.unpack_from('<I',f,0xc0c)[0];r=f[0xe000:0xe000+n];i=0;spans=[]
while True:
 at,z=struct.unpack_from('<II',r,i);i+=8
 if not z:assert not at and i==len(r);break
 assert a[at:at+z]==r[i:i+z];spans.append((at,at+z));i+=(z+3)&~3
d=np.flatnonzero(np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8));spans.extend((int(x[0]),int(x[-1])+1) for x in np.split(d,np.flatnonzero(np.diff(d)>1)+1));m=[]
for lo,hi in sorted(spans):
 if m and lo<=m[-1][1]+8:m[-1]=(m[-1][0],max(m[-1][1],hi))
 else:m.append((lo,hi))
raw=bytearray();clone=bytearray(a)
for lo,hi in m:
 chunk=b[lo:hi];raw+=struct.pack('<II',lo,len(chunk))+chunk+bytes((-len(chunk))%4);clone[lo:hi]=chunk
raw+=bytes(8);assert clone==b
boot=bytearray(f[:0xe000]);assert struct.unpack_from('<I',boot,0x7d4)[0]==n;struct.pack_into('<I',boot,0x7d4,len(raw));struct.pack_into('<2I',boot,0xc0c,len(raw),len(raw));boot+=raw;boot+=bytes((-len(boot))%4096)
init=bytearray((p/'FFINIT.BIN').read_bytes());struct.pack_into('<II',init,0x4784,len(boot),zlib.crc32(boot))
(q/'FFBOOT.BIN').write_bytes(boot);(q/'FFINIT.BIN').write_bytes(init)
print(json.dumps(dict(base_sha=hashlib.sha256(a).hexdigest(),target_sha=hashlib.sha256(b).hexdigest(),boot_sha=hashlib.sha256(boot).hexdigest(),init_sha=hashlib.sha256(init).hexdigest(),boot_len=len(boot),delta_len=len(raw),changed_bytes=len(d),changed_ranges=[[hex(int(x[0])),hex(int(x[-1])+1)] for x in np.split(d,np.flatnonzero(np.diff(d)>1)+1)]),indent=2))
