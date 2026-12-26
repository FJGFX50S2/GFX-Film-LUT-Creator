# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from elftools.elf.elffile import ELFFile
r=Path('recover');p=Path('portrait-final')
base=(r/'parent-label-app.bin').read_bytes();a=bytearray((r/'grey-summary-probe-app.bin').read_bytes())
k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
asm="""mov r0,#0x20000000
mov r1,r7
ldr r2,[sp,#0x30]
movw r3,#0x333c
ldrb r3,[r2,r3]
add r2,r2,#0x33c0
add r2,r2,#8
bl #0x892c00
dsb sy
mov r0,#0x20000000
movw r1,#6192
movw r2,#16512
clean:
add r3,r0,r2
line:
mcr p15,0,r0,c7,c10,1
add r0,r0,#64
cmp r0,r3
blo line
add r0,r0,#64
subs r1,r1,#1
bne clean
dsb sy
movw r0,#0x5004
movt r0,#0x89
mov r1,#0
dmb ish
str r1,[r0]
b #0x892450"""
code=bytes(k.asm(asm,0x892900)[0]);assert len(code)<0x100
a[0x892900:0x892a00]=code.ljust(0x100,b'\0')
assert not any(a[0x892a00:0x892c00])
a[0x892c00:0x893680]=bytes(0xa80)
with (p/'stream_draw.elf').open('rb') as f:
 for s in ELFFile(f).iter_sections():
  if s['sh_flags']&2 and s['sh_size']:
   x=s['sh_addr'];d=s.data();assert any(lo<=x<x+len(d)<=hi for lo,hi in [(0x892a00,0x892c00),(0x892c00,0x893680),(0x893800,0x893a00)])
   a[x:x+len(d)]=d
(r/'portrait-combined-app.bin').write_bytes(a)
# Only changed words, for virtual snapshot injection.
import numpy as np
w=np.flatnonzero(np.frombuffer(base,dtype='<u4')!=np.frombuffer(a,dtype='<u4'))*4
actions=[dict(at_ms=0,poke=dict(address=int(x),value=int.from_bytes(a[x:x+4],'little'))) for x in w]
(p/'actions.json').write_text(json.dumps(actions));print(len(w),hashlib.sha256(a).hexdigest())
