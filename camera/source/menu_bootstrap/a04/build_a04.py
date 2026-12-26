from pathlib import Path
from keystone import *
import struct,json,hashlib
r=Path.cwd();base=Path('A02-ram.bin').read_bytes();orig=Path('A03-ram.bin').read_bytes();B=bytearray(orig);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
meta=json.loads(Path('a03source/native-ids.json').read_text());names=json.loads(Path('a03source/manifest-menu.json').read_text())['entries']
P,L,M,C,CL,CM,IX,ST,FP=0x17db92c,0x896000,0x896100,0x896800,0x896840,0x896a00,0x897000,0x8975c0,0x8975d0
LC,LL,LM,LS=0x89a300,0x89a340,0x89a380,0x89a400
RT,DT,TITLEMAP=0x89a000,0x89a100,0x897700
LTITLE,LOFF,LON=0x89a280,0x89a2a0,0x89a2b0
patch=[]
def poke(a,b,label='data'):
 b=bytes(b);B[a:a+len(b)]=b;patch.append((hex(a),len(b),label))
def w(a,v,label='word'):poke(a,struct.pack('<I',v),label)
def rd(a,n=1):return struct.unpack_from('<'+'I'*n,base,a)
def load(reg,val):return f'movw {reg},#{val&65535};movt {reg},#{val>>16}'
def jump(addr):return f'ldr pc,[pc,#-4];.word {addr}'
def asm(a,s,maxsz=256):
 b=bytes(k.asm(s,a)[0]);assert len(b)<=maxsz,(hex(a),len(b));poke(a,b+bytes(maxsz-len(b)),'arm code');return len(b)
def bl(a,t):poke(a,bytes(k.asm(f'bl #{t}',a)[0]),'native hook')
assert not any(B[0x89a000:0x89b000])
assert hashlib.sha256(orig).hexdigest()=='90f60554315cfe77dd4d7cc5365b2d3e6f1c0e56472ad5587b402bae67fd3d9c'
# Only declared menu-native private IDs, no original screen-value/title overlap.
ids=[meta['title']]+meta['ids'];used=set(ids)
L0,M0=rd(P+20,2)
for i in range(25):
 _,p=rd(L0+8*i,2);used.update(rd(M0+48*i,3));cl,cm=rd(p+20,2)
 if cl and cm and cl<len(base)-8 and cm<len(base)-48:
  for j in range(128):
   if rd(cl+j*8,1)[0]==0x7ffffffe:break
   used.update(rd(cm+j*48,3))
newids=[]
l,mt=rd(0x154fa5c+20,2)
for i in range(64):
 if rd(l+i*8,1)[0]==0x7ffffffe:break
 v=rd(mt+i*48+4,1)[0]
 if 0x300<=v<0xe4b and v not in used:newids.append(v);used.add(v)
assert len(newids)>=3
leak_title,leak_off,leak_on=newids[:3];ids+=newids[:3]
assert len(ids)==len(set(ids))==28
poke(L,base[L0:L0+25*8]+struct.pack('<6I',0x7003,LC,0x7001,C,0x7ffffffe,0),'stock 25 rows + 2 private rows')
librow=orig[M+25*48:M+26*48]
leakrow=bytearray(librow);struct.pack_into('<II',leakrow,4,leak_title,leak_title)
poke(M,base[M0:M0+25*48]+leakrow+librow,'parent 27 rows')
desc=bytearray(orig[C:C+32]);struct.pack_into('<I',desc,4,0x7004);struct.pack_into('<II',desc,20,LL,LM);struct.pack_into('<I',desc,28,leak_title)
poke(LC,desc,'leak UI descriptor only')
poke(LL,struct.pack('<6I',0,0,1,0,0x7ffffffe,0),'off/on list')
leakmeta=bytearray(2*48)
for i,tid in enumerate((leak_off,leak_on)):struct.pack_into('<II',leakmeta,i*48+4,tid,tid)
poke(LM,leakmeta,'off/on labels')
w(LS,0,'volatile menu state only default off')
for a,label in [(LTITLE,'随机漏光'),(LOFF,'关'),(LON,'开')]:poke(a,label.encode('utf-16le')+b'\0\0','private text')
# All entries use one explicitly known native resource ID and scoped lookup.
poke(TITLEMAP,struct.pack('<28I',*ids),'mapping')
addr=[0x8975b0]+[IX+i*32 for i in range(24)]+[LTITLE,LOFF,LON]
for i,a in enumerate(addr):
 poke(RT+i*8,struct.pack('<HBBI',264,1,0,DT+i*12),'text resource private')
 poke(DT+i*12,struct.pack('<3I',a,0x640064,0),'text descriptor')
