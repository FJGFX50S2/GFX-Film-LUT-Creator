"""G35 isolated bracket movement BACK. Independent from the GFX100S implementation.
Scope verified from G33/G34 snapshot and exact packed G34 readback. No mode changes,
no hardware I/O, no synthetic lift. A native monotonically allocated contact ID
is captured by the existing raw-contact owner and consumed by two ingress guards.
"""
from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
import hashlib,json
p=Path(__file__).resolve().parents[1];base=(p/'base-readback/restored.bin').read_bytes()
H=lambda b:hashlib.sha256(b).hexdigest();assert H(base)=='4fc214ef01533a34f0aad3a8ed339b7c59d0d14151acf6c8befef627341916b2'
rd=mem(p.parent/'G33-lab/candidate/runs/packed-cold-bracket/state.snap')
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);P=[]
D=0x89d400
def add(a,s,cap=None):
 n=asm(s,a);o=base[a:a+len(n)]
 if cap is not None:assert len(n)<=cap and not any(o) and not any(rd(a,len(n))),(hex(a),len(n),cap)
 else:assert len(n)==4 and rd(a,4)==o,(hex(a),o.hex(),rd(a,4).hex())
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in P)
 P.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
assert base[D:D+12]==rd(D,12)==bytes(12)
# The existing early owner capture (0x89e720) records generation/descriptor/id.
# Native parser 0x124c3c8..3d8 copies then increments a nonzero generation.
PRESS=0x897a38; MOTION=0x897ad0; DECIDE=0x897b38; DIRECT=0x897f1c; COMMON=0x897f80
add(PRESS,"""
ldr r1,=0x1536ce4
cmp r8,r1
bne old
cmp r0,#0
beq #0x89fe80
ldr r1,=0x89e5d0
ldr r2,[r1]
cmp r2,#1
bne #0x89fe80
ldr r2,[r1,#4]
cmp r2,r8
ldreq r2,[r1,#8]
cmpeq r2,r9
ldreq r2,[r1,#12]
cmpeq r2,r0
bne #0x89fe80
ldr r1,=0x89d400
str r0,[r1]
b #0x89fcec
old:
cmp r0,#1
b #0x89fce8
.ltorg
""",MOTION-PRESS)
# Preserves the original guarded mode/context and geometry checks for all other pages.
add(MOTION,"""
ldr r1,=0x1536ce4
cmp r8,r1
bne old
ldr r1,=0x89d400
ldr r1,[r1]
cmp r0,r1
bne #0x89fe78
cmp r0,#0
beq #0x89fe78
ldr r1,=0x89e5d0
ldr r2,[r1]
cmp r2,#1
bne #0x89fe78
ldr r2,[r1,#12]
cmp r2,r0
bne #0x89fe78
b #0x89fd68
old:
cmp r0,#1
b #0x89fd64
.ltorg
""",DECIDE-MOTION)
# New threshold: only bracket; first qualifying MOVE emits stock BACK once.
# Reuse validated G33/G34 diagnostic and original BACK sender at 0x89a7a8.
add(DECIDE,"""
ldr r5,=0x1536ce4
cmp r8,r5
bne old
cmp r0,#96
blt #0x89fddc
subs r1,r1,r3
rsbmi r1,r1,#0
cmp r0,r1,lsl #1
bls #0x89fddc
push {r0-r3,r12,lr}
mov r0,#2
bl #0x89a680
pop {r0-r3,r12,lr}
ldr r1,=0x89d400
ldr r0,[r1]
ldr r2,[r1,#4]
str r2,[r1,#8]
str r0,[r1,#4]
mov r0,#0
str r0,[r1]
str r0,[r6]
ldr r1,=0x89e5d0
str r0,[r1]
b #0x89a7a8
old:
cmp r0,#120
b #0x89fdbc
.ltorg
""",0x897c00-DECIDE)
# Suppress queued tail at menu receiver before context can change.
add(DIRECT,"""
push {r0-r3,r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00c
cmp r0,r1
blo pass
movw r1,#0xb016
cmp r0,r1
bhi pass
ldr r0,[r4,#0x10]
cmp r0,#0
beq pass
ldr r1,=0x89d400
ldr r2,[r1,#4]
cmp r0,r2
ldrne r2,[r1,#8]
cmpne r0,r2
bne pass
msr apsr_nzcvq,r12
pop {r0-r3,r12,lr}
b #0x1f71104
pass:
msr apsr_nzcvq,r12
pop {r0-r3,r12,lr}
b #0x89a6e8
.ltorg
""",COMMON-DIRECT)
# Also consume the same ID at generic queue receiver, before B00F/B012 dispatch.
# Event pointer r5, payload pointer [r4+0xc], original event r6, success fp=0.
add(COMMON,"""
push {r0-r3,r12,lr}
mrs r12,apsr
movw r1,#0xb00c
cmp r6,r1
blo pass
movw r1,#0xb016
cmp r6,r1
bhi pass
ldr r0,[r4,#0xc]
cmp r0,#0
beq pass
ldr r0,[r0]
cmp r0,#0
beq pass
ldr r1,=0x89d400
ldr r2,[r1,#4]
cmp r0,r2
ldrne r2,[r1,#8]
cmpne r0,r2
bne pass
msr apsr_nzcvq,r12
pop {r0-r3,r12,lr}
b #0x89fba4
pass:
msr apsr_nzcvq,r12
pop {r0-r3,r12,lr}
bl #0x89a70c
b #0x89f854
.ltorg
""",0x898000-COMMON)
for a,t in [(0x89fce4,PRESS),(0x89fd60,MOTION),(0x89fdb8,DECIDE),(0x89fc00,DIRECT),(0x89f850,COMMON)]:add(a,f'b #{t:#x}')
b=bytearray(base)
for q in P:
 a=q['address'];v=bytes.fromhex(q['patched_hex']);b[a:a+len(v)]=v
manifest={'base':H(base),'target':H(b),'changed_bytes':sum(a!=bb for a,bb in zip(base,b)),'native_owner':'0x89e5d0','native_sequence':'ST+0x34; 0x124c3c8 increment','last_ids':'0x89d404,0x89d408','patches':P}
(p/'target.bin').write_bytes(b);(p/'evidence/manifest.json').write_text(json.dumps(manifest,indent=2));print('G35',manifest['target'],manifest['changed_bytes'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in P])
