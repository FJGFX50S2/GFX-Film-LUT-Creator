# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import struct,json,hashlib
from keystone import *
a=Path('ram/menu-only.bin').read_bytes();b=bytearray(a);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
fits=json.load(open('../grain-reuse/native-fit-results.json'));STATE=0x89b1c0;TABLE=0x89bf00;WRAP=0x89bc80;TRAMP=0x89bea0
assert not any(a[WRAP:0x89c000])
def la(r,n):return f'movw {r},#{n&65535};movt {r},#{n>>16}'
def enc(addr,s,limit):
 z=bytes(ks.asm(s,addr)[0]);assert len(z)<=limit and not any(a[addr:addr+limit]);b[addr:addr+len(z)]=z;return len(z)
table=b''
for m in range(1,5):
 p=fits[str(m)];k=(128,0,0) if m==1 else (48,28,12)
 table+=bytes([1,p['small'],p['small'],p['large'],p['large'],*k,*p['knots']])+struct.pack('<10h',*[v for c in p['coefficients'] for v in c])
assert len(table)==128;b[TABLE:TABLE+128]=table
# original builder returns through wrapper; only override output fields under confirmed mode and original eligible context.
z=enc(WRAP,f'''
push {{r0,r1,r2,ip,lr}}
mrs ip,apsr
push {{r4,ip}}
{la('r2',STATE)}
ldr r2,[r2];cmp r2,#1;blo direct;cmp r2,#4;bhi direct
ldrb r2,[r0,#0x5a];cmp r2,#16;bhs direct
ldrb r2,[r0,#0x86];cmp r2,#1;beq preflag;cmp r2,#2;bne direct;b active
preflag:ldrb r2,[r0,#0x142];cmp r2,#0;bne direct
active:pop {{r4,ip}};msr apsr_nzcvq,ip;pop {{r0,r1,r2,ip,lr}}
push {{r0,r1,r2,lr}}
bl #{TRAMP}
push {{r0,r1,r2,r3,ip,lr}}
mrs ip,apsr
push {{r4,ip}}
{la('r0',STATE)}
ldr r0,[r0];cmp r0,#1;blo done;cmp r0,#4;bhi done
ldr r1,[sp,#32];ldr r4,[sp,#36]
ldrb r2,[r1,#0x5a];cmp r2,#16;bhs done
ldrb r2,[r1,#0x86];cmp r2,#1;beq flag
cmp r2,#2;bne done;b eligible
flag:ldrb r2,[r1,#0x142];cmp r2,#0;bne done
eligible:
sub r0,r0,#1;{la('r1',TABLE)};add r1,r1,r0,lsl #5
movw r2,#0x1bb;add r2,r4,r2;mov r3,#5
amp:ldrb r0,[r1],#1;strb r0,[r2],#1;subs r3,r3,#1;bne amp
movw r2,#0x1f4;add r2,r4,r2;mov r3,#3
kernel:ldrb r0,[r1],#1;strb r0,[r2],#1;subs r3,r3,#1;bne kernel
movw r2,#0x1c1;add r2,r4,r2;movw ip,#0x1da;add ip,r4,ip;mov r3,#4
knots:ldrb r0,[r1],#1;strb r0,[r2],#1;strb r0,[ip],#1;subs r3,r3,#1;bne knots
movw r2,#0x1c6;add r2,r4,r2;movw ip,#0x1de;add ip,r4,ip;mov r3,#10
coeff:ldrh r0,[r1],#2;strh r0,[r2],#2;strh r0,[ip],#2;subs r3,r3,#1;bne coeff
done:pop {{r4,ip}};msr apsr_nzcvq,ip;pop {{r0,r1,r2,r3,ip,lr}};add sp,sp,#12;pop {{pc}}
direct:pop {{r4,ip}};msr apsr_nzcvq,ip;pop {{r0,r1,r2,ip,lr}};b #{TRAMP}
''',0x200)
# replay original first instruction, with original frame and LR to wrapper.
orig=0x2199c54;assert a[orig:orig+4]==bytes.fromhex('f04f2de9')
b[TRAMP:TRAMP+4]=a[orig:orig+4];b[TRAMP+4:TRAMP+8]=bytes(ks.asm(f'b #{orig+4}',TRAMP+4)[0])
b[orig:orig+4]=bytes(ks.asm(f'b #{WRAP}',orig)[0])
Path('ram/menu-linked.bin').write_bytes(b)
print('linked candidate',hashlib.sha256(b).hexdigest(),'wrapper',z,'table',len(table))
