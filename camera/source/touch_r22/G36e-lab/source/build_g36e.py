"""LAB G36C row selection extension. Relocate tested layout/map code into
separate verified zero regions. Uses original verified native navigation core;
unknown or same-row behavior falls through G36B unchanged. No packaging."""
from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;prior=r/'G36d-lab'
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
# Independent first vertical MOVE experiment: exact measured three-page context.
# Preserve raw owner, category and original native navigation; horizontal falls
# through G36B, no changes to bracket or first-level logic.
code="""
movw r1,#0xb011
cmp r0,r1
bne #0x8993e4
movw r7,#0x3dc4
movt r7,#0x1b0
ldr r1,[r7]
movw r0,#0x8d04
movt r0,#0x17d
cmp r1,r0
bne #0x8993e4
ldr r2,[r7,#4]
cmp r2,#0x1a0
bne #0x8993e4
movw r0,#0x4974
movt r0,#0x1b0
ldrb r0,[r0]
cmp r0,#1
bne #0x8993e4
movw r5,#0xd40c
movt r5,#0x89
ldr r0,[r5]
cmp r0,#1
bne #0x8993e4
ldr r0,[r5,#4]
cmp r0,r1
ldreq r0,[r5,#8]
cmpeq r0,r2
bne #0x8993e4
ldr r6,[r4,#0x10]
ldr r0,[r5,#12]
cmp r0,r6
bne #0x8993e4
cmp r6,#0
beq #0x8993e4
ldr r2,[r5,#16]
ldr r3,[r5,#20]
ldr r0,[r4,#0x14]
ldr r1,[r4,#0x18]
cmp r2,#144
blo #0x8993e4
cmp r0,#144
blo #0x8993e4
movw r8,#1007
cmp r0,r8
cmpls r2,r8
bhi #0x8993e4
cmp r3,#101
blo #0x8993e4
cmp r1,#101
blo #0x8993e4
movw r8,#708
cmp r1,r8
cmpls r3,r8
bhi #0x8993e4
subs r0,r0,r2
rsbmi r0,r0,#0
subs r1,r1,r3
mov r8,#0
movpl r8,#1
rsbmi r1,r1,#0
cmp r1,#96
blo #0x8993e4
cmp r1,r0,lsl #1
bls #0x8993e4
ldr r9,[r7,#8]
ldr r10,[r7,#16]
cmp r10,#18
bne #0x8993e4
cmp r9,r10
bhs #0x8993e4
bic r0,r9,#7
cmp r8,#1
beq next
cmp r0,#8
blo consume
sub r0,r0,#8
b scan
next:
add r0,r0,#8
cmp r0,r10
bhs consume
scan:
add r2,r0,#8
cmp r2,r10
movhi r2,r10
add r3,r7,#32
scanloop:
cmp r0,r2
bhs consume
ldrb r1,[r3,r0]
cmp r1,#0
beq found
add r0,r0,#1
b scanloop
found:
cmp r0,r9
bne #0x8993b0
consume:
movw r0,#0xd400
movt r0,#0x89
ldr r1,[r0,#4]
str r1,[r0,#8]
str r6,[r0,#4]
mov r1,#0
str r1,[r0,#12]
b #0x898ee8
"""
E,ch=relocate(asm(code,0x200000),0x200000,[(0x89be08,152),(0x89bf80,128),(0x89b288,120),(0x899d84,124)])
add(0x898f70,asm(f'bne #{E:#x}',0x898f70),blank=False)
out=bytearray(b)
for q in patch:
 a=q['address'];n=bytes.fromhex(q['patched_hex']);out[a:a+len(n)]=n
m=dict(base=H(b),target=H(out),patches=patch,entry=hex(E),chunks=ch,scope='LAB exact button/dial ordinary vertical swipe first experiment; no packaging')
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],ch)
