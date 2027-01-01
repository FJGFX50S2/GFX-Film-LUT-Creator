"""Scoped LAB confirmation only for observed AF orientation list (not camera files)."""
from pathlib import Path
import hashlib,json,tomllib,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;prior=r/'G36zi-lab';b=(prior/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest();assert H(b)=='e69c0f2bf5bc792afb6ad33ec7168b8cd575f0d855ed4ea18d4206c80d8a552d'
rd=mem(prior/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items'];fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
# Original native confirmation was actually observed; both precondition and parent state match.
a=r/'G36b-lab/runs/W32-af-on/state.snap';z=mem(a);assert struct.unpack('<5I',z(0x1b03dc4,20))==(0x155465c,0x177,2,2,3);assert struct.unpack('<I',z(0x36112f8,4))[0]==9
j=json.load(open(r/'G36b-lab/runs/W32-af-confirm/result.json'));assert j['context'][:3]==['0x1534884','0x5f','0x2'] and j['key_sequence']=='o'
scenes=['W32-af-on','W32-af-start','W32-longexpo-start','W32-longexpo-settle','af-mode','V28-clarity-back','V26-color-low','V24-white-settle','setup-root','iq-quality-G3','Y22-grain-size-settle-native']
def add(a,s,empty=False):
 n=bytes(ks.asm(s,a)[0]);old=b[a:a+len(n)];assert rd(a,len(n))==old,hex(a)
 if empty:
  assert not any(old)
  for d in tables:
   for k in ('table','value_table'):
    x=int(d[k],16);assert not(x<a+len(n) and a<x+(d['rows']+1)*8),d
  for d in tree:
   x=int(d['descriptor'],16);assert not(x<a+len(n) and a<x+32),d
  for q in fixtures:
   x=q['address'];assert not(x<a+len(n) and a<x+len(bytes.fromhex(q['patched_hex']))),q
  for scene in scenes:assert not any(mem(r/'G36b-lab/runs'/scene/'state.snap')(a,len(n))),scene
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
add(0x899e34,'b #0x897ddc')
# Existing native row mapper/owner checks already passed and selected row equals target. Keep whitelist exact.
add(0x897ddc,'''movw r1,#0x465c
movt r1,#0x155
cmp r4,r1
bne #0x8993e4
ldr r1,[r7,#0x10]
cmp r1,#3
moveq r8,#1
beq #0x89a59c
b #0x8993e4''',True)
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps({'base':H(b),'target':H(out),'patches':patch,'scope':'Exact native AF orientation same-row OK, count3; preserve all other protection'},indent=2));print(H(out))
