from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1]
b=(p.parent/'shoot-three/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='cad36f9d28abed979898360639d754804d25234ef34e3e34fbdedd1e02ec4fc5'
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
mapping={int(q['descriptor'],16):q for q in tree};pairs=[]
def walk(a):
 if not a or any(x==a for x,i in pairs):return
 d=mapping[a];assert d['categories']==['SHOOT'];pairs.append((a,int(d['id'],16)))
 for r in d['rows']:walk(int(r['child'],16))
walk(0x152f84c)
assert len(pairs)==6 and pairs[0]==(0x152f84c,0x18d)
# On mono exclusion no-match only; same stack and register state, reuse verified cleanup.
A=0x895500;hook=0x895174;ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
code='\n'.join(f'ldr r1,={a:#x}\ncmp r2,r1\nmovweq r1,#{i:#x}\ncmpeq r3,r1\nbeq #0x895178' for a,i in pairs)+'\nb #0x8951c8\n.ltorg'
n=bytes(ks.asm(code,A)[0]);e=A+len(n)
assert e<=0x895600 and not any(b[A:e])
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','V24-white-settle','V26-color-low'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(ss)>=4 and all(not any(s(A,len(n))) for s in ss)
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
i=next(cs.disasm(b[hook:hook+4],hook));assert(i.mnemonic,i.op_str)==('bne','#0x8951c8')
x=bytearray(b);patch=[]
for a,z in [(A,n),(hook,bytes(ks.asm(f'bne #{A:#x}',hook)[0]))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m=dict(base=H(b),target=H(x),scope='AE bracketing root and exact five descendants; block touch-family menu messages only, keep hardware keys and other contexts; diagnostic retained',pairs=pairs,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],pairs,len(n))
