from pathlib import Path
import struct,random,hashlib,json
from keystone import *
from capstone import *
root=Path(__file__).parent
orig=Path('../restored-ra.bin').read_bytes();B=bytearray(orig)
k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
d=Cs(CS_ARCH_ARM,CS_MODE_ARM)
patches=[]
P,L,M,C,CL,CM,IX,RT,DT,T,ST=0x17db92c,0x896000,0x896100,0x896800,0x896840,0x896a00,0x897000,0x897340,0x897480,0x8975b0,0x8975c0
FP=0x8975d0
def poke(a,b,label='data'):
 b=bytes(b);B[a:a+len(b)]=b;patches.append({'addr':hex(a),'bytes':len(b),'label':label})
def w(a,v,label='word'):poke(a,struct.pack('<I',v),label)
def asm(a,s,label='arm'):
 b=bytes(k.asm(s,a)[0]);poke(a,b,label);return len(b)
def rd(a,n):return struct.unpack_from('<'+'I'*n,orig,a)
def load(reg,val):return f'movw {reg},#{val&65535};movt {reg},#{val>>16}'
def jump(addr):return f'ldr pc,[pc,#-4];.word {addr}'
assert not any(B[0x896000:0x89b000]);assert rd(P+20,2)==(0x17db37c,0x17db44c)
# Keep stock 25 entries, add one independent parent row at end. No old R23 effects.
L0,M0=rd(P+20,2);assert rd(L0+25*8,2)==(0x7ffffffe,0)
poke(L,orig[L0:L0+25*8]+struct.pack('<4I',0x7001,C,0x7ffffffe,0),'stock screen parent + one row')
row=bytearray(struct.pack('<12I',0x35f,0x4ad,0x2000,*([0]*9)))
poke(M,orig[M0:M0+25*48]+row,'parent titles + custom title')
w(P+20,L);w(P+24,M)
desc=bytearray(struct.pack('<8I',0x8008f,0x7002,8,0,P,CL,CM,0x4ad))
poke(C,desc,'isolated child descriptor')
poke(CL,b''.join(struct.pack('<II',i,0) for i in range(24))+struct.pack('<II',0x7ffffffe,0),'24 item list')
meta=bytearray(24*48)
ids=list(range(0x2001,0x2019))
for i,tid in enumerate(ids):struct.pack_into('<II',meta,i*48+4,tid,tid)
poke(CM,meta,'private item metadata')
rng=random.Random(20261224);fingerprints=rng.sample(range(0x1000000),24)
names=[f'F-{v:06X}' for v in fingerprints]
for i,name in enumerate(names):
 poke(IX+i*32,name.encode('utf-16le')+b'\0\0'+bytes(32-len(name)*2-2),'test-only label')
poke(T,'自定义色彩库'.encode('utf-16le')+b'\0\0')
for i,tid in enumerate([0x2000]+ids):
 addr=T if i==0 else IX+(i-1)*32
 poke(RT+(tid-0x2000)*8,struct.pack('<HBBI',264,1,0,DT+i*12),'private resource')
 poke(DT+i*12,struct.pack('<3I',addr,0x640064,0))
w(ST,0,'initial selected index');w(ST+4,fingerprints[0],'initial selected fingerprint')
poke(FP,struct.pack('<24I',*fingerprints),'test fingerprints, not LUT data')
# Native original string functions. Scoped only to these two menu descriptors, all stock IDs and contexts flow through original displaced instructions.
# Original instructions verified against shipped A02; these functions correspond to the R23 native-resource hooks.
handlers={
 0x3ba7f64:'mov r0,#1;bx lr',
 0x3ba818c:'movw r0,#264;bx lr',
 0x3ba81f8:'{table};add r0,r2,r3,lsl #3;bx lr',
 0x3ba8228:'{table};add r2,r2,r3,lsl #3;ldr r2,[r2,#4];ldr r0,[r2];bx lr',
 0x3ba82ac:'mov r0,#0;bx lr',
 0x3ba8320:'mov r0,#100;strh r0,[r2];strh r0,[r3];bx lr',
 0x3ba811c:'mov r0,#1;bx lr',
 0x3ba3658:'{table};add r2,r2,r3,lsl #3;ldr r2,[r2,#4];ldr r0,[r2];bx lr',
 0x3ba35d4:'mov r0,#1;bx lr',
 0x3ba287c:'cmp r1,#0;movne r3,#1;strbne r3,[r1];cmp r2,#0;movne r3,#0x30;strhne r3,[r2];mov r0,#1;bx lr',
 0x3ba7ed8:'mov r0,#0x30;bx lr',
}
scope=f'{load("r4",0x1b03dc4)};ldr r4,[r4];{load("r5",P)};cmp r4,r5;beq own;{load("r5",C)};cmp r4,r5;bne fallback;own:'
for i,(pos,handler) in enumerate(handlers.items()):
 a=0x898000+i*0x100
 # Original instructions are non-PC-dependent, so replay exact words before resuming the native function.
 dis=list(d.disasm(orig[pos:pos+8],pos));assert len(dis)==2 and not any('pc' in x.op_str or x.mnemonic.startswith('b') for x in dis)
 s=f'push {{r4-r6,lr}};mrs r6,apsr;sub r4,r0,#0x2000;cmp r4,#24;bhi fallback;{scope};msr apsr_nzcvq,r6;pop {{r4-r6,lr}};sub r3,r0,#0x2000;'+handler.format(table=load('r2',RT))+';fallback:;msr apsr_nzcvq,r6;pop {r4-r6,lr};'
 s+=';'.join(f'.word {x}' for x in rd(pos,2))+';'+jump(pos+8)
 # metrics handler takes original r3 pointer; don't destroy r3 for handlers not using table.
 s=s.replace('sub r3,r0,#0x2000;mov r0,#0x64;','mov r0,#0x64;').replace('sub r3,r0,#0x2000;mov r0,#100;','mov r0,#100;')
 assert asm(a,s,'scoped text')<=0x100
 poke(pos,struct.pack('<II',0xe51ff004,a),'native text entry jump')
