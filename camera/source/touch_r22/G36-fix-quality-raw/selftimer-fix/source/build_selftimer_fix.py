"""R11: exact selftimer, existing same-row native OK and outside native BACK; diagnostics retained."""
from pathlib import Path
import hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];prior=p.parent/'shoot-diag';b=(prior/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='c2d890418b4e6f995357dc9766e1ea46d30e28d38def012a7fd05432a44f3a83'
x=bytearray(b);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items'];tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
d=next(q for q in tree if q['descriptor']=='0x154fe14');assert (d['id'],d['type'],d['row_count'],d['categories'])==('0x188',0,3,['SHOOT'])
A=0x8956c4
code=bytes(ks.asm('''
push {r0-r3,r8,lr}
mrs r3,apsr
ldr r0,[r7]
ldr r1,=0x154fe14
cmp r0,r1
bne pass
ldr r1,[r7,#4]
movw r2,#0x188
cmp r1,r2
bne pass
ldrh r1,[r0,#2]
cmp r1,#0
bne pass
ldr r1,[r7,#16]
cmp r1,#3
bne pass
ldr r1,[r7,#8]
cmp r1,#3
bhs pass
ldr r1,=0x36112f8
ldr r1,[r1]
cmp r1,#9
cmpne r1,#11
cmpne r1,#15
bne pass
ldr r1,[r4]
movw r2,#0xb00f
cmp r1,r2
bne pass
ldr r1,[r4,#0x14]
cmp r1,#144
blo pass
cmp r1,#376
bhs popup
ldr r1,[r4,#0x18]
cmp r1,#101
blo pass
movw r2,#708
cmp r1,r2
bhi pass
msr apsr_nzcvq,r3
pop {r0-r3,r8,lr}
b #0x894c84
popup:
cmp r1,#432
blo pass
mov r0,r7
ldr r2,[r4,#0x18]
push {r3,r8,r12,lr}
movw r3,#432
bl #0x89b478
pop {r3,r8,r12,lr}
cmn r0,#1
beq pass
ldr r1,[r7,#8]
cmp r0,r1
bne pass
msr apsr_nzcvq,r3
pop {r0-r3,r8,lr}
b #0x894db8
pass:
msr apsr_nzcvq,r3
pop {r0-r3,r8,lr}
b #0x895d74
.ltorg
''',A)[0])
e=A+len(code);assert len(code)<=256 and not any(b[A:e]),len(code)
ss=[mem(prior/'runs/cold-bracket/state.snap')]+[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['F43-selftimer-native2','F43-selftimer-native3','af-mode','iq-quality-G3','setup-root','cold-bracket']]
assert all(not any(s(A,len(code))) for s in ss)
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
patch=[]
def put(a,v):
 old=b[a:a+len(v)];x[a:a+len(v)]=v;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=v.hex()))
put(A,code);at=0x8976c8;i=next(cs.disasm(b[at:at+4],at));assert (i.mnemonic,i.op_str)==('b','#0x895d74')
put(at,bytes(ks.asm(f'b #{A:#x}',at)[0]))
m=dict(base=H(b),target=H(x),scope='selftimer exact 154fe14/188/type0/count3 only: native same row OK on actual mapper; visible left x144..375 y101..708 BACK, mode9/B/F; other routes exact R10',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
