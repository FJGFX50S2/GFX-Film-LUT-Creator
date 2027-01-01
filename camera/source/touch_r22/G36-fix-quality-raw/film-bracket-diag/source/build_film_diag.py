from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'film-bracket-deep/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='9a38e11d5b366adac018aea5900a62d6d465641f996a2a7b70935158909485b3'
pairs=[(0x1536074,0x241),(0x15364f4,0x242),(0x1536974,0x243)]
for a,i in pairs:assert struct.unpack_from('<H',b,a+2)[0]==10 and struct.unpack_from('<I',b,a+28)[0]==i
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','V24-white-settle','V26-color-low'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(ss)>=4
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
def put(a,n,cap=None,old=None):
 e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap and not any(o) and all(not any(s(a,len(n))) for s in ss),(hex(a),len(n),cap)
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32)
 elif old:
  i=next(cs.disasm(o,a));assert (i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
asm=lambda s,a:bytes(ks.asm(s,a)[0])
# Old R10 scope IDs 28..62 unchanged; append three exact pairs 63..65.
T=0x8950d8;put(T,b''.join(struct.pack('<I',((a-0x1500000)>>2)|(i<<20)) for a,i in pairs),cap=0x895100-T)
put(0x895038,asm('cmp r0,#66',0x895038),old=('cmp','r0, #0x3f'))
# Type10 names: visible screen row index 0..7; geometry from actual native LCD.
A=0x895bd4
put(A,asm('''
cmp r6,#63
blo legacy
mov r7,#14
ldr r1,[r4,#0x14]
ldr r2,[r4,#0x18]
cmp r1,#144
movlo r7,#15
blo #0x896f24
movw r0,#1007
cmp r1,r0
bhi #0x896f24
mov r0,#101
mov r8,#8
mov r3,#0
b #0x896ef8
legacy:
cmp r6,#3
b #0x895484
''',A),cap=0x895c40-A)
put(0x895480,asm(f'b #{A:#x}',0x895480),old=('cmp','r6, #3'))
# Sender-only movement/gesture diagnostics. T=direction only with actual matched raw owner,
# else E. Mode and actual row drawn exactly as existing observer.
G=0x89aa70
put(G,asm('''
sub r1,r0,#0xb000
sub r1,r1,#17
cmp r1,#1
bhi #0x896f34
add r5,r1,#5
bl #0x89e170
cmp r0,#63
blo #0x896f34
mov r6,r0
mov r7,#14
ldr r0,=0x89d40c
ldr r1,[r0]
cmp r1,#1
bne #0x896f24
ldr r1,[r0,#12]
ldr r2,[r4,#16]
cmp r1,r2
bne #0x896f24
ldr r1,[r0,#20]
ldr r0,[r0,#16]
ldr r2,[r4,#20]
ldr r3,[r4,#24]
sub r2,r2,r0
sub r3,r3,r1
movs r0,r2
rsbmi r0,r0,#0
movs r1,r3
rsbmi r1,r1,#0
cmp r1,r0
movhi r2,r3
movhi r7,#12
movls r7,#10
cmp r2,#0
addpl r7,r7,#1
b #0x896f24
.ltorg
''',G),cap=0x89ab00-G)
put(0x896e74,asm(f'bne #{G:#x}',0x896e74),old=('bne','#0x896f34'))
m=dict(base=H(b),target=H(x),scope='R15 diagnostic only exact film bracketing child names 63..65; B00F sender/receiver stage, B011/B012 sender stage with raw-owner direction; visible row 0..7; other behavior unchanged',pairs=pairs,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(v['address']),len(bytes.fromhex(v['patched_hex']))) for v in patch])
