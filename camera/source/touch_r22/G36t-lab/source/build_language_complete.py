"""LAB precise language 35-row confirmation & vertical paging. All normal
0/8 and prior six special descriptors unchanged; no device/SD writes."""
from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;s=r/'G36s-lab';b=(s/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='314db45330f113e92242cbc4b0bd7da7c205a8e2c5486c3509d1903d32f2b8e8'
rd=mem(s/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
def add(a,s,empty=False):
 n=bytes(ks.asm(s,a)[0]);old=b[a:a+len(n)];assert old==rd(a,len(n)),hex(a)
 if empty:
  assert not any(old)
  for d in tables:
   for k in ('table','value_table'):
    base=int(d[k],16);end=base+(d['rows']+1)*8
    assert not (base<a+len(n) and a<end),(hex(a),d)
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
# Current row, after exact raw click+geometry+flags. Native OK: confirms
# current default Chinese and returns exact same parent screen as physical OK.
add(0x897774,'b #0x897dc0')
add(0x897dc0,'''
ldr r4,[r7]
movw r1,#0x3f74
movt r1,#0x157
cmp r4,r1
moveq r8,#1
beq #0x89a59c
b #0x897778
''',True)
# After existing B011 event and scope qualification: language is the ONLY
# type10 descriptor accepted by exact scope. Preserve ordinary 0/8 route.
add(0x89ae94,'bne #0x89badc')
add(0x89badc,'''
cmp r0,#10
bne #0x899de4
ldr r0,[r7,#16]
cmp r0,#35
bne #0x899de4
movw r0,#0x12f8
movt r0,#0x361
ldr r0,[r0]
b #0x899dec
''',True)
add(0x899dec,'cmp r0,#9; bne #0x899de4; b #0x89ae98',True)
# 32 count cap stays for all other descriptors.
add(0x89ada4,'bhi #0x897bcc')
add(0x897bcc,'''
cmp sl,#35
bne #0x899de4
ldrh r0,[r1,#2]
cmp r0,#10
beq #0x89ada8
b #0x899de4
''',True)
# Both endpoints checked by original geometry. Fixed full-width only for
# qualified language; all other cases use prior published buffer classifier.
add(0x89adf8,'b #0x899420')
add(0x899420,'''
ldr r0,[r7]
ldrh r0,[r0,#2]
cmp r0,#10
moveq r8,#0
beq #0x89b970
movw r0,#0xcaf4
b #0x89adfc
''',True)
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n],d
assert b[0x89aa68:0x89aa70]==out[0x89aa68:0x89aa70]==struct.pack('<2I',0x7ffffffe,0)
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact language confirm and vertical; native 275 table preservation')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
