"""G36A independent LCD child gesture owner extension. Stock BACK only,
verified menu descriptor/ID/ancestry and active state. G35B exact bracket unchanged.
No physical I/O, no changes to normal key or tap routes."""
from pathlib import Path
import json,hashlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];b=(p/'base-readback/restored.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest();assert H(b)=='4b8722748aa2bc0ec990cfab7d26d95e220157d1cdbf837bc2b03828cb7e9aeb'
rd=mem(p.parent/'G33-lab/candidate/runs/packed-cold-bracket/state.snap');k=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(k.asm(s,a)[0]);patch=[]
SCOPE=0x89e814; RAW=0x89b14c;DIRECT=0x896908;ACT=0x899e54;DATA=0x89d40c
assert b[DATA:DATA+24]==rd(DATA,24)==bytes(24)
def add(a,s,cap=None):
 n=asm(s,a);o=b[a:a+len(n)]
 if cap is not None:assert len(n)<=cap and not any(o) and not any(rd(a,len(n))),(hex(a),len(n),cap)
 else:assert len(n)==4 and o==rd(a,4),(hex(a),o.hex(),rd(a,4).hex())
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
# Exact native BACK cases for nonordinary descriptors, documented G22n4 list.
# Full-film list and MY registration remain exclusions; focus area uses root and is excluded.
special=[(0x1532c84,0x164),(0x1533084,0x163),(0x153798c,0x227),(0x17d5370,0x197),(0x15766a4,0x37b),(0x157eb64,0x2a1)]
roots=[0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc]
add(SCOPE,"""
push {r1-r7,lr}
ldr r1,=0x1b04974
ldrb r1,[r1]
cmp r1,#1
bne no
ldr r1,=0x1b03dc4
ldmia r1,{r2,r3}
ldr r6,=0x1500000
ldr r5,=0x17fffe0
cmp r2,r6
blo no
cmp r2,r5
bhi no
tst r2,#3
bne no
ldr r1,[r2,#28]
cmp r1,r3
bne no
cmp r3,#0
beq no
ldr r0,=0x1536ce4
cmp r2,r0
beq no
ldr r0,=0x15375f4
cmp r2,r0
beq no
ldr r0,=0x17d6b24
cmp r2,r0
beq no
adr r0,roots
mov r1,#6
root_current:
ldr r4,[r0],#4
cmp r2,r4
beq no
subs r1,r1,#1
bne root_current
ldrh r1,[r2,#2]
cmp r1,#0
cmpne r1,#8
beq ordinary
adr r0,special
mov r1,#6
special_loop:
ldmia r0!,{r4,r7}
cmp r2,r4
cmpeq r3,r7
beq yes
subs r1,r1,#1
bne special_loop
b no
ordinary:
mov r4,r2
mov r7,#8
node:
cmp r4,r6
blo no
cmp r4,r5
bhi no
tst r4,#3
bne no
ldr r0,=0x15375f4
cmp r4,r0
beq no
ldr r0,[r4,#8]
cmp r0,#1
blo no
cmp r0,#8
bhi no
ldr r0,[r4,#28]
cmp r0,#0
beq no
cmp r0,#0x2000
bhs no
ldr r0,[r4]
uxth r1,r0
cmp r1,#0
beq no
cmp r1,#0x1000
bhs no
lsr r0,r0,#16
cmp r0,#12
bhi no
ldr r4,[r4,#16]
adr r0,roots
mov r1,#6
parent_root:
ldr r3,[r0],#4
cmp r4,r3
beq yes
subs r1,r1,#1
bne parent_root
subs r7,r7,#1
bne node
no:
mov r0,#0
pop {r1-r7,pc}
yes:
mov r0,#1
pop {r1-r7,pc}
.ltorg
roots:
"""+''.join(f'.word {a:#x}\n' for a in roots)+"special:\n"+''.join(f'.word {a:#x},{i:#x}\n' for a,i in special),0x89ea00-SCOPE)
# Chain after original raw-contact owner. r4 can have been overwritten by
# original handler, so recover original raw-task pointer from saved register frame.
add(RAW,f"""
ldr r4,[sp,#16]
ldr r5,={DATA:#x}
ldrb r1,[r4,#3]
cmp r1,#1
bne clear
ldrb r1,[r4,#0x3e]
cmp r1,#1
cmpne r1,#2
beq clear
ldrb r1,[r4,#0x32]
cmp r1,#1
bne done
mov r0,#0
str r0,[r5]
bl #{SCOPE:#x}
cmp r0,#1
bne done
ldr r1,[r4,#0x34]
cmp r1,#0
beq done
ldr r2,=0x1b03dc4
ldmia r2,{{r2,r3}}
ldrh r6,[r4,#0x2e]
ldrh r7,[r4,#0x30]
str r2,[r5,#4]
str r3,[r5,#8]
str r1,[r5,#12]
str r6,[r5,#16]
str r7,[r5,#20]
str r0,[r5]
b done
clear:
mov r0,#0
str r0,[r5]
done:
msr apsr_nzcvq,r12
b #0x89e7f0
.ltorg
""",0x89b200-RAW)
# Called only after the existing G35B consumed-id guard.
# Only movement can return. Raw first-contact owner fixes origin, avoiding reliance
# on motion messages carrying a stable first coordinate.
add(DIRECT,f"""
push {{r0-r9,r12,lr}}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb011
cmp r0,r1
bne fallback
ldr r5,={DATA:#x}
ldr r0,[r5]
cmp r0,#1
bne fallback
bl #{SCOPE:#x}
cmp r0,#1
bne fallback
ldr r0,=0x1b03dc4
ldmia r0,{{r1,r2}}
ldr r3,[r5,#4]
cmp r1,r3
ldreq r3,[r5,#8]
cmpeq r2,r3
bne fallback
ldr r6,[r4,#0x10]
ldr r0,[r5,#12]
cmp r6,r0
bne fallback
cmp r6,#0
beq fallback
ldr r2,[r5,#16]
ldr r3,[r5,#20]
cmp r2,#240
bhi fallback
cmp r3,#101
blo fallback
movw r7,#708
cmp r3,r7
bhi fallback
ldr r0,[r4,#0x14]
ldr r1,[r4,#0x18]
movw r8,#1007
cmp r0,r8
bhi fallback
cmp r1,#101
blo fallback
cmp r1,r7
bhi fallback
subs r0,r0,r2
cmp r0,#96
blt fallback
subs r1,r1,r3
rsbmi r1,r1,#0
cmp r0,r1,lsl #1
bls fallback
b #{ACT:#x}
fallback:
msr apsr_nzcvq,r12
pop {{r0-r9,r12,lr}}
push {{r0-r7,r12,lr}}
b #0x89a6ec
.ltorg
""",0x896a04-DIRECT)
# Keep G35B's two-ID suppression table; no re-entry/cross-row tap or key changes.
add(ACT,f"""
ldr r1,=0x89d400
ldr r0,[r1,#4]
str r0,[r1,#8]
str r6,[r1,#4]
mov r0,#0
str r0,[r1]
str r0,[r5]
ldr r1,=0x89e5d0
ldr r2,[r1,#12]
cmp r2,r6
streq r0,[r1]
ldr r1,=0x89e5b0
str r0,[r1]
push {{r12,lr}}
movw r0,#0xb011
mov r1,#1
bl #0x89a3c0
mov r0,#2
bl #0x89a680
mov r0,#4
bl #0x89a680
ldr r0,=0x89feb8
bl #0x12cdcf4
pop {{r12,lr}}
msr apsr_nzcvq,r12
pop {{r0-r9,r12,lr}}
b #0x1f71104
.ltorg
""",0x899f00-ACT)
add(0x89e7ec,f'b #{RAW:#x}')
add(0x89a6e8,f'b #{DIRECT:#x}')
out=bytearray(b)
for v in patch:
 a=v['address'];n=bytes.fromhex(v['patched_hex']);out[a:a+len(n)]=n
m={'base':H(b),'target':H(out),'changed_bytes':sum(a!=c for a,c in zip(b,out)),'patches':patch,'scope_helper':hex(SCOPE),'raw_owner':hex(DATA),'special_exact':[[hex(a),hex(i)] for a,i in special]}
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print('target',m['target'],'changed',m['changed_bytes'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
