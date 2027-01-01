"""LAB precise native color/blue preview wheels and grain strength/size columns.
Native modes/descriptor IDs and row counts, actual LCD geometry, no global
type3/type4 or normal menu changes, original key/confirmation paths only."""
from pathlib import Path
import hashlib,json,struct,tomllib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;x=r/'G36x-lab';b=(x/'target.bin').read_bytes();H=lambda z:hashlib.sha256(z).hexdigest()
assert H(b)=='cba2ccc5f37b6a974141ae2e4e57e682feb2b263ff848a958669a886ce40f11f'
rd=mem(x/'runs/cold-bracket/state.snap');ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0]);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);patch=[]
tables=json.load(open(r/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(r/'G36c-lab/evidence/native-row-tree.json'))['items']
fixtures=tomllib.load(open(r/'G33-lab/source/valid-back.toml','rb'))['patch']
snapshots=['Y22-grain-native','Y22-grain-high-native','Y22-grain-size-native','Y22-grain-size-large-native','Y22-color-native','Y22-color-high-native','Y22-blue-native','Y22-grain-focus-left-native','V21-conn-usb-child-native','P18-language-popup','setup-root']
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
# Scope existing exact six + language; grain size native descriptor newly
# observed through physical RIGHT. Location 0x89e9f8 is last 8B in scope table.
assert struct.unpack('<8I',mem(r/'G36b-lab/runs/Y22-grain-size-native/state.snap')(0x1537a54,32))==(0x4007c,0xfb,3,0,0x1537a74,0x15379ac,0x15379c4,0x228)
add(0x89e8b8,'mov r1,#8')
add(0x89e9f8,struct.pack('<2I',0x1537a54,0x228),True)
# Confirm scope type3/4 only covers these four exact observed native nodes.
scopes=[0x1532c84,0x1533084,0x153798c,0x17d5370,0x15766a4,0x157eb64,0x1573f74,0x1537a54]
assert set(a for a in scopes if struct.unpack('<H',rd(a+2,2))[0] in (3,4))=={0x1532c84,0x1533084,0x153798c,0x1537a54}
code='''
@ Entry 1: exact scope known by caller; extend B012 horizontal BACK only.
cmp r1,#3
cmpne r1,#4
beq #0x896920
b #0x8969d8
@ Entry 2: after owner + descriptor/id + generation checks, non-USB.
ldrh r1,[r0,#2]
cmp r1,#3
beq color
cmp r1,#4
bne #0x89a5ec
ldr r10,[r7,#16]
cmp r10,#3
moveq r8,#1
beq common
cmp r10,#2
moveq r8,#2
beq common
b ignore
color:
mov r8,#0
ldr r10,[r7,#16]
cmp r10,#3
bne ignore
common:
movw r1,#0x12f8
movt r1,#0x361
ldr r1,[r1]
cmp r1,#8
bne ignore
ldr r9,[r7,#8]
cmp r9,r10
bhs ignore
ldr r0,[r4,#0x14]
ldr r2,[r4,#0x18]
cmp r0,#86
blo #0x8993e4
cmp r8,#0
beq color_xy
cmp r8,#1
beq grain_xy
@ Grain size: active right column; left selected box focuses strength.
movw r3,#261
cmp r0,r3
blo ignore
movw r3,#389
cmp r0,r3
bls focus_left
b right_wheel
grain_xy:
movw r3,#261
cmp r0,r3
blo ignore
movw r3,#389
cmp r0,r3
bls grain_wheel
movw r3,#715
cmp r0,r3
blo ignore
movw r3,#843
cmp r0,r3
bhi ignore
cmp r9,#2
beq ignore
@ Native RIGHT, while strong/weak selected and current size box tapped.
movw r3,#394
cmp r2,r3
blo ignore
movw r3,#461
cmp r2,r3
bhi ignore
mov r8,#0x3c
b #0x89a59c
focus_left:
movw r3,#394
cmp r2,r3
blo ignore
movw r3,#461
cmp r2,r3
bhi ignore
@ Native physical LEFT sender code 0x40 in exact trace, event7 in callee.
mov r8,#0x40
b #0x89a59c
right_wheel:
movw r3,#715
cmp r0,r3
blo ignore
movw r3,#843
cmp r0,r3
bhi ignore
grain_wheel:
movw r11,#394
mov r1,#77
mov r8,#67
b wheel
color_xy:
cmp r0,#736
blo ignore
cmp r0,#832
bhi ignore
movw r11,#349
mov r1,#80
mov r8,#70
wheel:
@ Selected row is always centered; row bands shift with current index.
mul r3,r9,r1
sub r11,r11,r3
mov r0,#0
row_loop:
cmp r0,r10
bhs ignore
cmp r2,r11
blo ignore
add r3,r11,r8
cmp r2,r3
bls mapped
add r11,r11,r1
add r0,r0,#1
b row_loop
mapped:
add r2,r7,#32
ldrb r3,[r2,r0]
cmp r3,#0
ldrbeq r3,[r2,r9]
cmpeq r3,#0
bne ignore
cmp r0,r9
moveq r8,#1
beq #0x89a59c
mov r8,#0
b #0x89939c
ignore:
@ Qualified known preview but wrong geometry: consume contact; leave preview.
b #0x899dc4
'''
mapping,chunks=relocate(asm(code,0x200000),0x200000,[(0x89bbcc,52),(0x899c54,36),(0x8979e8,52),(0x897a98,56),(0x897cb8,72),(0x899644,60),(0x8996c0,64),(0x8998a8,88),(0x89a2b4,76),(0x89bc38,72),(0x89e5b0,112)])
add(0x899bf4,f'b #{mapping[0x200000]:#x}')
add(0x896f54,f'bne #{mapping[0x200010]:#x}')
for d in tables:
 for k in ('table','value_table'):
  a=int(d[k],16);n=(d['rows']+1)*8;assert out[a:a+n]==b[a:a+n]
assert out[0x89aa68:0x89aa70]==b[0x89aa68:0x89aa70]
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB exact native preview wheels color/blue/grain strength-size; original native row/key operations',chunks=chunks,entry=hex(mapping[0x200010]))
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],chunks)
