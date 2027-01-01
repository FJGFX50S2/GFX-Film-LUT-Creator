"""R9: five exact AF two-row ordinary popups, same-row OK and left outside BACK only."""
from pathlib import Path
import hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];prior=p.parent/'af-orientation-back'
b=(prior/'target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='18e4a999f17634dd9510e92c4f3b0c249ee70ee79155aa357c8d1878ca3c7e8d'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items'];tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
pairs=[(0x15382a4,0x178),(0x154b434,0x179),(0x152fff4,0x17a),(0x1535bd4,0x17b),(0x15303b4,0x17c)]
for a,i in pairs:
 d=next(q for q in tree if int(q['descriptor'],16)==a);assert (int(d['id'],16),d['type'],d['row_count'],d['categories'])==(i,0,2,['AF'])
rootd=next(q for q in tree if q['descriptor']=='0x1534884')
assert [(int(rootd['rows'][k]['child'],16),pairs[k-3][1]) for k in range(3,8)]==pairs
scenes=['iq-quality-G3','setup-root','af-mode','cold-bracket','F39-film-row8','F39-mono-grid','F38-raw-row2-native','F41-af-orientation-native']
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in scenes if (root/'G36b-lab/runs'/s/'state.snap').exists()]
ss.append(mem(prior/'runs/cold-bracket/state.snap'));assert len(ss)>=5
A=0x895d74
table='\n'.join(f'.word {a:#x},{i:#x}' for a,i in pairs)+'\n.word 0,0'
code=bytes(ks.asm(f'''
push {{r0-r3,r8,lr}}
mrs r3,apsr
ldr r8,[r7]
ldr r0,[r7,#4]
adr r1,table
loop:
ldr r2,[r1],#4
cmp r2,#0
beq pass
cmp r8,r2
ldreq r2,[r1]
cmpeq r0,r2
beq matched
add r1,r1,#4
b loop
matched:
ldrh r1,[r8,#2]
cmp r1,#0
bne pass
ldr r1,[r7,#16]
cmp r1,#2
bne pass
ldr r1,[r7,#8]
cmp r1,#2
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
bhs popup
ldr r1,[r4,#0x18]
cmp r1,#101
blo pass
movw r2,#708
cmp r1,r2
bhi pass
msr apsr_nzcvq,r3
pop {{r0-r3,r8,lr}}
b #0x894c84
popup:
cmp r1,#432
blo pass
mov r0,r7
ldr r2,[r4,#0x18]
push {{r3,r8,r12,lr}}
movw r3,#432
bl #0x89b478
pop {{r3,r8,r12,lr}}
cmn r0,#1
beq pass
ldr r1,[r7,#8]
cmp r0,r1
bne pass
msr apsr_nzcvq,r3
pop {{r0-r3,r8,lr}}
b #0x894db8
pass:
msr apsr_nzcvq,r3
pop {{r0-r3,r8,lr}}
b #0x895600
.ltorg
.balign 4
table:
{table}
''',A)[0])
e=A+len(code)
assert len(code)<=384 and not any(b[A:e]) and all(not any(s(A,len(code))) for s in ss),(hex(A),len(code))
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
def put(a,new):
 old=b[a:a+len(new)];x[a:a+len(new)]=new;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=new.hex()))
put(A,code);a=0x8976c8;i=next(cs.disasm(b[a:a+4],a));assert (i.mnemonic,i.op_str)==('b','#0x895600')
put(a,bytes(ks.asm(f'b #{A:#x}',a)[0]))
m=dict(base=H(b),target=H(x),scope='only AF root rows3-7 exact five two-row popups: native same-row OK and left visible parent content BACK; all other inputs R8; keep R7 diagnostics',patches=patch,pairs=pairs)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
