# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import hashlib,struct,zlib,json,numpy as np
a=Path('A11src/delta-lab/raw-candidate/integrated-restored.bin').read_bytes()
b=Path('menu-root/candidate.bin').read_bytes()
sha=lambda z:hashlib.sha256(z).hexdigest()
assert sha(a)=='a1dd5a78edf0937bb45d8a4a432205d9462cd2aec735274a5241c67fb7abeef7'
assert sha(b)=='52ee161940326a9ac46a33a63c8f98ad1a2befc8796da955ce1bdb3e7b15c6a6'
d=np.flatnonzero(np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8))
assert all(0x870400<=i<0x879000 or 0x890000<=i<0x89b000 or 0x17dbaf4<=i<0x17dbb30 for i in d)
t=bytearray(a);t[0x870400:0x879000]=b[0x870400:0x879000]
assert t[0x890000:]==a[0x890000:]
assert t[0x870000:0x879000]==b[0x870000:0x879000]
assert t[0x851000:0x859000]==b[0x851000:0x859000]
Path('relocate/target.bin').write_bytes(t)
print('target',sha(t),'diffs against A11',sum(x!=y for x,y in zip(a,t)),'diffs against A12R',sum(x!=y for x,y in zip(b,t)))
