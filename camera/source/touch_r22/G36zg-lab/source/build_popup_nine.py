"""Independent simulator LAB: precisely resolve known nine-row IQ popup primary/shadow layout disagreement.
No generic arbitration change; native row mapper and flags retained."""
from pathlib import Path
import hashlib,json,struct,tomllib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;x=r/'G36ze-lab';b=(x/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest()
assert H(b)=='854a333100ee1ee050568c5751e1ce40c5ae4a5fefc39e05c86e635b51bad59f'
rd=mem(x/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items']
fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
snapshots=['V26-color-start','V26-color-low','V27-sharp-start','V27-noise-start','V26-tone-start','V26-tone-highlight1','V26-tone-shadow','V24-white-start','V24-white-settle','V24-white-custom2','V24-dr-settle','Y22-grain-size-settle-native','setup-root','P18-language-popup']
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



for scene,d,id in [('V26-color-start',0x15510e4,0x16a),('V27-sharp-start',0x1550954,0x16b),('V27-noise-start',0x154c27c,0x16c)]:
 z=mem(r/'G36b-lab/runs'/scene/'state.snap')
 assert struct.unpack('<H',z(d+2,2))[0]==0 and struct.unpack('<I',z(d+28,4))[0]==id
 assert struct.unpack('<5I',z(0x1b03dc4,20))==(d,id,4,4,9)
# Only when prior primary classifier sees a popup and shadow is stale full.
# Retain primary edge, existing row origin/offset mapper and safety flags.
# Any other disagreement retains the old rejection.
add(0x899364,'bne #0x89febc')
code='''
cmp r8,#1
cmpeq r0,#0
bne #0x8993e4
movw r1,#400
cmp r9,r1
blo #0x8993e4
movw r1,#480
cmp r9,r1
bhi #0x8993e4
ldr r0,[r7,#16]
cmp r0,#9
bne #0x8993e4
ldr r0,[r7,#20]
cmp r0,#1
bhi #0x8993e4
movw r1,#0x12f8
movt r1,#0x361
ldr r1,[r1]
cmp r1,#9
bne #0x8993e4
ldr r0,[r7]
movw r1,#0x10e4
movt r1,#0x155
cmp r0,r1
beq #0x899370
movw r1,#0x0954
movt r1,#0x155
cmp r0,r1
beq #0x899370
movw r1,#0xc27c
movt r1,#0x154
cmp r0,r1
beq #0x899370
b #0x8993e4
'''
mapping,chunks=relocate(asm(code,0x200000),0x200000,[(0x89febc,68),(0x89a2c4,60),(0x89dc68,52)])

# Exact ordinary color current value OK verified by V27-color-current-confirm.
# Existing general same-row path arrives after popup classifier + row flags.
# Other descriptors must retain old rejection until independently proved.
add(0x897bc8,'b #0x89b754')
add(0x89b754,'''
movw r1,#0x10e4
movt r1,#0x155
cmp r4,r1
bne #0x8993e4
ldr r1,[r7,#16]
cmp r1,#9
moveq r8,#1
beq #0x89a59c
b #0x8993e4
''',True)
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact color/sharpness/high ISO 9-row popup: verified primary LCD popup vs stale shadow full; retains existing offset/flag mapper; unknown layouts reject; color only current-row native OK',chunks=chunks)
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],chunks)
