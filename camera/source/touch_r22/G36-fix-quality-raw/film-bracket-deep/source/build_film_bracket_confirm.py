from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1]
b=(p.parent/'ae-exclude/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='eb32586d587ccba2b4537789612926536028b19d00314f257d79f3ba62e23716'
pairs=[(0x1536074,0x241),(0x15364f4,0x242),(0x1536974,0x243)]
for a,i in pairs:assert struct.unpack_from('<H',b,a+2)[0]==10 and struct.unpack_from('<I',b,a+28)[0]==i and struct.unpack_from('<I',b,a+16)[0]==0x1536ce4
A=0x8953fc;at=0x89e8d4;ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
code='\n'.join(f'ldr r0,={a:#x}\ncmp r2,r0\nmovweq r1,#{i:#x}\ncmpeq r3,r1\nbeq #0x89e980' for a,i in pairs)+'\nb #0x89bc38\n.ltorg'
n=bytes(ks.asm(code,A)[0]);e=A+len(n);assert e<=0x895480 and not any(b[A:e])
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','F47-bracket-film1']]
assert all(not any(s(A,len(n))) for s in ss)
for d in json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json')):
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
i=next(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(b[at:at+4],at));assert(i.mnemonic,i.op_str)==('b','#0x89bc38')
x=bytearray(b);patch=[]
for a,z in [(A,n),(at,bytes(ks.asm(f'b #{A:#x}',at)[0]))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
# After existing real row mapper matched current row, exact 3 children only:
# same contact cleanup/native MENU OK as proven RAW confirmation.
A2=0x895594;at2=0x8993ac
code2="ldr r1,[r7]\nldr r2,[r7,#4]\n"+'\n'.join(f'ldr r0,={a:#x}\ncmp r1,r0\nmovweq r0,#{i:#x}\ncmpeq r2,r0\nbeq #0x894db8' for a,i in pairs)+'\nb #0x897774\n.ltorg'
n2=bytes(ks.asm(code2,A2)[0]);assert A2+len(n2)<=0x895600 and not any(b[A2:A2+len(n2)]) and all(not any(s(A2,len(n2))) for s in ss)
i=next(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(b[at2:at2+4],at2));assert(i.mnemonic,i.op_str)==('beq','#0x897774')
for a,z in [(A2,n2),(at2,bytes(ks.asm(f'beq #{A2:#x}',at2)[0]))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m=dict(base=H(b),target=H(x),scope='LAB: exact film bracket three type10 child descriptors join existing scope and same-mapped-row native OK; no other changes',pairs=pairs,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],len(n))
