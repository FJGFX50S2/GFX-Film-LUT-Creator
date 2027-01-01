"""Scoped AF orientation popup external tap BACK. Preserve R7 diagnostic, AF mode and RAW paths."""
from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1]
b=(p.parent/'af-diag/target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='a6d7eebf02f1a150fcff60828651941a8d8306234b3bda30fe2de51e8ddf172d'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
d=next(d for d in tree if d['descriptor']=='0x155465c')
assert (d['id'],d['type'],d['row_count'],d['categories'])==('0x177',0,3,['AF'])
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','F39-film-row8','F39-mono-grid','F38-raw-row2-native'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
ss.append(mem(p.parent/'af-diag/runs/cold-bracket/state.snap'));assert len(ss)>=5
A=0x895600
code=bytes(ks.asm('''
push {r0-r3}
mrs r3,apsr
ldr r0,[r7]
ldr r1,=0x155465c
cmp r0,r1
bne pass
ldr r1,[r7,#4]
movw r2,#0x177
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
ldr r1,[r4]
movw r2,#0xb00f
cmp r1,r2
bne pass
ldr r1,[r4,#0x14]
cmp r1,#144
blo pass
cmp r1,#376
bhs pass
ldr r1,[r4,#0x18]
cmp r1,#101
blo pass
movw r2,#708
cmp r1,r2
bhi pass
msr apsr_nzcvq,r3
pop {r0-r3}
b #0x894c84
pass:
msr apsr_nzcvq,r3
pop {r0-r3}
b #0x895200
.ltorg
''',A)[0])
e=A+len(code)
assert len(code)<=192 and not any(b[A:e]) and all(not any(s(A,len(code))) for s in ss)
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
def put(a,new):
 old=b[a:a+len(new)];x[a:a+len(new)]=new;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=new.hex()))
put(A,code)
a=0x8976c8;i=next(cs.disasm(b[a:a+4],a));assert (i.mnemonic,i.op_str)==('b','#0x895200')
put(a,bytes(ks.asm(f'b #{A:#x}',a)[0]))
m=dict(base=H(b),target=H(x),scope='AF orientation popup only, completed tap on visible left parent content x144..375 y101..708; existing native BACK sender; R7 automatic AF mode, IQ, focus area and other selection unchanged',patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
