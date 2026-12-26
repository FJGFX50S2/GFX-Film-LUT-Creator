# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,json,hashlib
r=Path(__file__).resolve().parent.parent
a=(r/'stage2-app.bin').read_bytes(); b=bytearray(a)
def wr(p,*vs):struct.pack_into('<'+'I'*len(vs),b,p,*vs)
# Stage2-03 verified baseline; two former guide IDs are inactive under this overlay.
# Virtual layout inspection only. No option confirmation or setting callback.
wr(0x88d18c,0x891bc0,0x891c00)
assert not any(b[0x891bc0:0x891d50])
for i in range(7):wr(0x891bc0+8*i,i,0)
wr(0x891bf8,0x7ffffffe,0)
b[0x891c00:0x891c30]=b[0x88d088:0x88d0b8]
for i,id in enumerate([0x2016,0x2017,0x2018,0x2019,0x2014,0x2015],1):
 base=0x891c00+48*i
 wr(base,0,id,id,0,0,0,0,0,0,0,0,0)
# Existing custom strings: retain pointer/metrics records; write exact string positions.
for p,end,s in [(0x88c7c0,0x88c7cc,'彩虹弱'),(0x88c7d8,0x88c7e0,'彩虹强'),(0x88c7ec,0x88c7fc,'暖色弱'),(0x88c808,0x88c810,'暖色强'),(0x88c81c,0x88c828,'红色弱'),(0x88c834,0x88c840,'红色强')]:
 x=(s+'\0').encode('utf-16le');assert len(x)<=end-p;b[p:end]=x.ljust(end-p,b'\0')
# First probe wrote at 0x88c804 and corrupts metadata in test snapshot only; restore precisely.
wr(0x88c804,0)
import numpy as np
# Layout changes from baseline + all six labels; explicitly rewrite previous erroneous warm label metadata.
ix=np.flatnonzero(np.frombuffer(a,'<u4')!=np.frombuffer(b,'<u4'))*4
ix=sorted(set(map(int,ix))|{0x88c804,0x88c808,0x88c80c})
actions=[dict(at_ms=0,poke=dict(address=i,value=int.from_bytes(b[i:i+4],'little'))) for i in ix]
(r/'simulator/leak-menu-layout7-actions.json').write_text(json.dumps(actions))
print(len(actions))
