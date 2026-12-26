# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
r=Path('.');a=(r/'stage3-app.bin').read_bytes();assert hashlib.sha256(a).hexdigest()=='c7a564c84a01bb902e7196c93636ed53d85c3c0b6c0124ffd04706eef4e70307'
b=bytearray(a);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def wr(p,*vs):struct.pack_into('<'+'I'*len(vs),b,p,*vs)
def asm(p,s):
 q=bytes(k.asm(s,p)[0]);b[p:p+len(q)]=q
# Exactly 4 menu states, 0/1/2/3. Use established strong look, preserve its random amplitude, area, probability.
b[0x891bc0:0x891c00]=bytes(0x40)
for i in range(4):wr(0x891bc0+8*i,i,0)
wr(0x891be0,0x7ffffffe,0)
b[0x891c30:0x891d50]=bytes(0x120)
for i,sid in enumerate([0x2017,0x2019,0x2015],1):wr(0x891c00+48*i,0,sid,sid,0,0,0,0,0,0,0,0,0)
for p,end,s in [(0x88c808,0x88c810,'暖色'),(0x88c834,0x88c840,'红色'),(0x88c7d8,0x88c7e0,'彩虹')]:
 q=(s+'\0').encode('utf-16le');b[p:end]=q.ljust(end-p,b'\0')
for p,reg in [(0x88c244,'r0'),(0x88c31c,'r0'),(0x891da0,'r5'),(0x88ee18,'r2'),(0x88ef14,'r5')]:asm(p,f'cmp {reg},#3')
# Native dynamic gate accepts old even mode enum 2/4/6, preserving established strong renderer.
assert not any(a[0x88eeb0:0x88eebc])
asm(0x88eea0,'b #0x88eeb0');asm(0x88eeb0,'lsl r2,r2,#1; bl #0x893f60; b #0x88eea4')
# Combined path directly maps color index (0..2), strength 2.
asm(0x88ef20,'mov r6,r5; mov r5,#2; nop')
(r/'stage3-four-app.bin').write_bytes(b)
import numpy as np
x=np.flatnonzero(np.frombuffer(a,'<u4')!=np.frombuffer(b,'<u4'))*4
(r/'four-actions.json').write_text(json.dumps([dict(at_ms=0,poke=dict(address=int(p),value=int.from_bytes(b[p:p+4],'little'))) for p in x]))
print('four-word changes:',len(x),'SHA256',hashlib.sha256(b).hexdigest())
