"""Independent LAB, qualified completed B012 ordinary horizontal swipe fallback.
Preserve original B011 motion path, G35B scope and original native BACK dispatch.
No firmware packaging or physical-device writes."""
from pathlib import Path
import json,hashlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;g=r/'G36i-lab';b=(g/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)==json.load(open(g/'evidence/manifest.json'))['target']
rd=mem(g/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);patch=[]
def add(a,s,blank=False):
 n=bytes(ks.asm(s,a)[0]);o=b[a:a+len(n)];assert rd(a,len(n))==o
 if blank:assert not any(o)
 patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
# Only B012 gets new qualification. Existing B011 condition then original fallthrough unchanged.
add(0x89691c,'bne #0x899bac')
add(0x899bac,'''
movw r1,#0xb012
cmp r0,r1
bne #0x8969d8
bl #0x89e814
cmp r0,#1
bne #0x8969d8
movw r1,#0x3dc4
movt r1,#0x1b0
ldr r1,[r1]
ldrh r1,[r1,#2]
cmp r1,#0
cmpne r1,#8
bne #0x8969d8
b #0x896920
''',True)
out=bytearray(b)
for q in patch:
 a=q['address'];n=bytes.fromhex(q['patched_hex']);out[a:a+len(n)]=n
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB B012 completed ordinary horizontal BACK fallback; same original B011 geometry/owner/consumption')
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
