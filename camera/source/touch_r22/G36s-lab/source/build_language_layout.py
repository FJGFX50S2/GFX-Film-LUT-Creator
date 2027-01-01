"""LAB exact language fixed fullscreen row geometry after native owner checks.
Native LCD and two cached drawing buffers can differ; no global layout fallback."""
from pathlib import Path
import hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;q=r/'G36r-lab';b=(q/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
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
# After raw contact scope, ownership, descriptor/id and generation checks.
# This exact page has full fixed 8-row pages as measured on native LCD 2/3/5.
# Accept only live normal menu mode 9 and 35 rows, so stale transition can't
# dispatch this exception. The rowmapper still checks bounds/flags/gaps.
add(0x898ff8,'b #0x8976c8')
add(0x8976c8,'''
ldr r0,[r7]
movw r1,#0x3f74
movt r1,#0x157
cmp r0,r1
bne #0x89a5ec
ldr r1,[r7,#16]
cmp r1,#35
bne #0x8993e4
movw r1,#0x12f8
movt r1,#0x361
ldr r1,[r1]
cmp r1,#9
bne #0x8993e4
b #0x89746c
''',True)
add(0x89746c,'mov r8,#0; b #0x899378',True)
add(0x89a5ec,'movw r0,#0xcaf4; b #0x898ffc',True)
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact stable language full-screen 8 visible rows after native raw owner; original framebuffer checks for others')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
