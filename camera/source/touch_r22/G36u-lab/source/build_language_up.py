"""LAB exact special-language previous-page jump. Native physical UP uses
0x1f31100(event=5,command=0xb7,count=1); grouped count8 leaves LCD stale.
Try same native one-step call repeatedly in the scoped prior-page action
and preserve existing final queued native UP, all other navigation unchanged."""
from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;t=r/'G36t-lab';b=(t/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='4c14fba76e715226e4c6964b7a208a710ce6bb3fe81121627b6352d9945cf843'
rd=mem(t/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
def add(a,s,empty=False):
 n=bytes(ks.asm(s,a)[0]);old=b[a:a+len(n)];assert old==rd(a,len(n)),hex(a)
 if empty:
  assert not any(old)
  for d in tables:
   for k in ('table','value_table'):
    base=int(d[k],16);end=base+(d['rows']+1)*8
    assert not(base<a+len(n) and a<end),(hex(a),d)
  for scene in ['P18-language-popup','Q19-language-last-native','T20-language-page1-native','setup-root']:
   assert not any(mem(r/'G36b-lab/runs'/scene/'state.snap')(a,len(n))),scene
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
E=0x89cf80
add(0x898dac,f'bl #{E:#x}')
# Called with r7 context, r5 target, r9 current by existing cross-row sender;
# all 0/8, other language directions and intra-page moves go stock group call.
# r12 original flags saved by caller at 0x898da8, r3 is 0 by established callsite.
add(E,'''
cmp r0,#5
bne orig
ldr r3,[r7]
movw r12,#0x3f74
movt r12,#0x157
cmp r3,r12
mov r3,#0
bne orig
bic r3,r5,#7
bic r12,r9,#7
cmp r3,r12
mov r3,#0
beq orig
push {r4-r8,lr}
mov r4,r0
mov r5,r1
mov r6,r2
loop:
mov r0,r4
mov r1,r5
mov r2,#1
mov r3,#0
bl #0x1f31100
cmp r0,#1
bne done
subs r6,r6,#1
bne loop
done:
pop {r4-r8,pc}
orig:
b #0x1f31100
''',True)
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n],d
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB precise native count1 loop only language upward across page')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
