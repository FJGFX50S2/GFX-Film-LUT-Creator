"""LAB exact USB power explanatory sheet geometry and horizontal BACK.
No generic type11 handling: the scope already accepts only the exact known
USB type11 descriptor. No settings writes or firmware packaging."""
from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;u=r/'G36u-lab';b=(u/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='f905f8fba887be15fd7abe87af4f0b4b8505147464515129a2c55e408ce6cb7d'
rd=mem(u/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
# Original table six special list includes USB 0x157eb64 and no other type11.
scopes=[0x1532c84,0x1533084,0x153798c,0x17d5370,0x15766a4,0x157eb64,0x1573f74]
assert [a for a in scopes if struct.unpack('<H',rd(a+2,2))[0]==11]==[0x157eb64]
def add(a,s,empty=False):
 n=bytes(ks.asm(s,a)[0]);old=b[a:a+len(n)];assert old==rd(a,len(n)),hex(a)
 if empty:
  assert not any(old),(hex(a),len(n))
  for d in tables:
   for k in ('table','value_table'):
    start=int(d[k],16);end=start+(d['rows']+1)*8
    assert not(start<a+len(n) and a<end),(hex(a),d)
  for scene in ['V21-conn-usb-child-native','V21-conn-usb-off-native','V21-save-row4-child-native','setup-root','P18-language-popup']:
   assert not any(mem(r/'G36b-lab/runs'/scene/'state.snap')(a,len(n))),scene
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
# Following original raw owner/scope/descriptor/id and generation checks.
# Two observed native highlight bands: y178..244 and y254..321. Explanatory
# footer and all other rows excluded. LCD active mode8 and count2 required.
add(0x8976d8,'bne #0x896f48')
add(0x896f48,'''
movw r1,#0xeb64
movt r1,#0x157
cmp r0,r1
bne #0x89a5ec
ldr r1,[r7,#16]
cmp r1,#2
bne #0x8993e4
movw r1,#0x12f8
movt r1,#0x361
ldr r1,[r1]
cmp r1,#8
bne #0x8993e4
ldr r1,[r4,#0x14]
cmp r1,#144
blo #0x8993e4
movw r2,#1007
cmp r1,r2
bhi #0x8993e4
ldr r2,[r4,#0x18]
cmp r2,#178
blo #0x8993e4
cmp r2,#244
movls r0,#0
bls #0x89cb04
cmp r2,#254
blo #0x8993e4
movw r1,#321
cmp r2,r1
bhi #0x8993e4
mov r0,#1
b #0x89cb04
''',True)
add(0x89cb04,'''
ldr r1,[r7,#8]
cmp r1,#2
bhs #0x8993e4
add r2,r7,#32
ldrb r3,[r2,r0]
cmp r3,#0
ldrbeq r3,[r2,r1]
cmpeq r3,#0
bne #0x8993e4
mov r8,#0
b #0x89939c
''',True)
# Existing B012 scope already rejects all other type11 descriptors; add only
# this USB native special, no broad unsupported types.
add(0x899be4,'cmp r1,#10; beq #0x896920; cmp r1,#11; beq #0x896920; b #0x8969d8')
# W cold run proved 11 bytes at old 0x89d484 are dynamically reset.
# Relocated exact first 124-byte chunk into 0x896f48 after the 200B raw fixture.
# Same-row confirmed by stock physical OK for these two safe exact leaves.
add(0x897dd8,'b #0x896fc4')
add(0x896fc4,'''
movw r1,#0xeb64
movt r1,#0x157
cmp r4,r1
movw r1,#0xd2c4
movt r1,#0x157
cmpne r4,r1
bne #0x897778
ldr r1,[r7,#16]
cmp r1,#2
moveq r8,#1
beq #0x89a59c
b #0x8993e4
''',True)
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact USB special geometry/BACK relocated after cold conflict; exact USB and movie slot current-row native OK')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
