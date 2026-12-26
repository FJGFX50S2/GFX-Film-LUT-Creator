# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from elftools.elf.elffile import ELFFile
import hashlib,struct,json
A=Path('A09-date-bm.bin').read_bytes();B=bytearray(A);S=Path('stock-app.bin').read_bytes();O=Path('old-f3-leak-bm.bin').read_bytes();k=Ks(KS_ARCH_ARM,KS_MODE_ARM);ed=[]
assert hashlib.sha256(A).hexdigest()=='f3bd95c309f0eec6c7dd894481da079bb2244461aaa2e2173e48edb178dcf275'
def put(a,x,label):
 x=bytes(x);B[a:a+len(x)]=x;ed.append([hex(a),len(x),label])
def asm(a,s,label,limit=0x100):
 x=bytes(k.asm(s,a)[0]);assert len(x)<=limit,(label,len(x));put(a,x,label)
def free(a,n):assert not any(A[a:a+n]) and not any(S[a:a+n]),hex(a)
# Old 14-geometry verified capture descriptor/lock/cache guard, no old UI or LUT code.
free(0x893f60,0x6c8);put(0x893f60,O[0x893f60:0x894628],'2.0.11 all-frame guarded JPEG path and 14 geometry rows')
# New optical red-only engine compiled to former unused FC window. A08 and original stock are zero in entire range.
free(0x870000,0x9000)
with open('redfast/fast.elf','rb') as f:
 for sec in ELFFile(f).iter_sections():
  if sec['sh_flags']&2 and sec['sh_size']:
   a=sec['sh_addr'];x=sec.data();assert 0x871000<=a<a+len(x)<=0x879000;put(a,x,'new private red optical '+sec.name)
asm(0x894114,'bl #0x871040','all-frame cache plan in new region')
asm(0x8941d8,'bl #0x871020','all-frame optical renderer bridge')
# Re-locate old pre-gate and combined border/date hook. A07 SD scanner owns old 0x88ee00/0x88ef00; do not touch it.
# OFF is actual A06 menu state at 89a400, ON=1 only. When border/date active on L4:3, separate leak is suppressed and called inside admitted buffer.
asm(0x870000,'''push {r0-r3,ip,lr};movw ip,#0xa400;movt ip,#0x89;ldr r2,[ip];cmp r2,#1;bne after;
ldr ip,[fp];movw r0,#0xc82c;movt r0,#0x230;cmp ip,r0;bne after;
ldr r0,[r4];tst r0,#3;bne after;cmp r0,#0x4300000;blo after;movw ip,#0x8000;movt ip,#0x3fff;cmp r0,ip;bhi after;
add r1,r0,#0x128;cmp r8,r1;bne after;
movw ip,#0x5000;movt ip,#0x89;ldr r0,[ip];tst r0,#3;beq separate;
ldr r0,[r8,#0x20];movw ip,#0x4080;cmp r0,ip;bne separate;
ldr r0,[r8,#0x24];movw ip,#0x1830;cmp r0,ip;beq after;
separate:ldr r0,[r4];mov r1,r8;mov r2,#2;bl #0x893f60;
after:pop {r0-r3,ip,lr};push {r0-r3,ip,lr};b #0x892098''','pre-encoder leak gate, old menu state replaced with A06 state')
asm(0x892094,'b #0x870000','pre-encoder entry')
asm(0x870100,'''movw ip,#0xa400;movt ip,#0x89;ldr r5,[ip];cmp r5,#1;bne after;
mov r5,#2;mov r6,#0;sub sp,sp,#0x18;str r5,[sp];str r6,[sp,#4];
ldr r4,[sp,#0x48];movw ip,#0x500c;movt ip,#0x89;ldr r5,[ip];add r5,r5,#1;str r5,[ip];
movw r6,#0x33c8;add r6,r4,r6;mov ip,#0x13;movw r0,#0x193;movt r0,#0x100;
loop:ldrb r1,[r6],#1;eor r5,r5,r1;mul r5,r5,r0;subs ip,ip,#1;bne loop;
str r5,[sp,#8];and r5,r7,#1;str r5,[sp,#0xc];movw r5,#0x333c;ldrb r5,[r4,r5];str r5,[sp,#0x10];
mov r0,#0x20000000;movw r1,#0x2040;movw r2,#0x1830;movw r3,#0x1030;bl #0x871020;add sp,sp,#0x18;
after:b #0x892900''','combined leak inside border then date/border rendering')
asm(0x892648,'b #0x870100','combined buffer guard route')
# A06 screen settings leak availability and commit guard: pure RAW and other invalid raw selector grey,
# no mode/size/quality limitations for all fourteen JPEG geometries.
free(0x870200,0x100)
asm(0x870200,'''push {r2,r3,r4,lr};mrs r4,apsr;cmp r0,#9;bne normal;movw r2,#0x7003;cmp r1,r2;bne normal;
movw r2,#0x3dc4;movt r2,#0x1b0;ldr r2,[r2];movw r3,#0xb92c;movt r3,#0x17d;cmp r2,r3;bne normal;
movw r2,#0x3f79;movt r2,#0x1c9;ldrb r2,[r2];tst r2,#0xfd;beq normal;
msr apsr_nzcvq,r4;mov r0,#2;pop {r2,r3,r4,pc};
normal:msr apsr_nzcvq,r4;pop {r2,r3,r4,lr};b #0x897e00''','leak pure RAW gray state')
asm(0x893704,'b #0x870200','chain stock border availability to leak check then A07')
# A07 leak event resumes after actual private SD library selection path; route exact old menu row 0/1 only.
free(0x870300,0x80)
asm(0x870300,'''movw r3,#0x3f79;movt r3,#0x1c9;ldrb r3,[r3];tst r3,#0xfd;bne #0x899090;
ldr r0,[r4,#8];cmp r0,#2;bhs #0x899090;movw r4,#0xa400;movt r4,#0x89;str r0,[r4];b #0x89908c''','leak UI commit gate; no pure RAW state mutation')
asm(0x899074,'b #0x870300','only leak menu branch')
for lo,hi in [(0x88c000,0x88e000),(0x88e000,0x891000),(0x851000,0x859000),(0x17edb1c,0x180db1c),(0x895000,0x895014),(0x2157a30,0x2157a3c),(0x215a348,0x215a354),(0x2165ccc,0x2165cd8),(0x216d50c,0x216d518)]:assert B[lo:hi]==A[lo:hi]
# No old FC, crop or flash hook enabled, new engine occupies only unused range of removed FC.
Path('A09-effects.bin').write_bytes(B);m={'base_sha':hashlib.sha256(A).hexdigest(),'candidate_sha':hashlib.sha256(B).hexdigest(),'changes':ed,'leak':'private red optical, six morphologies, response knots + energy interpolation; 83% hit','border_and_date':True,'blackmist':'old -4 clarity','FC_removed':True,'state_default_off':True}
Path('A09-effect-manifest.json').write_text(json.dumps(m,indent=2));print(m)
