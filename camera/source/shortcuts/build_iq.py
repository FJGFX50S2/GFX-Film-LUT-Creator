# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,json,sys
base=Path('ram/base-u.bin').read_bytes();assert hashlib.sha256(base).hexdigest()=='3034be74c04a579a6fa2676c041a30e1de7032e8ab27b237d33119927c4828a5'
b=bytearray(base);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM);writes=[]
C=0x896800;U=0x17d88bc;S=0x899500;F=0x8993f0;PEND=F+4;MODE=F+8;ACTIVE=F+12;CTX=0x1b03dc4;FILM=0x15375f4;PTR=0x85b230
def load(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def put(a,z):
 assert not any(a<e and a+len(z)>s for s,e in writes),(hex(a),len(z))
 b[a:a+len(z)]=z;writes.append((a,a+len(z)))
def w(a,v):put(a,struct.pack('<I',v))
def code(a,s,limit=None):
 z=bytes(k.asm(s,a)[0]);assert len(z)%4==0
 if limit:
  assert len(z)<=limit and not any(base[a:a+limit]),(hex(a),len(z),limit)
 put(a,z)
# Keep established color library descriptor, channel, item list, metadata and alias IDs byte-identical at boot.
# Only change its parent pointer while a shortcut session is active, restore on either native exit.
def activate(a,breg,creg):
 return f'''
 {load(breg,MODE)};str {creg},[{breg}];mov {creg},#1;str {creg},[{breg},#4];
 
 {load(breg,PTR)};{load(creg,C)};str {creg},[{breg}];dmb ish
 '''
# Original native caller identity distinguishes cancellation and confirmation (same event 17/25).
# Simulator measured L=201c07c, BACK=2027a2c, OK/center=202398c.
# Real-camera prior shortcodes map left=20333cc and center=203da4c.
# Unknown 17/25 callers remain native rather than guessed. 17/22 remains an explicit cancellation.
code(0x2134148,'b #0x899740')
ranges_cancel=[(0x201beac,0x201c4cc),(0x20274a8,0x2027d7c),(0x2032f38,0x2033540)]
ranges_confirm=[(0x2021e74,0x2024540),(0x203a9f4,0x203daa8)]
codelines=[]
for i,(lo,hi) in enumerate(ranges_cancel+ranges_confirm):
 codelines.append(f"{load('r3',lo)};cmp r2,r3;blo next{i};{load('r3',hi)};cmp r2,r3;movlo r4,#{1 if i<len(ranges_cancel) else 2};bxlo lr;next{i}:")
code(0x8990c0,';'.join(codelines)+';mov r4,#0;bx lr',0x140)
code(0x899740,f'''
push {{r2,r3,r4,ip,lr}};mrs ip,apsr;
cmp r0,#0x17;bne old;
mov r4,#0;cmp r1,#0x22;moveq r4,#1;beq classify;
cmp r1,#0x25;bne old;mov r2,lr;bl #0x8990c0;
classify:
{load('r2',CTX)};ldr r3,[r2];{load('r2',C)};cmp r3,r2;bne film;
{load('r2',ACTIVE)};ldr r3,[r2];cmp r3,#1;bne old;cmp r4,#2;movne r1,#0x22;b old;
film:cmp r4,#0;beq old;{load('r2',FILM)};cmp r3,r2;bne old;
{load('r2',CTX)};ldr r3,[r2,#8];cmp r3,#11;bne old;
ldr r3,[r2,#0xb80];cmp r3,#1;blo old;cmp r3,#8;bhi old;
add r3,r3,#0x2e0;add r3,r3,#1;ldr r3,[r2,r3,lsl #2];{load('r2',0x153885c)};cmp r3,r2;bne old;
{load('r2',F)};ldr r3,[r2];cmp r3,#1;bne old;
{load('r2',0x88e400)};ldr r3,[r2];cmp r3,#2;bne old;
{load('r2',ACTIVE)};ldr r3,[r2];cmp r3,#0;bne old;
cmp r4,#1;beq open;cmp r4,#2;moveq r0,#2;b old;
open:{load('r2',CTX)};ldrb r3,[r2,#0xb84];{activate(0,'r2','r3')};mov r0,#0x16;mov r1,#0x25;
old:msr apsr_nzcvq,ip;pop {{r2,r3,r4,ip,lr}};push {{r4,r5,r6,fp,lr}};b #0x213414c
''',0x1c0)
# Append switch ONLY to user setting page 2 after row11. Row11 scanner still publishes original C.
assert struct.unpack_from('<2I',base,0x89aa60)==(0x7ffffffe,0)
assert not any(base[0x89aa68:0x89aa70])
w(0x89aa60,0x7005);w(0x89aa64,S);w(0x89aa68,0x7ffffffe);w(0x89aa6c,0)
row=bytearray(base[0x89ad10:0x89ad40]);struct.pack_into('<3I',row,0,0x35f,0x6ee,0x6ee)
put(0x89ad40,row);put(0x89ad70,base[0x89ad40:0x89ad70])
for i,v in enumerate((0x8008d,0x7006,8,0,U,0x89a340,0x89a380,0x6ee)):w(S+i*4,v)
w(0x897770,0x6ee);w(0x89a0e0,0x10108);w(0x89a0e4,S+0xc0)
w(S+0xc0,S+0xe0);w(S+0xc4,0x00640064);w(S+0xc8,0)
put(S+0xe0,('LT快捷入口\0').encode('utf-16le'))
# Preserve existing alias wrappers and all U-only branches, add toggle descriptor.
for i in range(11):
 a=0x898000+i*0x100
 assert not any(base[a+0xb0:a+0xd0])
 code(a+0x40,f'bne #{a+0xb0}')
 code(a+0x60,'cmp r5,#29')
 code(a+0xb0,f"{load('r5',S)};cmp r4,r5;beq #{a+0x44};b #{a+0xd0}",0x20)
# Switch getter, private menu dispatch.
code(0x897c14,'b #0x899600')
code(0x899600,f'''
movw r5,#0x7006;cmp r0,r5;bne other;
{load('r5',S)};cmp r4,r5;beq found;{load('r5',U)};cmp r4,r5;bne #0x897cac;
found:{load('r4',F)};ldr r0,[r4];b #0x897ca4;
other:movw r5,#0x7002;b #0x897c18
''',0x80)
code(0x89af58,'b #0x899680')
code(0x899680,f'''
{load('r4',CTX)};ldr r5,[r4];{load('r3',S)};cmp r5,r3;bne original;
ldr r0,[r4,#8];cmp r0,#1;bhi #0x899090;
{load('r4',F)};str r0,[r4];dmb ish;b #0x899090;
original:b #0x89af60
''',0x80)
code(0x897e1c,'b #0x899700')
code(0x899700,'movw r2,#0x7005;cmp r1,r2;beq #0x897e34;movw r2,#0x7003;b #0x897e20',0x40)
# Same original library C cancels on left; switch cancels too.
code(0x89a9bc,'b #0x899440')
code(0x899440,f'cmp r2,r3;beq #0x89a9c0;{load("r3",S)};cmp r2,r3;b #0x89a9c0',0x40)
# Return selection mapping: preserve original U helpers outside new scoped behavior.
code(0x89a600,'b #0x899f00')
code(0x899f00,f'''
push {{r0,r4,r5,lr}};mrs r5,apsr;
cmp r1,#0x17;bne regular;
{load('r4',ACTIVE)};ldr r4,[r4];cmp r4,#1;bne regular;
{load('r4',CTX)};ldr r4,[r4];{load('r0',FILM)};cmp r4,r0;bne resetarg;
msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};mov r0,#6;bx lr;
resetarg:ldr r0,[sp];
regular:movw r4,#0x7006;cmp r3,r4;beq toggle;movw r4,#0x7002;cmp r3,r4;bne old;
{load('r4',CTX)};ldr r4,[r4];{load('r0',FILM)};cmp r4,r0;bne old;
msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};mov r0,#6;bx lr;
toggle:{load('r4',CTX)};ldr r4,[r4];{load('r0',S)};cmp r4,r0;beq toggleval;{load('r0',U)};cmp r4,r0;bne old;
msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};movw r0,#0x7005;bx lr;
toggleval:msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};{load('r0',F)};ldr r0,[r0];bx lr;
old:msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};push {{r4,r5,r6,r7,lr}};b #0x89a604
''',0x100)
# Native enter: reset transient pointer only if actual active shortcut, preserve direct library route.
code(0x1f39290,'b #0x899900')
code(0x899900,f'''
str r3,[ip];push {{r0,r1,r2,lr}};mrs r2,apsr;
{load('r1',C)};cmp r3,r1;bne old;{load('r1',PTR)};ldr r0,[r1];cmp r0,r3;moveq r0,#0;streq r0,[r1];
old:msr apsr_nzcvq,r2;pop {{r0,r1,r2,lr}};b #0x1f39294
''',0x80)
code(0x1f3921c,'b #0x899d00')
code(0x899d00,f'''
mov r4,r0;push {{r0,r1,r2,r3,ip,lr}};mrs ip,apsr;
movw r1,#0x7002;cmp r7,r1;bne normal;
{load('r1',CTX)};ldr r2,[r1];{load('r3',FILM)};cmp r2,r3;bne normal;
{load('r1',MODE)};ldr r2,[r1,#4];cmp r2,#1;bne normal;
ldr r2,[r1];mov r3,#0;str r3,[r1,#4];

{load('r3',CTX)};strb r2,[r3,#0xb84];
normal:msr apsr_nzcvq,ip;pop {{r0,r1,r2,r3,ip,lr}};b #0x1f39220
''',0x100)
# Scoped toggle parent refresh on U (never take root control).
code(0x89a550,'b #0x899b80')
code(0x899b80,f'''
movw r6,#0x7006;cmp r7,r6;bne old;{load('r6',U)};cmp ip,r6;mov r6,#0;movweq r6,#0x7005;b #0x89a574;
old:movw r6,#0x7004;b #0x89a554
''',0x80)
code(0x89af08,'b #0x899c00')
code(0x899c00,f'''
movw r4,#0x7006;cmp r3,r4;bne old;
{load('r4',CTX)};ldr r5,[r4];{load('r6',S)};cmp r5,r6;beq good;
{load('r6',U)};cmp r5,r6;bne #0x89a8e0;ldr r5,[r4,#8];cmp r5,#12;bne #0x89a8e0;
good:mov r6,#2;b #0x89a890;
old:movw r4,#0x7002;b #0x89af0c
''',0x80)
code(0x89a91c,'b #0x899c80')
code(0x899c80,f'''
movw ip,#0x7006;cmp r3,ip;bne old;cmp r1,#0x8d;bne #0x89a990;
{load('ip',U)};cmp r5,ip;bne #0x89a990;ldr r5,[r4,#8];cmp r5,#12;bne #0x89a990;
mov r0,#0x8d;b #0x89a98c;
old:movw ip,#0x7002;b #0x89a920
''',0x80)
# Explicit invariants
assert b[C:C+32]==base[C:C+32]
for lo,hi in [(0x850000,0x859000),(0x870000,0x879000),(0x88e000,0x890000),(0x890000,0x8902e4),(0x896800,0x896a00),(0x896a00,0x896eb0),(0x89aa00,0x89aa60),(0x89ab00,0x89ad40),(0x17d88bc,0x17d88dc),(0x17db92c,0x17db94c),(0x89a300,0x89a400),(0x17edb1c,0x180db1c)]:
 assert b[lo:hi]==base[lo:hi],(hex(lo),hex(hi))
for a in (F,PEND,MODE,ACTIVE,PTR):assert b[a:a+4]==bytes(4)
Path('ram/u-v7.bin').write_bytes(b)
Path('u-v7-writes.json').write_text(json.dumps([[hex(x),hex(y)] for x,y in sorted(writes)]))
print('candidate',hashlib.sha256(b).hexdigest(),'writes',len(writes),'changed bytes',sum(x!=y for x,y in zip(base,b)))
