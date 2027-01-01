"""Independent simulator LAB: exact white-balance wheel, only highlighter and BACK.
No broad type3 expansion; no current-row confirmation or custom WB acquisition."""
from pathlib import Path
import hashlib,json,struct,tomllib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;x=r/'G36zb-lab';b=(x/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest()
assert H(b)=='42c090d3b766cf8f7bb7401e2a69ddef4c95a0130c25a3f86c4f50d1122bddeb'
rd=mem(x/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items']
fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
snapshots=['V24-white-start','V24-white-settle','V24-white-custom2','V24-dr-settle','Y22-grain-size-settle-native','setup-root','P18-language-popup']
def add(a,n,empty=False):
 if isinstance(n,str):n=asm(n,a)
 orig=b[a:a+len(n)];assert orig==rd(a,len(n)),hex(a)
 if empty:
  assert not any(orig),(hex(a),len(n))
  for d in tables:
   for k in ('table','value_table'):
    start=int(d[k],16);end=start+(d['rows']+1)*8;assert not(start<a+len(n) and a<end),(hex(a),d)
  for d in tree:
   start=int(d['descriptor'],16);assert not(start<a+len(n) and a<start+32),(hex(a),d)
  for q in fixtures:
   start=q['address'];end=start+len(bytes.fromhex(q['patched_hex']));assert not(start<a+len(n) and a<end),(hex(a),q['reason'])
  for scene in snapshots:assert not any(mem(r/'G36b-lab/runs'/scene/'state.snap')(a,len(n))),(hex(a),scene)
 assert all(a+len(n)<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=orig.hex(),patched_hex=n.hex()))
def armbranch(w,dest,target):
 delta=target-dest-8;assert delta%4==0 and -(1<<25)<=delta<(1<<25)
 return struct.pack('<I',(w&0xff000000)|((delta//4)&0xffffff))
def relocate(code,origin,caves):
 ins=list(cs.disasm(code,origin));assert len(ins)*4==len(code)
 chunks=[];remaining=len(code);pos=0;mapping={}
 for a,cap in caves:
  if not remaining:break
  n=remaining if remaining<=cap else (cap-4)&~3
  assert n>0
  chunks.append((a,pos,n));mapping.update({origin+pos+i:a+i for i in range(0,n,4)})
  remaining-=n;pos+=n
 assert remaining==0,remaining
 for idx,(a,pos,n) in enumerate(chunks):
  z=bytearray(code[pos:pos+n])
  for off in range(0,n,4):
   i=ins[(pos+off)//4];w=struct.unpack_from('<I',code,pos+off)[0]
   if (w&0x0e000000)==0x0a000000:
    target=int(i.op_str[1:],0);z[off:off+4]=armbranch(w,a+off,mapping.get(target,target))
   else:assert '[pc' not in i.op_str and not i.op_str.startswith('pc,'),i.op_str
  if idx+1<len(chunks):z.extend(armbranch(0xea000000,a+n,chunks[idx+1][0]))
  add(a,bytes(z),True)
 return mapping,chunks

# Exact native descriptor/id and independent runtime row count proof
wb=mem(r/'G36b-lab/runs/V24-white-settle/state.snap')
assert struct.unpack('<H',wb(0x1554d6e,2))[0]==3
assert struct.unpack('<I',wb(0x1554d88,4))[0]==0x168
assert struct.unpack('<4I',wb(0x1b03dc4,16))==(0x1554d6c,0x168,1,1)
assert struct.unpack('<I',wb(0x1b03dd4,4))[0]==14
# At existing exact-table miss, only new exact WB may pass. Other types unchanged.
add(0x89e8d4,'b #0x89bc38')
add(0x89bc38,'''
movw r0,#0x4d6c
movt r0,#0x155
cmp r2,r0
cmpeq r3,#0x168
beq #0x89e980
b #0x89e978
''',True)
# Existing type3 mapper route; preserve displaced instruction for all other
# admitted descriptors. WB special selection only; original BACK already scope-checked.
add(0x899c68,'b #0x89b840')
code='''
movw r1,#0x4d6c
movt r1,#0x155
cmp r0,r1
beq wb
mov r8,#0
b #0x899c6c
wb:
ldr r10,[r7,#16]
cmp r10,#14
bne #0x89a2c0
movw r1,#0x12f8
movt r1,#0x361
ldr r1,[r1]
cmp r1,#8
cmpne r1,#15
bne #0x89a2c0
ldr r9,[r7,#8]
cmp r9,r10
bhs #0x89a2c0
ldr r0,[r4,#0x14]
ldr r2,[r4,#0x18]
cmp r0,#752
blo #0x89a2c0
cmp r0,#832
bhi #0x89a2c0
cmp r2,#44
blo #0x89a2c0
movw r3,#724
cmp r2,r3
bhi #0x89a2c0
mov r1,#80
mla r2,r9,r1,r2
movw r3,#349
subs r2,r2,r3
bmi #0x89a2c0
mov r0,#0
loop:
cmp r0,r10
bhs #0x89a2c0
cmp r2,#80
blo band
sub r2,r2,#80
add r0,r0,#1
b loop
band:
cmp r2,#70
bhi #0x89a2c0
cmp r0,r9
beq #0x89a2c0
b #0x8998dc
'''
mapping,chunks=relocate(asm(code,0x200000),0x200000,[(0x89b840,64),(0x899cc0,64),(0x89b8bc,68),(0x89ddfc,68)])
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact WB scope, visible row highlight only, current row consumed without confirmation; native BACK; all other existing behavior unchanged',chunks=chunks)
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],chunks)
