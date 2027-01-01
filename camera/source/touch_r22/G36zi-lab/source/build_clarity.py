"""Independent simulator LAB: exact clarity preview single vertical scale.
Only native track selection and BACK; no implicit confirmation."""
from pathlib import Path
import hashlib,json,struct,tomllib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;x=r/'G36zh-lab';b=(x/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest()
assert H(b)=='879852475c83fe361001749792975e40fd70e46bf9fbca7065afaf5c3a427c4d'
rd=mem(x/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items']
fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
snapshots=['V28-clarity-start','V28-clarity-plus2','V26-color-start','V26-color-low','V27-sharp-start','V27-noise-start','V26-tone-start','V26-tone-highlight1','V26-tone-shadow','V24-white-start','V24-white-settle','V24-white-custom2','V24-dr-settle','Y22-grain-size-settle-native','setup-root','P18-language-popup']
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





d=0x1532f64;id=0x16d
for scene,idx in [('V28-clarity-start',5),('V28-clarity-plus2',3)]:
 z=mem(r/'G36b-lab/runs'/scene/'state.snap')
 assert struct.unpack('<H',z(d+2,2))[0]==5 and struct.unpack('<I',z(d+28,4))[0]==id
 assert struct.unpack('<5I',z(0x1b03dc4,20))==(d,id,idx,idx,11)
# Admit exact clarity on existing tone shadow descriptor miss. Existing scope
# already checked descriptor/id consistency, all other type5 stay denied.
add(0x89a9d0,'bne #0x89a9e4')
add(0x89a9e4,'''
movw r0,#0x2f64
movt r0,#0x153
cmp r2,r0
beq #0x89e980
b #0x89e978
''',True)
# Existing exact scope also gates horizontal B012, expand to type5 now only
# admitted clarity. All unknown type5 descriptors still forbidden.
add(0x89bbd8,'b #0x89ad1c')
add(0x89ad1c,'''
cmp r1,#5
beq #0x896920
b #0x8969d8
''',True)
# Route after tone exact descriptor checks, retain original fallback.
add(0x89e704,'b #0x89a354')
code='''
movw r1,#0x2f64
movt r1,#0x153
cmp r0,r1
beq clarity
ldrh r1,[r0,#2]
b #0x89bbe0
clarity:
ldr r10,[r7,#16]
cmp r10,#11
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
cmp r0,#136
blo #0x89a2c0
cmp r0,#168
bhi #0x89a2c0
cmp r2,#120
blo #0x89a2c0
movw r3,#647
cmp r2,r3
bhi #0x89a2c0
sub r2,r2,#120
mov r0,#0
loop:
cmp r0,r10
bhs #0x89a2c0
cmp r2,#48
blo done
sub r2,r2,#48
add r0,r0,#1
b loop
done:
cmp r0,r9
beq #0x89a2c0
b #0x8998dc
'''
mapping,chunks=relocate(asm(code,0x200000),0x200000,[(0x89a354,48),(0x899ed0,48),(0x899714,44),(0x89b11c,40),(0x89b0ec,40)])
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact clarity type5 eleven position native track mapping; same-row no commit; original BACK',chunks=chunks)
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],chunks)