# Preserve original native width; use a slightly lower reported line height (0x28 vs 0x30) as a visual trial.
# No change to stock text metrics; actual alignment requires screenshot comparison.
font_h=0x20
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
 0x3ba287c:f'cmp r1,#0;movne r3,#1;strbne r3,[r1];cmp r2,#0;movne r3,#{font_h};strhne r3,[r2];mov r0,#1;bx lr',
 0x3ba7ed8:f'mov r0,#{font_h};bx lr',
}
for i,(pos,h) in enumerate(handlers.items()):
 a=0x898000+i*0x100
 s=f'push {{r4-r7,lr}};mrs r7,apsr;{load("r4",0x1b03dc4)};ldr r4,[r4];{load("r5",P)};cmp r4,r5;beq scan;{load("r5",C)};cmp r4,r5;beq scan;{load("r5",LC)};cmp r4,r5;bne fallback;scan:;{load("r4",TITLEMAP)};mov r5,#0;loop:;ldr r6,[r4,r5,lsl #2];cmp r0,r6;beq own;add r5,r5,#1;cmp r5,#28;blo loop;b fallback;own:;'
 if '{table}' in h:s+='mov r3,r5;'
 s+='msr apsr_nzcvq,r7;pop {r4-r7,lr};'+h.format(table=load('r2',RT))+';fallback:;msr apsr_nzcvq,r7;pop {r4-r7,lr};'+';'.join(f'.word {x}' for x in rd(pos,2))+';'+jump(pos+8)
 asm(a,s)
# Private property routing. Parent state depends only on selected child.
for pos,childonly,a in [(0x1f356d8,False,0x897c00),(0x2183220,True,0x897d00)]:
 s=f'push {{r4-r6,lr}};mrs r6,apsr;{load("r4",0x1b03dc4)};ldr r4,[r4];movw r5,#0x7002;cmp r0,r5;beq library;movw r5,#0x7004;cmp r0,r5;beq leak;b old;library:;{load("r5",C)};cmp r4,r5;beq libown;'
 if not childonly:s+=f'{load("r5",P)};cmp r4,r5;beq libown;'
 s+=f'b old;leak:;{load("r5",LC)};cmp r4,r5;beq leakown;'
 if not childonly:s+=f'{load("r5",P)};cmp r4,r5;beq leakown;'
 s+=f'b old;libown:;{load("r4",ST)};ldr r0,[r4];cmp r0,#24;movhs r0,#0;b done;leakown:;{load("r4",LS)};ldr r0,[r4];cmp r0,#2;movhs r0,#0;done:;msr apsr_nzcvq,r6;pop {{r4-r6,pc}};old:;msr apsr_nzcvq,r6;pop {{r4-r6,lr}};b #0x2165ccc'
 asm(a,s);bl(pos,a)
avail=f'push {{r2-r4,lr}};mrs r4,apsr;cmp r0,#9;bne old;movw r2,#0x7001;cmp r1,r2;beq check;movw r2,#0x7003;cmp r1,r2;bne old;check:;{load("r2",0x1b03dc4)};ldr r2,[r2];{load("r3",P)};cmp r2,r3;bne old;msr apsr_nzcvq,r4;mov r0,#0;pop {{r2-r4,pc}};old:;msr apsr_nzcvq,r4;pop {{r2-r4,lr}};b #0x216d50c'
asm(0x897e00,avail)
# OK changes only the two private UI variables, never image buffers or file data.
s=f'push {{r0-r6,lr}};mrs r6,apsr;cmp r0,#0x17;cmpeq r1,#0x8f;cmpeq r2,#0x25;bne forward;{load("r4",0x1b03dc4)};ldr r5,[r4];{load("r3",C)};cmp r5,r3;beq library;{load("r3",LC)};cmp r5,r3;beq leak;b forward;library:;ldr r0,[r4,#8];cmp r0,#24;bhs forward;{load("r4",ST)};str r0,[r4];{load("r5",FP)};ldr r5,[r5,r0,lsl #2];str r5,[r4,#4];b barrier;leak:;ldr r0,[r4,#8];cmp r0,#2;bhs forward;{load("r4",LS)};str r0,[r4];barrier:;dmb ish;forward:;msr apsr_nzcvq,r6;pop {{r0-r6,lr}};push {{r4-r11,lr}};add fp,sp,#0x20;b #0x215375c'
asm(0x899000,s,maxsz=0x200)
guard=f'push {{r4-r6,lr}};mrs r6,apsr;{load("r4",0x1b03dc4)};ldr r4,[r4];movw r5,#0x7002;cmp r0,r5;beq library;movw r5,#0x7004;cmp r0,r5;beq leak;b old;library:;{load("r5",C)};cmp r4,r5;beq own;b old;leak:;{load("r5",LC)};cmp r4,r5;bne old;own:;msr apsr_nzcvq,r6;mov r0,#0;pop {{r4-r6,pc}};old:;msr apsr_nzcvq,r6;pop {{r4-r6,lr}};b #0x215a348'
asm(0x899200,guard)
assert B[0x896000:0x896000+25*8]==base[L0:L0+25*8];assert B[0x896100:0x896100+25*48]==base[M0:M0+25*48]
for a in (0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c):assert B[a:a+32768]==base[a:a+32768]
Path('A04-ram.bin').write_bytes(B)
Path('A04-menu-manifest.json').write_text(json.dumps({'base_sha':hashlib.sha256(orig).hexdigest(),'candidate_sha':hashlib.sha256(B).hexdigest(),'menu_only':True,'font_height_trial':font_h,'title_ids':ids,'library_entries':names,'leak_state_address':hex(LS),'changes':patch},indent=2))
print('A04 leak title/off/on IDs',[hex(v) for v in newids[:3]],'sha',hashlib.sha256(B).hexdigest())
