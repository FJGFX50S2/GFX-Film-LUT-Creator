"""LAB G36C row selection extension. Relocate tested layout/map code into
separate verified zero regions. Uses original verified native navigation core;
unknown or same-row behavior falls through G36B unchanged. No packaging."""
from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;prior=r/'G36b-lab'
b=(prior/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)==json.load(open(prior/'evidence/manifest.json'))['target']
rd=mem(prior/'runs/cold-bracket/state.snap')
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(k.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);patch=[]
def add(a,n,blank=True):
 o=b[a:a+len(n)];assert rd(a,len(n))==o,(hex(a),'runtime diff')
 if blank:assert not any(o),(hex(a),'not empty')
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
def branch(oldword,from_addr,to):
 d=to-from_addr-8;assert d%4==0 and -(1<<25)<=d<(1<<25)
 return struct.pack('<I',(oldword&0xff000000)|((d//4)&0xffffff))
def relocate(code,origin,caves):
 # All instructions in validated helpers use ARM B/BL or register/constant
 # addressing. No PC-relative loads or literal pools permitted.
 ins=list(cs.disasm(code,origin));assert len(ins)*4==len(code)
 chunks=[];remaining=len(code);pos=0;mapping={}
 for a,cap in caves:
  if not remaining:break
  n=remaining if remaining<=cap else (cap-4)&~3;assert n>0
  chunks.append((a,pos,n));mapping.update({origin+pos+i:a+i for i in range(0,n,4)});remaining-=n;pos+=n
 assert remaining==0
 for idx,(a,pos,n) in enumerate(chunks):
  x=bytearray(code[pos:pos+n])
  for off in range(0,n,4):
   i=ins[(pos+off)//4];w=struct.unpack_from('<I',code,pos+off)[0]
   # ARM immediate branch: preserve original condition and link bits.
   if (w&0x0e000000)==0x0a000000:
    assert i.op_str.startswith('#'),(i.address,i.mnemonic,i.op_str)
    oldtarget=int(i.op_str[1:],16) if i.op_str[1:].startswith('0x') else int(i.op_str[1:])
    target=mapping.get(oldtarget,oldtarget);x[off:off+4]=branch(w,a+off,target)
   else:
    assert '[pc' not in i.op_str and not i.op_str.startswith('pc,'),(i.address,i.mnemonic,i.op_str)
  if idx+1<len(chunks):x+=branch(0xea000000,a+n,chunks[idx+1][0])
  add(a,bytes(x))
 return chunks[0][0],chunks
layout,L=relocate((prior/'row-lab/layout-probe.bin').read_bytes(),0x1000,[(0x899458,168),(0x899520,160),(0x89a46c,148),(0x89a588,120)])
rowmap,R=relocate((prior/'row-lab/row-map.bin').read_bytes(),0x1000,[(0x89b478,136),(0x89b584,124),(0x89b990,112),(0x89ba7c,132)])
# Use immediate addresses only, enabling verified branch relocator.
entry=f"""
push {{r0-r12,lr}}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
bne pass
push {{r12,lr}}
bl #0x89e814
pop {{r12,lr}}
cmp r0,#1
bne pass
movw r7,#0x3dc4
movt r7,#0x1b0
ldr r0,[r7]
movw r1,#0xc844
movt r1,#0x154
cmp r0,r1
beq pass
movw r1,#0xf57c
movt r1,#0x154
cmp r0,r1
beq pass
movw r5,#0xd40c
movt r5,#0x89
ldr r0,[r5]
cmp r0,#1
bne pass
ldm r7,{{r1,r2}}
ldr r0,[r5,#4]
cmp r0,r1
ldreq r0,[r5,#8]
cmpeq r0,r2
bne pass
ldr r6,[r4,#0x10]
ldr r0,[r5,#12]
cmp r0,r6
bne pass
cmp r6,#0
beq pass
movw r0,#0xcaf4
movt r0,#0x89
ldr r1,[r0]
movw r2,#0xd000
movt r2,#0x57e
cmp r1,r2
movw r2,#0
movt r2,#0x5f4
cmpne r1,r2
bne pass
mov r0,r7
push {{r12,lr}}
bl #{layout:#x}
pop {{r12,lr}}
mov r8,r0
mov r9,r1
movw r0,#0xcaf8
movt r0,#0x89
ldr r1,[r0]
movw r2,#0xd000
movt r2,#0x5ba
cmp r1,r2
movw r2,#0
movt r2,#0x630
cmpne r1,r2
bne pass
mov r0,r7
push {{r12,lr}}
bl #{layout:#x}
pop {{r12,lr}}
cmn r0,#1
beq first
cmn r8,#1
moveq r8,r0
moveq r9,r1
beq first
cmp r8,r0
bne pass
cmp r1,r9
movhi r9,r1
first:
cmn r8,#1
beq pass
cmp r8,#0
moveq r3,#0
movne r3,r9
mov r0,r7
ldr r1,[r4,#0x14]
ldr r2,[r4,#0x18]
push {{r12,lr}}
bl #{rowmap:#x}
pop {{r12,lr}}
cmn r0,#1
beq pass
ldr r9,[r7,#8]
cmp r0,r9
beq pass
@ Existing original native jump path consumes this selected different row only.
@ A same-row confirmation remains the established original handler.
mov r5,r0
movw r0,#0xd400
movt r0,#0x89
ldr r1,[r0,#4]
str r1,[r0,#8]
str r6,[r0,#4]
mov r1,#0
str r1,[r0,#12]
ldr r0,[r7]
ldrh r11,[r0]
ldr r8,[r7,#16]
add r10,r7,#32
b #0x898d4c
pass:
msr apsr_nzcvq,r12
pop {{r0-r12,lr}}
b #0x896908
"""
# 0x896908 actual G36B generic MOVE handler. Branch here for all non-taps.
E,CH=relocate(asm(entry,0x200000),0x200000,[(0x898f5c,164),(0x89917c,132),(0x899354,156),(0x897774,140)])
add(0x89a6e8,asm(f'b #{E:#x}',0x89a6e8),blank=False)
out=bytearray(b)
for q in patch:
 a=q['address'];n=bytes.fromhex(q['patched_hex']);out[a:a+len(n)]=n
m={'base':H(b),'target':H(out),'patches':patch,'layout_entry':hex(layout),'row_map_entry':hex(rowmap),'tap_entry':hex(E),'layout_chunks':L,'row_chunks':R,'handler_chunks':CH,'scope':'LAB row selection only, same-row original fallback; not packaged'}
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print('G36C',m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch],flush=True)
