# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import struct,hashlib,json
from keystone import *
from capstone import *
base=Path('ram/exit.bin').read_bytes();assert hashlib.sha256(base).hexdigest()=='e3d725ce695ecb965546e657d556237e5459565400897f86ca895785224e195f'
b=bytearray(base);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);md=Cs(CS_ARCH_ARM,CS_MODE_ARM);writes=[]
G=0x89b000;T=0x89b040;V=0x89b080;STATE=0x89b1c0;ALIAS=0x89b200;META=0x89b300;DATA=0x89b440;STR=0x89b500;U=0x17d88bc;S=0x899500;C=0x896800;CTX=0x1b03dc4
P=0x7007;Q=0x7008;ROW=13
assert not any(base[0x89b000:0x89c000])
def p(*v):return struct.pack('<'+'I'*len(v),*v)
def q(a,n=1):return struct.unpack_from('<'+'I'*n,base,a)
def put(a,z):
 assert not any(a<e and a+len(z)>s for s,e in writes),(hex(a),len(z))
 b[a:a+len(z)]=z;writes.append((a,a+len(z)))
def w(a,*v):put(a,p(*v))
def la(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def code(a,s,limit=0):
 z=bytes(ks.asm(s,a)[0]);assert len(z)%4==0
 if limit:assert len(z)<=limit and not any(base[a:a+limit]),(hex(a),len(z),limit)
 put(a,z)
def br(a,d):code(a,f'b #{d}')
assert q(0x89aa68,2)==(0x7ffffffe,0) and not any(base[0x89aa70:0x89aa78])
assert q(0x89ad70,12)==(0xffffffff,)*12 and not any(base[0x89ada0:0x89add0])
w(0x89aa68,P,G);w(0x89aa70,0x7ffffffe,0)
aliases=[0x6ef,0x6f2,0x6f3,0x6f5,0x6f6]
assert all(x not in q(0x897700,29) for x in aliases)
# five new texts; native off alias preserved.
w(0x89ad70,0x35f,aliases[0],aliases[0],*([0]*9));put(0x89ada0,base[0x89ad70:0x89ada0])
w(G,0x8008d,Q,8,0,U,T,V,aliases[0])
w(T,*sum(([i,0] for i in range(5)),[]),0x7ffffffe,0)
for i,tag in enumerate([0x7ac]+aliases[1:]):w(V+48*i,0,tag,tag,*([0]*9))
# preserve old metadata and append new specific aliases.
put(ALIAS,base[0x897700:0x897774]+p(*aliases));put(META,base[0x89a000:0x89a0e8])
for i,txt in enumerate(['银盐颗粒','细柔','电影','粗粒','重度']):
 w(META+8*(29+i),0x10108,DATA+12*i);w(DATA+12*i,STR+0x20*i,0x00640064,0);put(STR+0x20*i,(txt+'\0').encode('utf-16le'))
for i in range(11):
 h=0x898000+i*0x100; ex=0x89b600+i*0x20
 assert q(h+0x60)==(0xe355001d,)
 code(h+0x44,la('r4',ALIAS));code(h+0x60,'cmp r5,#34')
 code(h+0xc0,f'b #{ex}')
 code(ex,f'{la("r5",G)};cmp r4,r5;beq #{h+0x44};b #{h+0xd0}',0x20)
 if i in (2,3,7):code(h+0x78,la('r2',META))
# value getter: reuse original register frame and return, restrict exact property & descriptor.
def get(a,fall,ret,parent):
 s=f'movw r5,#{Q};cmp r0,r5;bne other;{la("r5",G)};cmp r4,r5;beq found;'
 if parent:s+=f'{la("r5",U)};cmp r4,r5;bne #0x897cac;'
 else:s+='b #0x897d8c;'
 s+=f'found:{la("r4",STATE)};ldr r0,[r4];cmp r0,#4;movhi r0,#0;b #{ret};other:'
 s+=(f'b #{fall}' if parent else 'movw r5,#0x7002;b #0x897d18')
 code(a,s,0x80)
br(0x897c14,0x89b780);get(0x89b780,0x899600,0x897ca4,True)
br(0x897d14,0x89b800);get(0x89b800,0x897d18,0x897d84,False)
# existing commit branch: only native confirmed event 17/8d/25 reaches here.
br(0x89af58,0x89b880)
code(0x89b880,f'{la("r4",CTX)};ldr r5,[r4];{la("r3",G)};cmp r5,r3;bne #0x899680;ldr r0,[r4,#8];cmp r0,#4;bhi #0x899090;{la("r4",STATE)};str r0,[r4];dmb ish;b #0x899090',0x80)
# Native cancel path mirrors established LT switch.
br(0x89a9bc,0x89b900)
code(0x89b900,f'cmp r2,r3;beq #0x89a9c0;{la("r3",S)};cmp r2,r3;beq #0x89a9c0;{la("r3",G)};cmp r2,r3;b #0x89a9c0',0x80)
# Native parent availability, same parent U as shortcut, no extra root redirect.
br(0x897e1c,0x89b980)
code(0x89b980,f'movw r2,#{P};cmp r1,r2;beq #0x897e34;b #0x899700',0x40)
# Native selection getter/return routing; preserve flags/reg on fallback.
br(0x89a600,0x89ba00)
code(0x89ba00,f'''
push {{r0,r4,r5,lr}};mrs r5,apsr;
movw r4,#{Q};cmp r3,r4;bne fallback;
{la('r4',CTX)};ldr r4,[r4];{la('r0',G)};cmp r4,r0;beq leaf;
{la('r0',U)};cmp r4,r0;bne fallback;
msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};movw r0,#{P};bx lr;
leaf:msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};{la('r0',STATE)};ldr r0,[r0];cmp r0,#4;movhi r0,#0;bx lr;
fallback:msr apsr_nzcvq,r5;pop {{r0,r4,r5,lr}};b #0x899f00
''',0x100)
br(0x89a550,0x89bb00)
code(0x89bb00,f'movw r6,#{Q};cmp r7,r6;bne #0x899b80;{la("r6",U)};cmp ip,r6;mov r6,#0;movweq r6,#{P};b #0x89a574',0x80)
br(0x89af08,0x89bb80)
code(0x89bb80,f'movw r4,#{Q};cmp r3,r4;bne #0x899c00;{la("r4",CTX)};ldr r5,[r4];{la("r6",G)};cmp r5,r6;beq good;{la("r6",U)};cmp r5,r6;bne #0x89a8e0;ldr r5,[r4,#8];cmp r5,#{ROW};bne #0x89a8e0;good:mov r6,#5;b #0x89a890',0x80)
br(0x89a91c,0x89bc00)
code(0x89bc00,f'movw ip,#{Q};cmp r3,ip;bne #0x899c80;cmp r1,#0x8d;bne #0x89a990;{la("ip",U)};cmp r5,ip;bne #0x89a990;ldr r5,[r4,#8];cmp r5,#{ROW};bne #0x89a990;mov r0,#0x8d;b #0x89a98c',0x80)
# menu-only independent state. Parameters handled by separate link test.
# preserve existing LT flag, pointers, LUTs and all effects.
for a,n in [(0x851000,32768),(0x8993f0,16),(0x896800,0x240),(0x89a300,0x100),(0x899500,0x100),(0x89aa00,0x68),(0x89ab00,13*48)]:assert b[a:a+n]==base[a:a+n],hex(a)
Path('ram/menu-only.bin').write_bytes(b)
Path('menu-writes.json').write_text(json.dumps([[hex(a),hex(e)] for a,e in sorted(writes)],indent=2))
print('menu-only candidate',hashlib.sha256(b).hexdigest(),sum(base[i]!=b[i] for a,e in writes for i in range(a,e)))
