"""R10 shooting-settings diagnostic only; extend exact R9 scope, preserve IQ AF and proven film bracket."""
from pathlib import Path
import hashlib,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'af-five-confirm/target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='d426359edb19a8037ea78941d0d68da81863342eecec1dc07e4644d0f61b7d6c'
x=bytearray(b);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items'];tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
shoot=[d for d in tree if d['categories']==['SHOOT'] and d['depth']>0 and d['descriptor']!='0x1536ce4']
assert len(shoot)==35 and shoot[0]['descriptor']=='0x154fe14' and shoot[0]['id']=='0x188' and shoot[0]['type']==0 and shoot[0]['row_count']==3
keys=[]
for d in shoot:
 a=int(d['descriptor'],16);i=int(d['id'],16)
 assert 0x1500000<=a<0x1600000 and a%4==0 and 0<=i<0x1000
 keys.append(((a-0x1500000)>>2)|(i<<20))
assert len(set(keys))==len(keys)
tab='\n'.join(f'.word {k:#x}' for k in keys)
A=0x894ff4
code=bytes(ks.asm(f'''
ldr r4,=0x1500000
subs r4,r1,r4
blo no
cmp r4,#0x100000
bhs no
tst r4,#3
bne no
cmp r2,#0x1000
bhs no
lsr r4,r4,#2
orr r4,r4,r2,lsl #20
adr r3,table
mov r0,#28
loop:
ldr lr,[r3],#4
cmp r4,lr
beq done
add r0,r0,#1
cmp r0,#{28+len(keys)}
blo loop
no:
mov r0,#0
done:
b #0x89532c
.ltorg
.balign 4
table:
{tab}
''',A)[0])
e=A+len(code);assert len(code)<=256 and not any(b[A:e])
scenes=['iq-quality-G3','setup-root','af-mode','cold-bracket','V24-white-settle','V26-color-low','V31-af-mode-single']
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in scenes if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(ss)>=4 and all(not any(s(A,len(code))) for s in ss)
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<e and A<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<e and A<t+32)
patch=[]
def put(a,v):
 old=b[a:a+len(v)];x[a:a+len(v)]=v;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=v.hex()))
put(A,code);at=0x895328;i=next(cs.disasm(b[at:at+4],at));assert (i.mnemonic,i.op_str)==('mov','r0, #0')
put(at,bytes(ks.asm(f'b #{A:#x}',at)[0]))
m=dict(base=H(b),target=H(x),scope='35 exact shooting descendants; exclude root and previously passed film bracket; R9 IQ AF and all input logic byte-preserved; R7 short-code observer extended only; unknown layout target E',patches=patch,shoot_scope=shoot)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
