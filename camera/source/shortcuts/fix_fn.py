# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,json
base=Path('ram/base.bin').read_bytes();assert hashlib.sha256(base).hexdigest()=='b01f2726be9d5145f3091bce1c00c21436ae9aef3cfb928d78eb1bb8f9fb8cf0'
b=bytearray(base);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM);writes=[]
def ld(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def code(a,s,limit=None):
 z=bytes(k.asm(s,a)[0])
 if limit:assert len(z)<=limit and not any(base[a:a+limit]),(hex(a),len(z),limit)
 assert not any(a<e and a+len(z)>l for l,e in writes)
 b[a:a+len(z)]=z;writes.append((a,a+len(z)))
CTX=0x1b03dc4;FN=0x150ed04;FNPTR=0x859640;C=0x896800;F=0x8993f0;MODE=F+8;ACTIVE=F+12
assert struct.unpack_from('<8I',base,FN)==(0x30014,0x453,11,0,0,0x8595e4,0x85966c,0x14)
assert struct.unpack_from('<2I',base,FNPTR-4)==(6,0)
assert tuple(d.disasm(base[0x201ddd8:0x201dddc],0x201ddd8))[0].op_str=='#0x1022c38'
# 75F4 is IQ. User's actual code ED04D11RS confirms precise descriptor, depth1, mode1 and S right handler.
code(0x201ddd8,'bl #0x899280')
code(0x899280,f'''
push {{r0,r1,r2,r3,ip,lr}};mrs ip,apsr;
{ld('r2',CTX)};ldr r3,[r2];{ld('r1',FN)};cmp r3,r1;bne old;
ldr r3,[r2,#8];cmp r3,#11;bne old;
ldr r3,[r2,#0xb80];cmp r3,#1;bne old;
ldrb r3,[r2,#0xb84];cmp r3,#1;bne old;
{ld('r2',F)};ldr r3,[r2];cmp r3,#1;bne old;
{ld('r2',0x88e400)};ldr r3,[r2];cmp r3,#2;bne old;
{ld('r2',ACTIVE)};ldr r3,[r2];cmp r3,#0;bne old;
{ld('r2',CTX)};ldrb r3,[r2,#0xb84];{ld('r2',MODE)};str r3,[r2];mov r3,#1;str r3,[r2,#4];
{ld('r2',FNPTR)};{ld('r3',C)};str r3,[r2];dmb ish;
msr apsr_nzcvq,ip;pop {{r0,r1,r2,r3,ip,lr}};b #0x201f804;
old:msr apsr_nzcvq,ip;pop {{r0,r1,r2,r3,ip,lr}};b #0x1022c38
''',0x170)
# Native child entry: clear the FN transient pointer after consumption, preserve original IQ pointer clearing.
code(0x899934,'b #0x899940')
code(0x899940,f'''
{ld('r1',C)};cmp r3,r1;bne normal;{ld('r1',FNPTR)};ldr r0,[r1];cmp r0,r3;moveq r0,#0;streq r0,[r1];
normal:msr apsr_nzcvq,r2;b #0x899938
''',0x40)
# Only when outgoing property 7002, restore FN context mode and clear same active marker.
code(0x899d30,'bne #0x899d70')
code(0x899d70,f"{ld('r3',FN)};cmp r2,r3;beq #0x899d34;b #0x899d60",0x30)
# Return selected LT id (6) on FN menu just like accepted IQ path.
code(0x899f3c,'bne #0x899e00')
code(0x899e00,f"{ld('r0',FN)};cmp r4,r0;beq #0x899f40;b #0x899f50",0x40)
code(0x899f84,'bne #0x899e40')
code(0x899e40,f"{ld('r0',FN)};cmp r4,r0;beq #0x899f88;b #0x899fec",0x40)
# Verify exact accepted original right path (not P candidate), no persistent changes to either descriptor or table.
assert b[FN:FN+32]==base[FN:FN+32] and b[FNPTR:FNPTR+4]==bytes(4)
assert b[C:C+32]==base[C:C+32] and b[0x2035014:0x2035018]==base[0x2035014:0x2035018]
Path('ram/fix.bin').write_bytes(b)
Path('fix-writes.json').write_text(json.dumps([[hex(s),hex(e)] for s,e in writes]))
print('fixed',hashlib.sha256(b).hexdigest(), 'changed bytes from approved IQ:',sum(x!=y for x,y in zip(base,b)))
