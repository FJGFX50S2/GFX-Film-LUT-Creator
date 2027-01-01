"""Independent simulator LAB: exact dual tone-curve scales, focus/selection/BACK only.
No broad type4 expansion or commit."""
from pathlib import Path
import hashlib,json,struct,tomllib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;x=r/'G36zd-lab';b=(x/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest()
assert H(b)=='60742d449694eb40b4a8121a973484197fdffbb7345c2ab3df33e78f0127576d'
rd=mem(x/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items']
fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
snapshots=['V26-tone-start','V26-tone-highlight1','V26-tone-shadow','V24-white-start','V24-white-settle','V24-white-custom2','V24-dr-settle','Y22-grain-size-settle-native','setup-root','P18-language-popup']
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


for scene,d,id in [('V26-tone-start',0x15381dc,0x22b),('V26-tone-shadow',0x1550494,0x22c)]:
 z=mem(r/'G36b-lab/runs'/scene/'state.snap')
 assert struct.unpack('<H',z(d+2,2))[0]==4 and struct.unpack('<I',z(d+28,4))[0]==id
 assert struct.unpack('<5I',z(0x1b03dc4,20))[:2]==(d,id)
 assert struct.unpack('<I',z(0x1b03dd4,4))[0]==13
# Existing WB exact special miss -> exact two tone child descriptors/IDs, not parent.
add(0x89bc4c,'b #0x89bc50')
scope='''
movw r0,#0x81dc
movt r0,#0x153
cmp r2,r0
bne shadow
movw r1,#0x22b
cmp r3,r1
beq #0x89e980
b #0x89e978
shadow:
movw r0,#0x0494
movt r0,#0x155
cmp r2,r0
bne #0x89e978
movw r1,#0x22c
cmp r3,r1
beq #0x89e980
b #0x89e978
'''
mapping,chunks=relocate(asm(scope,0x200000),0x200000,[(0x89bc50,48),(0x89a9d0,48)])
# Raw B00F after existing exact scope + owner/id/generation. Other admitted
# types resume displaced ldrh type and existing comparisons. Tone only.
add(0x89bbdc,'b #0x89e6e0')
code='''
ldr r1,[r7,#4]
movw r2,#0x22b
cmp r1,r2
moveq r8,#0
beq tone
movw r2,#0x22c
cmp r1,r2
moveq r8,#1
beq tone
ldrh r1,[r0,#2]
b #0x89bbe0
tone:
ldr r10,[r7,#16]
cmp r10,#13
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
cmp r8,#0
bne shadow
@ focused highlight scale x144..205, opposite box x574..670
cmp r0,#144
blo #0x89a2c0
cmp r0,#205
bls scale
movw r3,#574
cmp r0,r3
blo #0x89a2c0
movw r3,#670
cmp r0,r3
bhi #0x89a2c0
mov r8,#0x3c
b focus
shadow:
@ focused shadow scale x500..556, opposite box x218..314
cmp r0,#218
blo #0x89a2c0
movw r3,#314
cmp r0,r3
movls r8,#0x40
bls focus
cmp r0,#500
blo #0x89a2c0
movw r3,#556
cmp r0,r3
bhi #0x89a2c0
b scale
focus:
movw r3,#357
cmp r2,r3
blo #0x89a2c0
movw r3,#411
cmp r2,r3
bhi #0x89a2c0
b #0x89a59c
scale:
cmp r2,#221
blo #0x89a2c0
movw r3,#469
cmp r2,r3
bhi #0x89a2c0
sub r2,r2,#221
mov r0,#0
loop:
cmp r0,r10
bhs #0x89a2c0
cmp r2,#19
blo done
sub r2,r2,#19
add r0,r0,#1
b loop
done:
cmp r0,r9
beq #0x89a2c0
b #0x8998dc
'''
m2,c2=relocate(asm(code,0x200000),0x200000,[(0x89e6e0,64),(0x89b7c8,56),(0x89ee04,52),(0x89eba8,52),(0x89a24c,52),(0x89b410,48),(0x89a354,48),(0x899ed0,48)])
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact tone child scope, independent 13-step highlight/shadow scales, native focus switching and BACK; no commit',chunks=chunks+c2)
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],chunks+c2)
