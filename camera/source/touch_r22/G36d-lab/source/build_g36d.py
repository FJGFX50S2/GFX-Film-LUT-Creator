"""Independent simulation candidate. Same-row second tap can enter an exact
native child or confirm two verified ordinary settings. Unknown rows preserve
G36C fallback; no camera packaging."""
from pathlib import Path
import hashlib,json
from recover_snapshot_memory import mem
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
p=Path(__file__).resolve().parents[1];r=p.parent;c=r/'G36c-lab';b=(c/'target.bin').read_bytes()
H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)==json.load(open(c/'evidence/manifest.json'))['target']
rd=mem(c/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);patch=[]
def add(a,s,cap=None):
 n=bytes(ks.asm(s,a)[0]);o=b[a:a+len(n)]
 assert rd(a,len(n))==o
 if cap:assert len(n)<=cap and not any(o),(hex(a),len(n),cap)
 patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
# All same row events have already passed raw owner, exact descriptor,
# published highlight classifier, row mapping, availability and generation checks.
add(0x899374,'beq #0x8993f4')
add(0x8993f4,"""
ldr r0,[r7]
movw r1,#0xe32c
movt r1,#0x157
cmp r0,r1
movw r1,#0xe1f4
movt r1,#0x157
cmpne r0,r1
bne #0x8993e4
mov r8,#1
mov r9,#448
b #0x899378
""",76)
add(0x8993ac,'beq #0x897774')
add(0x897774,"""
ldr r4,[r7]
cmp r8,#0
beq full
@ Two actual original native OK-confirm transitions measured in this LAB.
movw r1,#0xe32c
movt r1,#0x157
cmp r4,r1
movw r1,#0xe1f4
movt r1,#0x157
cmpne r4,r1
bne #0x8993e4
mov r8,#1
b #0x89a59c
full:
ldr r1,[r4,#20]
ldr r2,[r4,#24]
mov r3,#0x20000
cmp r1,r3
blo #0x8993e4
movt r3,#0x180
cmp r2,r3
bhi #0x8993e4
cmp r1,r2
bhs #0x8993e4
tst r1,#3
bne #0x8993e4
sub r3,r2,r1
ldr r5,[r7,#16]
add r5,r5,#1
cmp r3,r5,lsl #3
bne #0x8993e4
ldr r3,[r2,#-8]
movw r5,#0xfffe
movt r5,#0x7fff
cmp r3,r5
bne #0x8993e4
b #0x89ba7c
""",140)
add(0x89ba7c,"""
ldr r3,[r2,#-4]
cmp r3,#0
bne #0x8993e4
add r1,r1,r0,lsl #3
ldr r1,[r1,#4]
movw r2,#0
movt r2,#0x150
cmp r1,r2
blo #0x8993e4
movw r2,#0xffe0
movt r2,#0x17f
cmp r1,r2
bhi #0x8993e4
tst r1,#3
bne #0x8993e4
ldr r2,[r1,#16]
cmp r2,r4
bne #0x8993e4
ldr r2,[r1,#28]
cmp r2,#0
beq #0x8993e4
cmp r2,#0x2000
bhs #0x8993e4
b #0x897408
""",112)
add(0x897408,"""
ldrh r2,[r1]
cmp r2,#0
beq #0x8993e4
cmp r2,#0x1000
bhs #0x8993e4
ldrh r2,[r1,#2]
cmp r2,#20
bhi #0x8993e4
ldr r2,[r1,#20]
ldr r3,[r1,#24]
cmp r2,#0x20000
blo #0x8993e4
cmp r3,#0x1800000
bhi #0x8993e4
tst r2,#3
bne #0x8993e4
subs r5,r3,r2
blo #0x8993e4
cmp r5,#8
blo #0x8993e4
cmp r5,#2048
bhi #0x8993e4
tst r5,#7
bne #0x8993e4
b #0x8976a4
""",120)
add(0x8976a4,"""
ldr r2,[r3,#-8]
movw r5,#0xfffe
movt r5,#0x7fff
cmp r2,r5
ldreq r2,[r3,#-4]
cmpeq r2,#0
bne #0x8993e4
mov r8,#0x3c
b #0x89a59c
""",92)
add(0x89a59c,"""
movw r0,#0xd400
movt r0,#0x89
ldr r1,[r0,#4]
str r1,[r0,#8]
str r6,[r0,#4]
mov r1,#0
str r1,[r0,#12]
mov r6,r8
b #0x898ed4
""",36)
out=bytearray(b)
for q in patch:
 a=q['address'];n=bytes.fromhex(q['patched_hex']);out[a:a+len(n)]=n
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB same-row child entry & 2 proven ordinary confirm nodes; no physical I/O')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
