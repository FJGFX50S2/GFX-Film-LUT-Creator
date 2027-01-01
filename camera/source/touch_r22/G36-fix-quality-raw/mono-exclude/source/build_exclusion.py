"""R6: exact IQ monochrome grid only; block touch-family menu messages.
Keep physical control, stock layout, native touch controller and all R5 other contexts."""
from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'confirm/target.bin').read_bytes()
H=lambda v:hashlib.sha256(v).hexdigest();assert H(b)=='32f8c5291c458ad50222651dbc3d53088dbf20cb335489514d61f8b52b245e53'
x=bytearray(b);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);patch=[]
A=0x895100
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
pairs={0x1532b64:0x161,0x15318d4:0x225,0x1531064:0x226}
for a,i in pairs.items():
 d=next(d for d in tree if int(d['descriptor'],16)==a)
 assert int(d['id'],16)==i and d['type']==5 and d['command']=='0x7b'
saves=['iq-quality-G3','setup-root','af-mode','cold-bracket','F39-film-row8','F39-mono-grid','F38-raw-row2-native']
snap=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in saves if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(snap)>=5
def put(a,code,cap=None,expected=None):
 n=bytes(ks.asm(code,a)[0]);e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap and not any(o) and all(not any(r(a,len(n))) for r in snap),(hex(a),len(n))
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8),(hex(a),d)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32),(hex(a),d)
 else:
  q=next(cs.disasm(o,a));assert len(n)==4 and (q.mnemonic,q.op_str)==expected
 assert all(e<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
put(A,'''
push {r0-r5,r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00c
cmp r0,r1
blo pass
movw r1,#0xb016
cmp r0,r1
bhi pass
ldr r1,=0x1b04974
ldrb r1,[r1]
cmp r1,#1
bne pass
ldr r1,=0x1b03dc4
ldmia r1,{r2,r3}
ldr r1,=0x1532b64
cmp r2,r1
movweq r1,#0x161
cmpeq r3,r1
beq blocked
ldr r1,=0x15318d4
cmp r2,r1
movweq r1,#0x225
cmpeq r3,r1
beq blocked
ldr r1,=0x1531064
cmp r2,r1
movweq r1,#0x226
cmpeq r3,r1
bne pass
blocked:
@ Issue no virtual key or gesture. Use existing contact-ID suppression so
@ a trailing release following a physical exit cannot affect the parent.
ldr r0,[r4,#0x10]
cmp r0,#0
beq done
ldr r1,=0x89d400
ldr r2,[r1,#4]
cmp r2,r0
strne r2,[r1,#8]
strne r0,[r1,#4]
mov r2,#0
str r2,[r1]
str r2,[r1,#12]
ldr r1,=0x89e5d0
ldr r3,[r1,#12]
cmp r3,r0
streq r2,[r1]
ldr r1,=0x89e5b0
str r2,[r1]
done:
msr apsr_nzcvq,r12
pop {r0-r5,r12,lr}
b #0x1f71104
pass:
msr apsr_nzcvq,r12
pop {r0-r5,r12,lr}
b #0x897f1c
.ltorg
''',0x895800-A)
put(0x89fc00,f'b #{A:#x}',expected=('b','#0x897f1c'))
m=dict(base=H(b),target=H(x),scope='Only active monochrome grid and its exact two axis descriptors. Block B00C-B016 touch messages without synthetic action; physical keys and other pages original.',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
