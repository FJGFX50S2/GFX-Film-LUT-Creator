"""AF short-code observer only after scoped AF mode external BACK fix.
Scope exact native AF descendants; no focus grid/root changes."""
from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1]
b=(p.parent/'af-mode-back/target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='029bf023c218861de8827870080ef5672840480707578d6bc2eb86bfba3d3f4e'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
af=[d for d in tree if d['categories']==['AF'] and d['depth']>0];assert len(af)==25
assert all(d['type'] in (0,8) for d in af)
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','F39-film-row8','F39-mono-grid','F38-raw-row2-native','W35-af-quick-on'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
def put(a,code,empty=False,old=None,cap=320):
 n=bytes(ks.asm(code,a)[0]);e=a+len(n);o=b[a:e]
 if empty:
  assert len(n)<=cap and not any(o) and all(not any(s(a,len(n))) for s in ss),(hex(a),len(n))
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32)
 else:
  i=next(cs.disasm(o,a));assert len(n)==4 and (i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str)
 assert all(e<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
S=0x895300;C=0x895480
# Existing IQ/RAW checks and active guard already passed here; r1=descriptor,r2=id.
table='\n'.join(f".word {d['descriptor']},{d['id']}" for d in af)
put(S,f'''
push {{r4}}
adr r3,table
mov r0,#3
loop:
ldmia r3!,{{r4,lr}}
cmp r1,r4
cmpeq r2,lr
beq found
add r0,r0,#1
cmp r0,#{3+len(af)}
blo loop
mov r0,#0
found:
pop {{r4}}
pop {{r1-r3,pc}}
.balign 4
table:
{table}
''',True,cap=C-S)
put(0x89e1b8,f'bne #{S:#x}',old=('movne','r0, #0'))
# For ordinary AF popups use geometry observed in native AF mode/orientation/quick.
# For unknown or full-width layouts leave E (unmapped); never invent target IDs.
put(C,'''
cmp r6,#3
blo legacy
mov r7,#14
ldr r0,=0x1b03dc4
ldr r1,[r0]
ldrh r1,[r1,#2]
cmp r1,#0
bne #0x896f24
ldr r8,[r0,#16]
cmp r8,#2
blo #0x896f24
cmp r8,#4
bhi #0x896f24
ldr r1,[r4,#0x14]
ldr r2,[r4,#0x18]
cmp r1,#400
movlo r7,#15
blo #0x896f24
cmp r1,#432
blo #0x896f24
movw r0,#1007
cmp r1,r0
bhi #0x896f24
cmp r8,#2
moveq r0,#291
movne r0,#214
mov r3,#0
b #0x896ef8
legacy:
ldr r1,[r4,#0x14]
b #0x896eb8
.ltorg
''',True,cap=256)
put(0x896eb4,f'b #{C:#x}',old=('ldr','r1, [r4, #0x14]'))
m=dict(base=H(b),target=H(x),scope='AF-only diagnostic scope extends existing R3 observer; exact 25 AF descendants; type0 count 2-4 popup target estimated from native measured geometry, E otherwise; no focus-grid/root scope; diagnostic display gate retained',patches=patch,af_scope=af)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
