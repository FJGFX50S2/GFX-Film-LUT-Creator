from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'focus-exclude/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='71f2418709cf9152ff53cd97948d94408f49d539b48d7b37c8f92029f8cdeb2b'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','F49-film1-native']]
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
def put(a,n,cap=None,old=None):
 e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap and not any(o) and all(not any(s(a,len(n))) for s in ss),(hex(a),len(n),cap)
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32)
 else:
  i=next(cs.disasm(o,a));assert(i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
asm=lambda s,a:bytes(ks.asm(s,a)[0])

# Exact SHOOT first-page right-row selection. Match both current focus fields
# and original live draw metadata. Route only accepted B00F scope rejection
# into the already validated native right-row handler after its prologue.
A=0x894628
put(A,asm("""
ldr r7,=0x1b03dc4
ldmia r7,{r0,r1,r3,r5,r8}
ldr r6,=0x154fa5c
cmp r0,r6
cmpeq r1,#0x60
cmpeq r8,#16
bne #0x8993e4
cmp r3,#7
bhi #0x8993e4
cmp r3,r5
bne #0x8993e4
mov sb,r3
ldr r0,[r4,#20]
cmp r0,#144
movwhs r1,#1007
cmphs r1,r0
blo #0x8993e4
ldr r0,[r4,#24]
cmp r0,#101
movwhs r1,#708
cmphs r1,r0
blo #0x8993e4
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne #0x8993e4
ldr r0,=0x89e420
ldr r0,[r0]
cmp r0,#0
bne #0x8993e4
ldr r0,=0x89caf0
ldr r1,[r0]
cmp r1,#1
ldrhs r1,[r0,#16]
cmphs r1,sb
bne #0x8993e4
mov fp,#0x60
b #0x89f670
.ltorg
""",A),cap=0x894800-A)
put(0x898f84,asm(f'bne #{A:#x}',0x898f84),old=('bne','#0x8993e4'))
m=dict(base=H(b),target=H(x),scope='R20 SHOOT first page exact root and live right focus; reuse existing guarded cross-row selection; same row native RIGHT. Other categories and children remain R17; R19B exact row case included.',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
