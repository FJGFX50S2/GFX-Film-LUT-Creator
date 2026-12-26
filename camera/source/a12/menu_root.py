# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,json
A=Path('baseline-r2.bin').read_bytes();B=bytearray(A);K=Ks(KS_ARCH_ARM,KS_MODE_ARM);D=Cs(CS_ARCH_ARM,CS_MODE_ARM)
P,R,C,LC,CTX=0x17db92c,0x17dbaf4,0x896800,0x89a300,0x1b03dc4
L,M=0x89ab00,0x89ab80
def asm(addr,s):return bytes(K.asm(s,addr)[0])
def load(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def put(a,x):B[a:a+len(x)]=x
def w(a,x):put(a,struct.pack('<I',x))
def code(a,s,size):
 x=asm(a,s);assert len(x)<=size,(hex(a),len(x),size);put(a,x+bytes(size-len(x)))
def u(a):return struct.unpack_from('<I',A,a)[0]
assert not any(A[0x89ab00:0x89b000])
l0,m0=u(R+20),u(R+24)
assert u(l0+7*8)==0x7ffffffe
# Original seven entries are cloned exactly. Library remains hidden until valid SD index.
put(L,A[l0:l0+7*8]+struct.pack('<4I',0x7ffffffe,0,0x7ffffffe,0))
row=A[0x896100+26*48:0x896100+27*48]
put(M,A[m0:m0+7*48]+row+bytes([0xff])*48)
w(R+20,L);w(R+24,M);w(C+16,R)
# SQL-free volatile publication; old screen row stays terminated.
put(0x89028c,asm(0x89028c,load('r5',L+7*8)))
# Font resolution root title only, keep other contexts and original resource IDs unchanged.
for i in range(11):
 a=0x898000+i*0x100
 ins=list(D.disasm(A[a+0x40:a+0x44],a+0x40))[0];assert ins.mnemonic=='bne'
 fb=int(ins.op_str[1:],16);helper=a+0xd0
 assert not any(A[helper:a+0x100])
 put(a+0x40,asm(a+0x40,f'bne #{helper}'))
 code(helper,f'{load("r5",R)};cmp r4,r5;bne #{fb};b #{a+0x44}',0x30)
# Selected property handler changed only for the library parent.
put(0x897c40,asm(0x897c40,load('r5',R)))
# Root library availability, screen leak availability unchanged.
s=f'''push {{r2-r4,lr}};mrs r4,apsr;cmp r0,#9;bne old;
movw r2,#0x7001;cmp r1,r2;beq library;movw r2,#0x7003;cmp r1,r2;bne old;
{load("r3",P)};b check;library:{load("r3",R)};check:{load("r2",CTX)};ldr r2,[r2];cmp r2,r3;bne old;
msr apsr_nzcvq,r4;mov r0,#0;pop {{r2-r4,pc}};old:msr apsr_nzcvq,r4;pop {{r2-r4,lr}};b #0x216d50c'''
code(0x897e00,s,0x100)
# Native return marker: choose the relevant parent by outgoing property, keeping leak in screen.
s=f'''push {{r4-r8,lr}};mrs r8,apsr;{load("r4",0x89a700)};ldr r5,[r4];mov r6,#0;cmp r1,#0x17;bne call;
{load("ip",CTX)};ldr ip,[ip];movw r6,#0x7002;cmp r7,r6;bne leak;{load("r6",R)};cmp ip,r6;mov r6,#0;movweq r6,#0x7001;b call;
leak:movw r6,#0x7004;cmp r7,r6;mov r6,#0;bne call;{load("r6",P)};cmp ip,r6;mov r6,#0;movweq r6,#0x7003;
call:str r6,[r4];msr apsr_nzcvq,r8;bl #0x1f38d3c;str r5,[r4];pop {{r4-r8,pc}}'''
code(0x89a500,s,0x100)
s=f'''push {{r4-r7,lr}};mrs r7,apsr;cmp r1,#0x17;cmpeq r3,#9;bne old;{load("r4",CTX)};ldr r6,[r4];
{load("r4",0x89a700)};ldr r4,[r4];movw r5,#0x7001;cmp r4,r5;bne leak;{load("r5",R)};cmp r6,r5;beq own;b old;
leak:movw r5,#0x7003;cmp r4,r5;bne old;{load("r5",P)};cmp r6,r5;bne old;
own:mov r0,r4;msr apsr_nzcvq,r7;pop {{r4-r7,pc}};old:msr apsr_nzcvq,r7;pop {{r4-r7,lr}};b #0x2182a80'''
code(0x89a600,s,0x100)
# Cache reader parent context only; child validations retained exactly.
a=0x89ae00;put(0x89a85c,asm(0x89a85c,f'b #{a}'))
s=f'''cmp r6,#24;bne leak;{load("r5",R)};cmp r4,r5;bne #0x89a8e0;{load("r4",CTX)};ldr r4,[r4,#8];cmp r4,#7;beq #0x89a890;b #0x89a8e0;
leak:{load("r5",P)};cmp r4,r5;bne #0x89a8e0;{load("r4",CTX)};ldr r4,[r4,#8];cmp r6,#2;cmpeq r4,#25;beq #0x89a890;b #0x89a8e0'''
code(a,s,0x100)
# Refresh the actual root packet for library return, screen packet for leak return.
s=f'''push {{r0-r3,r4-r6,lr}};mrs r6,apsr;cmp r0,#0x17;bne forward;{load("r4",CTX)};ldr r5,[r4];movw ip,#0x7002;cmp r3,ip;bne leak;
cmp r1,#0x8f;cmpne r1,#0x62;bne forward;{load("ip",R)};cmp r5,ip;bne forward;ldr r5,[r4,#8];cmp r5,#7;bne forward;mov r0,#0x62;b refresh;
leak:movw ip,#0x7004;cmp r3,ip;bne forward;cmp r1,#0x8f;bne forward;{load("ip",P)};cmp r5,ip;bne forward;ldr r5,[r4,#8];cmp r5,#25;bne forward;mov r0,#0x8f;
refresh:bl #0x1022560;forward:msr apsr_nzcvq,r6;pop {{r0-r3,r4-r6,lr}};b #0x2158048'''
code(0x89a900,s,0x100)
# All color/optical assets and stock root rows unchanged.
for a,n in [(0x871000,0x8000),(0x851000,32768),(0x17edb1c,4*32768),(0x88f000,0x700),(l0,64),(m0,7*48)]:assert B[a:a+n]==A[a:a+n]
Path('menu-root/candidate.bin').write_bytes(B)
m=dict(base_sha=hashlib.sha256(A).hexdigest(),candidate_sha=hashlib.sha256(B).hexdigest(),root=hex(R),child=hex(C),row=7,list=hex(L),metadata=hex(M),source='only menu resource/parent publication and private context')
print(m);Path('menu-root/manifest.json').write_text(json.dumps(m,indent=2))
