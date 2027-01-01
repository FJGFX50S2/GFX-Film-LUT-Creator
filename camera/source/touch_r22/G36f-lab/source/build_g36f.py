"""Independent exact ordinary popup extension; AF and flash stock OK behavior
measured in simulator. No packaging, no changes to special selectors."""
from pathlib import Path
import hashlib,json
from recover_snapshot_memory import mem
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
p=Path(__file__).resolve().parents[1];r=p.parent;e=r/'G36e-lab';b=(e/'target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest();assert H(b)==json.load(open(e/'evidence/manifest.json'))['target']
rd=mem(r/'G36d-lab/runs/cold-bracket/state.snap');k=Ks(KS_ARCH_ARM,KS_MODE_ARM);patch=[]
def add(a,s,maxlen=None):
 n=bytes(k.asm(s,a)[0]);o=b[a:a+len(n)];assert rd(a,len(n))==o
 if maxlen:assert len(n)<=maxlen and not any(o)
 patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
add(0x897798,'bne #0x897bac')
add(0x897bac,"""
movw r1,#0xff0c
movt r1,#0x152
cmp r4,r1
movw r1,#0x5b2c
movt r1,#0x150
cmpne r4,r1
beq #0x89779c
b #0x8993e4
""",84)
add(0x899410,'bne #0x897d98')
add(0x897d98,"""
movw r1,#0xff0c
movt r1,#0x152
cmp r0,r1
movw r1,#0x5b2c
movt r1,#0x150
cmpne r0,r1
bne #0x8993e4
mov r8,#1
mov r9,#432
b #0x899378
""",104)
out=bytearray(b)
for q in patch:
 a=q['address'];n=bytes.fromhex(q['patched_hex']);out[a:a+len(n)]=n
(p/'target.bin').write_bytes(out);m=dict(base=H(b),target=H(out),patches=patch,scope='LAB two exact ordinary native confirmed popup extensions')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
