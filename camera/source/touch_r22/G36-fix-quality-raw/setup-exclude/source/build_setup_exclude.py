from pathlib import Path
import struct,json,hashlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'shoot-root-crossrows/target.bin').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
assert H(b)=='5e3f9a6ac3ab4ce0220dc386d5ac0c441a9b295951eae3244f7402d48f78be02'
# Match exact native descriptor/id; bounded and aligned parent traversal. The four
# known custom setup descriptors are admitted only as exact pointers. Full
# right-column exclusion on setup root, all touches excluded in its descendants.
# Sidebar selected setup remains navigable by left icon taps (x < 144).
A=0x8946d4;hook=0x89513c
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
code=asm("""
ldr r1,=0x17dbaf4
cmp r2,r1
cmpeq r3,#0x62
beq root_filter
ldr r1,=0x15512e4
cmp r2,r1
bne descendant
cmp r3,#0
bne legacy
ldr r1,=0x1b03dc4
ldr r1,[r1,#8]
cmp r1,#4
bne legacy
root_filter:
ldr r1,[r4,#20]
cmp r1,#144
bhs #0x895178
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
beq #0x895178
b legacy
descendant:
mov r0,r2
mov r5,#10
loop:
tst r0,#3
bne legacy
cmp r0,#0x1500000
blo alias
ldr r1,=0x17fffe0
cmp r0,r1
bhi legacy
b checked
alias:
ldr r1,=0x896800
cmp r0,r1
ldreq r1,=0x896800
beq checked
ldr r1,=0x89a300
cmp r0,r1
beq checked
ldr r1,=0x899500
cmp r0,r1
beq checked
ldr r1,=0x89b000
cmp r0,r1
bne legacy
checked:
cmp r0,r2
ldreq r1,[r0,#28]
cmpeq r1,r3
bne parent_or_legacy
b parent
parent_or_legacy:
cmp r0,r2
beq legacy
parent:
ldr r0,[r0,#16]
ldr r1,=0x17dbaf4
cmp r0,r1
beq #0x895178
ldr r1,=0x15512e4
cmp r0,r1
beq legacy
subs r5,r5,#1
bne loop
legacy:
ldr r1,=0x1532b64
b #0x895140
.ltorg
""",A)
assert len(code)<=0x894800-A and not any(b[A:A+len(code)])
for f in (root/'G36b-lab/runs').glob('*/state.snap'):
 assert not any(mem(f)(A,len(code))),f
for d in json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json')):
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<A+len(code) and A<t+(d['rows']+1)*8)
for d in json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']:
 t=int(d['descriptor'],16);assert not(t<A+len(code) and A<t+32)
i=next(cs.disasm(b[hook:hook+4],hook));assert (i.mnemonic,i.op_str)==('ldr','r1, [pc, #0x98]')
assert struct.unpack_from('<I',b,hook+8+0x98)[0]==0x1532b64
x=bytearray(b);patch=[]
for a,z in [(A,code),(hook,asm(f'b #{A:#x}',hook))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m=dict(base=H(b),target=H(x),scope='R21 experimental: setup root right area x>=144 and completed gestures excluded; sidebar left tap retained; setup descendants and 4 exact custom aliases excluded. R20 unchanged elsewhere, deferred direct-guard experiment NOT merged.',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],len(code))
