from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'film-bracket-page/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='be9e6e5dfb2cbed8f8a51491b4676be8385f88cf7bd0904a89b48a72f9e9784f'
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items'];mapping={int(q['descriptor'],16):q for q in tree};pairs=[]
def walk(a):
 if not a or any(v==a for v,i in pairs):return
 d=mapping[a];assert d['categories']==['SHOOT'];pairs.append((a,int(d['id'],16)))
 for r in d['rows']:walk(int(r['child'],16))
walk(0x1535aec);assert len(pairs)==9
scope=json.load(open(p.parent/'shoot-diag/evidence/manifest.json'))['shoot_scope'];indexes=[i for i,d in enumerate(scope,28) if (int(d['descriptor'],16),int(d['id'],16)) in pairs]
assert indexes==[34,49,50,54,55,56,57,58,59]
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','F49-film1-native']]
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
A=0x895448
code=bytes(ks.asm('''
push {r12,lr}
bl #0x89e170
pop {r12,lr}
cmp r0,#34
beq #0x895178
sub r1,r0,#49
cmp r1,#1
bls #0x895178
sub r1,r0,#54
cmp r1,#5
bls #0x895178
b #0x8951c8
''',A)[0]);e=A+len(code)
assert e<=0x895480 and not any(b[A:e]) and all(not any(s(A,len(code))) for s in ss)
for d in tables:
 for k in ['table','value_table']:
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
at=0x895578;i=next(cs.disasm(b[at:at+4],at));assert(i.mnemonic,i.op_str)==('b','#0x8951c8')
for a,z in [(A,code),(at,bytes(ks.asm(f'b #{A:#x}',at)[0]))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m=dict(base=H(b),target=H(x),scope='Focus bracket root and exact 8 descendants; existing R10 exact descriptor classifier used only for touch message exclusion, original hardware keys and SHOOT parent entry preserved; AE R13 unchanged; R16 pagination retained',pairs=pairs,scope_indexes=indexes,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],pairs,len(code))
