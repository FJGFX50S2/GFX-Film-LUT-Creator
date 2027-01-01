"""LAB targeted 35-row language layout/mapping cap, no global increase."""
from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;q=r/'G36q-lab';b=(q/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)==json.load(open(q/'evidence/manifest.json'))['target']
cold=mem(r/'G36o-lab/runs/cold-bracket/state.snap')
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
def add(a,s,empty=False):
 n=bytes(ks.asm(s,a)[0]);old=b[a:a+len(n)];assert old==cold(a,len(n)),hex(a)
 if empty:
  assert not any(old)
  for d in json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json')):
   for k in ('table','value_table'):
    base=int(d[k],16);end=base+(d['rows']+1)*8
    assert not (base<a+len(n) and a<end),(hex(a),d)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
# Original native down/up reads flags[0..total-1] in 0x1f377f8/0x1f377fc,
# bounded by live context+24 minus one at 0x1f377a0/a4. The original
# language native run actually reaches index34, count=35. Limit special
# case to descriptor + exact count. Original caps retained elsewhere.
CAP=0x89a5c0
add(CAP,'''
cmp r7,#32
bxls lr
ldr r0,[r4]
movw r3,#0x3f74
movt r3,#0x157
cmp r0,r3
bne deny
cmp r7,#35
bxeq lr
deny:
cmp r7,#32
bx lr
''',True)
add(0x899474,f'bl #{CAP:#x}')
add(0x89b494,f'bl #{CAP:#x}')
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact 35-row language tap only; generic caps preserved; language native flags bounded by count, last row seen')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
