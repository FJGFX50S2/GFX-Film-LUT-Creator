from pathlib import Path
import struct,json
from keystone import *
r=Path.cwd();b=bytearray((r/'A03-menu-probe.bin').read_bytes());stock=Path('../restored-ra.bin').read_bytes();k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
m=json.loads(Path('manifest-menu.json').read_text());P,L,M,C,CL,CM,IX,RT,DT,T,ST=0x17db92c,0x896000,0x896100,0x896800,0x896840,0x896a00,0x897000,0x897340,0x897480,0x8975b0,0x8975c0
def rd(a,n):return struct.unpack_from('<'+'I'*n,stock,a)
def w(a,v):struct.pack_into('<I',b,a,v)
def load(reg,val):return f'movw {reg},#{val&65535};movt {reg},#{val>>16}'
def jump(addr):return f'ldr pc,[pc,#-4];.word {addr}'
title=0x4ad;ids=[]
exclude={rd(0x17db44c+i*48+8,1)[0] for i in range(25)}|{title,0x35f,0x19f}
for p in (0x153885c,0x1534884):
 l,mt=rd(p+20,2)
 for i in range(48):
  if rd(l+i*8,1)[0]==0x7ffffffe:break
  v=rd(mt+i*48+4,1)[0]
  if v not in exclude and v not in ids and 0x300<=v<0xe4b:ids.append(v)
ids=ids[:24];assert len(ids)==24
print('native IDs',hex(title),[hex(v) for v in ids])
allids=[title]+ids;table=0x897700
b[table:table+100]=struct.pack('<25I',*allids)
w(M+25*48+4,title);w(M+25*48+8,title)
# Keep initial stock row template; optional variant changes style to same title field as IQ.
# w(M+25*48,0x357)
for i,tid in enumerate(ids):w(CM+i*48+4,tid);w(CM+i*48+8,tid)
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
for i,(pos,handler) in enumerate(handlers.items()):
 a=0x898000+i*0x100
 s=f'push {{r4-r7,lr}};mrs r7,apsr;{load("r4",0x1b03dc4)};ldr r4,[r4];{load("r5",P)};cmp r4,r5;beq scan;{load("r5",C)};cmp r4,r5;bne fallback;scan:;{load("r4",table)};mov r5,#0;loop:;ldr r6,[r4,r5,lsl #2];cmp r0,r6;beq own;add r5,r5,#1;cmp r5,#25;blo loop;b fallback;own:;'
 if '{table}' in handler:s+='mov r3,r5;'
 s+='msr apsr_nzcvq,r7;pop {r4-r7,lr};'+handler.format(table=load('r2',RT))+';fallback:;msr apsr_nzcvq,r7;pop {r4-r7,lr};'+';'.join(f'.word {x}' for x in rd(pos,2))+';'+jump(pos+8)
 data=bytes(k.asm(s,a)[0]);assert len(data)<=0x100;b[a:a+0x100]=data+bytes(0x100-len(data))
(r/'A03-native-ids.bin').write_bytes(b);(r/'native-ids.json').write_text(json.dumps({'title':title,'ids':ids},indent=2))
# Emit changes only as transient simulator pokes for same-state comparison.
old=Path('A03-menu-probe.bin').read_bytes()
pairs=[]
for a in range(0x896000,0x89b000,4):
 if b[a:a+4]!=old[a:a+4]:pairs.append(f'{a:#x}:{struct.unpack_from("<I",b,a)[0]:#x}')
(r/'native-ids-pokes.txt').write_text(','.join(pairs))
