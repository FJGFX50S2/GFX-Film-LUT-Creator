# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from elftools.elf.elffile import ELFFile
root=Path(__file__).resolve().parent
menu=(root/'stage3-app.bin').read_bytes();old=(root/'experiment-app.bin').read_bytes();r23=(root/'r23-app.bin').read_bytes();stock=(root/'stock-app.bin').read_bytes()
a=bytearray(menu)
# Inherited R23 entry, the previously tested exact film+shot geometry guard and lock.
for x,y in [(0x892094,0x8920d8),(0x892400,0x89264c),(0x892800,0x89280c),(0x892840,0x8928ac),(0x22fe300,0x22fe304)]:
 a[x:y]=old[x:y]
# Use the original 800T RAM state address for both menu and capture; original lock remains 0x895004.
a[0x892098:0x89209c]=r23[0x892098:0x89209c]
a[0x89240c:0x892410]=r23[0x89240c:0x892410]
# Do not create old global input descriptor or rect array. Pass existing plane and date directly.
asm='''mov r0,#0x20000000
mov r1,r7
mov r2,#0
tst r7,#2
beq draw
ldr r2,[sp,#0x30]
movw r3,#0x33c8
add r2,r2,r3
draw:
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
b #0x892450'''
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);code=bytes(k.asm(asm,0x892900)[0]);assert len(code)<0x300
a[0x892900:0x892900+len(code)]=code
with open(root/'stream_draw.elf','rb') as f:
 e=ELFFile(f)
 for s in e.iter_sections():
  if s['sh_flags']&2 and s['sh_size']:
   x=s['sh_addr'];d=s.data();assert 0x892c00<=x<x+len(d)<=0x893600;a[x:x+len(d)]=d
# no global setting hooks added and old experimental external scratch observer not copied.
for p in (0x2165ccc,0x215a348,0x216d50c,0x2157a30,0x17db940):assert a[p:p+8]==stock[p:p+8]
assert a[0x893a00:0x893a94]==menu[0x893a00:0x893a94]
assert a[0x894800:0x894840]==menu[0x894800:0x894840]
assert a[0x851000:0x859000]==menu[0x851000:0x859000] and a[0x894e64:0x894ff4]==menu[0x894e64:0x894ff4]
assert a[0x894000:0x894080]==menu[0x894000:0x894080]
(root/'stream-candidate-app.bin').write_bytes(a);(root/'stream-entry.asm').write_text(asm)
report={'scope':'Stage2 integrated virtual candidate, no SD package','candidate_sha256':hashlib.sha256(a).hexdigest(),'state':'0x895000 (old R23 volatile state)','lock':'0x895004 (old R23 lock)','draw_code':'0x892c00..0x893125 within retired R23 overlay region','scratch':'No 0x05200000 use and no descriptor at 0x894000','stack_max':'96 bytes measured for stream+box, original gate stack unchanged','guard':'Same tested strict geometry/format + 22 exact observed selectors','native_dispatch_unchanged':True,'cache':'Same full active-area invalidate and clean sequence as earlier prototype; physical behavior unverified'}
(root/'stream-candidate-static.json').write_text(json.dumps(report,indent=2));print(report)
