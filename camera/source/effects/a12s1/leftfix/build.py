# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from keystone import *
import struct,hashlib
b=Path('menu-root/candidate.bin').read_bytes();k=Ks(KS_ARCH_ARM,KS_MODE_ARM);p=[]
def asm(a,s):return bytes(k.asm(s,a)[0])
def add(a,z):p.extend(f'{a+i:#x}:{v:#x}' for i,v in zip(range(0,len(z),4),struct.unpack('<'+'I'*(len(z)//4),z)))
# Virtual candidate only: two left-return call sites, same original notification.
# Only color-library child descriptor; stock menus and leak unchanged.
at=0x89a9a0
s='''push {r2,r3,ip,lr};mrs ip,apsr;movw r2,#0x3dc4;movt r2,#0x1b0;ldr r2,[r2];movw r3,#0x6800;movt r3,#0x89;cmp r2,r3;moveq r1,#0x22;msr apsr_nzcvq,ip;pop {r2,r3,ip,lr};b #0x2134148'''
z=asm(at,s);assert not any(b[at:at+len(z)]);add(at,z)
for a in (0x201c47c,0x201c494):
 assert b[a:a+4]==asm(a,'bl #0x2134148');add(a,asm(a,f'bl #{at}'))
Path('leftfix-pokes.txt').write_text(','.join(p))
print('virtual patch',len(z),2*4)
c=bytearray(b)
for a,v in [tuple(int(x,0) for x in pair.split(':')) for pair in p]:
 struct.pack_into('<I',c,a,v)
Path('leftfix-target.bin').write_bytes(c)
print(hashlib.sha256(c).hexdigest())
