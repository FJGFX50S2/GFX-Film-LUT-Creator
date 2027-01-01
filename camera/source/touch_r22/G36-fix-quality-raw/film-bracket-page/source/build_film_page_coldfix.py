from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'film-bracket-diag/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='8e23d9835bda0318b594cc927bb90b7127ccc72e7967ef9c936fbf89933f5125'
pairs=[(0x1536074,0x241),(0x15364f4,0x242),(0x1536974,0x243)]
for a,i in pairs:assert struct.unpack_from('<H',b,a+2)[0]==10 and struct.unpack_from('<I',b,a+28)[0]==i and struct.unpack_from('<I',b,a+8)[0]==8
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','V24-white-settle','V26-color-low'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(ss)>=4
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
def put(a,code,cap=None,old=None):
 n=bytes(ks.asm(code,a)[0]);e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap and not any(o) and all(not any(s(a,len(n))) for s in ss),(hex(a),len(n),cap)
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32)
 else:
  i=next(cs.disasm(o,a));assert(i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()))
# Exact R15 diagnostic scope IDs 63..65 are the only new list contexts.
# B011: keep all existing owner/geometry/native paging checks.
A=0x8952bc
put(A,'''
push {r12,lr}
bl #0x89e170
pop {r12,lr}
cmp r0,#63
blo legacy
ldr r0,[r7,#16]
cmp r0,#21
beq #0x89ae98
legacy:
ldrh r0,[r1,#2]
b #0x89badc
''',cap=0x895300-A)
put(0x89ae94,f'bne #{A:#x}',old=('bne','#0x89badc'))
# B012: validated completed gesture packet includes end and start coordinates,
# allow only exact new lists; original earlier consumed-ID gate avoids double page.
B=0x89e3ec;B2=0x895c18;C=0x895b74;D=0x8957c4
put(B,f'''
movw r1,#0xb012
cmp r0,r1
bne #0x899de4
push {{r12,lr}}
bl #0x89e170
pop {{r12,lr}}
cmp r0,#63
blo #0x899de4
movw r7,#0x3dc4
movt r7,#0x1b0
ldr r0,[r7,#16]
cmp r0,#21
b #{B2:#x}
''',cap=0x89e420-B)
put(B2,f'''
bne #0x899de4
ldr r0,[r7,#8]
cmp r0,#21
bhs #0x899de4
ldr r6,[r4,#16]
cmp r6,#0
beq #0x899de4
add r0,r4,#20
ldmia r0,{{r0-r3}}
b #{C:#x}
''',cap=0x895c40-B2)
put(C,f'''
cmp r0,#144
cmphs r2,#144
blo #0x899de4
movw r5,#1007
cmp r0,r5
cmpls r2,r5
bhi #0x899de4
cmp r1,#101
cmphs r3,#101
blo #0x899de4
movw r5,#708
cmp r1,r5
cmpls r3,r5
bhi #0x899de4
b #{D:#x}
''',cap=0x895bc0-C)
put(D,'''
subs r0,r0,r2
rsbmi r0,r0,#0
subs r1,r1,r3
mov r11,#0
movpl r11,#1
rsbmi r1,r1,#0
cmp r1,#96
blo #0x899de4
cmp r1,r0,lsl #1
bls #0x899de4
b #0x89bea8
''',cap=0x895800-D)
put(0x89ae64,f'bne #{B:#x}',old=('bne','#0x899de4'))
m=dict(base=H(b),target=H(x),scope='R16 film bracket name exact scope: B011 raw owner vertical page and B012 completed vertical packet, both native adjacent page/top enabled selection. R15 tap OK BACK diagnostics retained.',pairs=pairs,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