# Native getter; all unrelated contexts go to original getter, not R23 wrapper.
for pos,childonly,a in [(0x1f356d8,False,0x897c00),(0x2183220,True,0x897d00)]:
 s=f'push {{r4-r6,lr}};mrs r6,apsr;movw r4,#0x7002;cmp r0,r4;bne old;{load("r4",0x1b03dc4)};ldr r4,[r4];{load("r5",C)};cmp r4,r5;beq own;'
 if not childonly:s+=f'{load("r5",P)};cmp r4,r5;beq own;'
 s+=f'b old;own:;{load("r4",ST)};ldr r0,[r4];cmp r0,#24;movhs r0,#0;msr apsr_nzcvq,r6;pop {{r4-r6,pc}};old:;msr apsr_nzcvq,r6;pop {{r4-r6,lr}};b #0x2165ccc'
 assert asm(a,s)<0x100;asm(pos,f'bl #{a}')
avail=f'push {{r2-r4,lr}};mrs r4,apsr;cmp r0,#9;bne old;movw r2,#0x7001;cmp r1,r2;bne old;{load("r2",0x1b03dc4)};ldr r2,[r2];{load("r3",P)};cmp r2,r3;bne old;msr apsr_nzcvq,r4;mov r0,#0;pop {{r2-r4,pc}};old:;msr apsr_nzcvq,r4;pop {{r2-r4,lr}};b #0x216d50c'
a=0x897e00;assert asm(a,avail)<0x100
for pos in [0x1f306d8,0x1f30b14,0x1f30bc8,0x1f30c54,0x1f38df8]:
 assert orig[pos:pos+4]==bytes(k.asm('bl #0x216d50c',pos)[0]);asm(pos,f'bl #{a}')
# Native menu OK event updates selected index + diagnostic fingerprint only.
a=0x899000
commit=f'push {{r0-r6,lr}};mrs r6,apsr;cmp r0,#0x17;cmpeq r1,#0x8f;cmpeq r2,#0x25;bne forward;{load("r4",0x1b03dc4)};ldr r5,[r4];{load("r3",C)};cmp r5,r3;bne forward;ldr r0,[r4,#8];cmp r0,#24;bhs forward;{load("r4",ST)};str r0,[r4];{load("r5",FP)};ldr r5,[r5,r0,lsl #2];str r5,[r4,#4];dmb ish;forward:;msr apsr_nzcvq,r6;pop {{r0-r6,lr}};push {{r4-r11,lr}};add fp,sp,#0x20;b #0x215375c'
assert asm(a,commit)<0x100
poke(0x2153754,struct.pack('<II',0xe51ff004,a),'native commit entry')
guard=f'push {{r4-r6,lr}};mrs r6,apsr;movw r4,#0x7002;cmp r0,r4;bne old;{load("r4",0x1b03dc4)};ldr r4,[r4];{load("r5",C)};cmp r4,r5;bne old;msr apsr_nzcvq,r6;mov r0,#0;pop {{r4-r6,pc}};old:;msr apsr_nzcvq,r6;pop {{r4-r6,lr}};b #0x215a348'
assert asm(0x899200,guard)<0x100;asm(0x1f7f7e4,'bl #0x899200')
(root/'A03-menu-probe.bin').write_bytes(B);(root/'manifest-menu.json').write_text(json.dumps({'base_sha':hashlib.sha256(orig).hexdigest(),'sha':hashlib.sha256(B).hexdigest(),'entries':[{'index':i,'name':n,'fingerprint':f'{v:06X}'} for i,(n,v) in enumerate(zip(names,fingerprints))],'patches':patches},indent=2))
print('24 diagnostic labels',names,'app changes',sum(x!=y for x,y in zip(orig,B)))
