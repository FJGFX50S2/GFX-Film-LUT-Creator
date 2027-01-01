"""R5: only RAW recording same-row confirmation on R4, no change to cross-row or BACK.
Scope is the existing verified B00F/contact owner path; use native row mapping and native OK."""
from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'repair/target.bin').read_bytes()
h=lambda v:hashlib.sha256(v).hexdigest();assert h(b)=='e080a77c7afea167a9e20bf4b756928d2071f70a7050c964f2facb062e4f23b3'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0])
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
scenes=['iq-quality-G3','af-mode','setup-root','V24-white-settle','V26-color-low','cold-bracket','F38-raw-row2-native']
snap=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in scenes if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(snap)>=5
def put(a,s,cap=None,old=None):
 n=asm(s,a);e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap,(hex(a),len(n),cap)
  assert not any(o) and all(not any(r(a,len(n))) for r in snap),(hex(a),'nonzero')
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8),(hex(a),d)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32),(hex(a),d)
 else:
  i=next(cs.disasm(o,a));assert len(n)==4 and (i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str,old)
 assert all(e<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
A=0x894d30
put(A,'''
ldr r0,[r7]
ldr r1,=0x154f69c
cmp r0,r1
bne pass
ldr r1,[r7,#4]
movw r2,#0x15f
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
bne pass
@ Reuse actual G36 native popup row mapper with observed RAW LCD left bound.
mov r0,r7
ldr r1,[r4,#0x14]
ldr r2,[r4,#0x18]
movw r3,#432
push {r12,lr}
bl #0x89b478
pop {r12,lr}
cmn r0,#1
beq pass
ldr r1,[r7,#8]
cmp r0,r1
bne pass
@ Same selected row only. Existing accepted-contact suppression like R4 BACK.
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
@ Native MENU/OK event 1; no fabricated setting writes.
adr r0,ok_msg
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
pass:
ldr r0,[r7]
b #0x894c04
.balign 4
ok_msg:
.word 1,0,0,0,0,0,0,0,0,0,0,0,0,0
.ltorg
''',0x894e64-A)
put(0x894c00,f'b #{A:#x}',old=('ldr','r0, [r7]'))
m=dict(base=h(b),target=h(x),scope='R5 only exact RAW recording same-row valid native row map MENU/OK. R4 outside BACK, cross-row, modeB quality and diagnostics retained.',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
