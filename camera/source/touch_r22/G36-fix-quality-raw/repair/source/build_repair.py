"""Only image quality mode B and RAW-recording outside tap; exact R3 base.
No changes to selection for any other context, RAW cross-row or swipe BACK."""
from pathlib import Path
import hashlib,json,struct,tomllib
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'diagnostic/target.bin').read_bytes()
h=lambda x:hashlib.sha256(x).hexdigest();assert h(b)=='0b0ffd4000726e5c63630a59f4a31f870e376f3c9c95885c6bf7722fcac1c715'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0])
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
scenes=['iq-quality-G3','af-mode','setup-root','V24-white-settle','V26-color-low','cold-bracket','F37-raw-native']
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
  # Exact test fixture source code is separate, never packaged. No candidate overlap.
  for al,el in [(0x894888,0x894b80),(0x89cb40,0x89cbe0)]:
   assert not(al<e and a<el),(hex(a),'fixture')
 else:
  i=next(cs.disasm(o,a));assert len(n)==4 and (i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str,old)
 assert all(e<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
Q=0x894b80;RAW=0x894c00
# At the actual legacy gate, mode 9 already branched before here.
# Preserve original mode15 branch, accept modeB ONLY exact quality ID and descriptor.
put(Q,'''
cmp r0,#15
beq #0x89d930
cmp r0,#11
bne #0x89dc58
ldr r0,=0x1b03dc4
ldmia r0,{r1,r2}
ldr r3,=0x154f57c
cmp r1,r3
movweq r3,#0x15e
cmpeq r2,r3
bne #0x89dc58
ldrh r3,[r1,#2]
cmp r3,#0
bne #0x89dc58
ldr r3,[r0,#16]
cmp r3,#7
beq #0x89d960
b #0x89dc58
.ltorg
''',RAW-Q)
put(0x89d928,f'b #{Q:#x}',old=('cmp','r0, #0xf'))
# B00F at this dispatch point has already passed exact active context, same contact
# and raw owner tests. Reuse same suppression/owner cleanup as confirmed swipe.
# Only a completed tap in the visible parent content left of RAW popup is BACK.
put(RAW,'''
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
ldr r1,[r4,#0x14]
cmp r1,#144
blo pass
cmp r1,#400
bhs pass
ldr r1,[r4,#0x18]
cmp r1,#101
blo pass
movw r2,#708
cmp r1,r2
bhi pass
@ Existing accepted-contact suppression; restore other states as confirmed native BACK.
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
@ Native BACK event 9; original physical BACK initializes type and zero field.
adr r0,back_msg
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
pass:
ldr r0,[r7]
b #0x8976cc
.balign 4
back_msg:
.word 9,0,0,0,0,0,0,0,0,0,0,0,0,0
.ltorg
''',0x894e64-RAW)
put(0x8976c8,f'b #{RAW:#x}',old=('ldr','r0, [r7]'))
m=dict(base=h(b),target=h(x),scope='quality mode B exact legacy popup, RAW recording outside left content completed B00F; diagnostic R3 retained',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
