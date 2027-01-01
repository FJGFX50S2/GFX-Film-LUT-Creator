from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p/'popup-only-target.bin').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest();m=json.load(open(p/'evidence/popup-only-manifest.json'))
assert H(b)==m['target']
A=0x891c00;hook=0x89513c;ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0])
# Inherit the three explicit no-added-touch child exclusions by source shape,
# only for a real active MY alias. Preserve original R21 setup filter and r2/r3.
excluded=[0x1532b64,0x152f84c,0x1535aec]
code=asm("""
ldr r0,=0x17d6a44
subs r1,r2,r0
blo pass
cmp r1,#0x1e0
bhi pass
tst r1,#31
bne pass
ldr r0,[r2,#16]
ldr r1,=0x17d85fc
cmp r0,r1
bne pass
ldr r0,[r2,#28]
cmp r0,r3
bne pass
adr r5,rules
loop:
ldr r0,[r5],#4
cmp r0,#0
beq restore
"""+''.join(f'ldr r1,[r2,#{i}]\nldr r3,[r0,#{i}]\ncmp r1,r3\nbne loop\n' for i in [0,4,8,12,20,24])+"""
b #0x895178
restore:
ldr r0,=0x1b03dc4
ldr r3,[r0,#4]
pass:
b #0x8946d4
.balign 4
rules:
"""+''.join(f'.word {a:#x}\n' for a in excluded)+'.word 0\n.ltorg',A)
assert len(code)<=0x400 and not any(b[A:A+len(code)])
for f in (root/'G36b-lab/runs').glob('*/state.snap'):assert not any(mem(f)(A,len(code))),f
for d in json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json')):
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<A+len(code) and A<t+(d['rows']+1)*8)
for d in json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']:
 t=int(d['descriptor'],16);assert not(t<A+len(code) and A<t+32)
assert b[hook:hook+4]==asm('b #0x8946d4',hook)
x=bytearray(b);patch=[]
for a,z in [(A,code),(hook,asm(f'b #{A:#x}',hook))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m.update(target=H(x),scope=m['scope']+'; MY aliases of blackwhite/AE bracket/focus bracket retain no-added-touch child exclusion. Original category logic preserved.',excluded=excluded,patches=m['patches']+patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],len(code))
