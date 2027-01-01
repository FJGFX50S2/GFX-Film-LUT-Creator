"""R12: extend already verified exact two-row menu guard by three shooting entries only."""
from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];prior=p.parent/'selftimer-fix'
b=(prior/'target.bin').read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='341c65297bcb7e2004dbd70d159814472ab94f1c16023dce4857ec2560b17722'
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items'];tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
pairs=[(0x154fc0c,0x189),(0x154fdd4,0x18a),(0x153aff4,0x18c)]
for a,i in pairs:
 d=next(q for q in tree if int(q['descriptor'],16)==a);assert (int(d['id'],16),d['type'],d['row_count'],d['categories'])==(i,0,2,['SHOOT'])
d=next(q for q in tree if q['descriptor']=='0x154fa5c');assert [int(d['rows'][k]['child'],16) for k in [1,2,4]]==[a for a,i in pairs]
x=bytearray(b);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);patch=[]
T=0x895ea4;M=0x895ec4;hook=0x895de0
old=json.load(open(p.parent/'af-five-confirm/evidence/manifest.json'));assert b[0x895e7c:T]==bytes.fromhex(old['patches'][0]['patched_hex'])[-48:-8]
tab=b''.join(struct.pack('<II',a,i) for a,i in pairs)+bytes(8);assert len(tab)==32 and T+len(tab)==M
# Existing R9 mode9/B remains unchanged. Only new verified two-row shooting IDs additionally accept mode15.
extra=bytes(ks.asm('''
cmp r1,#15
bne #0x895e6c
ldr r1,[r7,#4]
movw r2,#0x189
cmp r1,r2
addne r2,r2,#1
cmpne r1,r2
addne r2,r2,#2
cmpne r1,r2
beq #0x895de4
b #0x895e6c
''',M)[0])
end=M+len(extra);assert end<=0x895ef4 and not any(b[T:end])
ss=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in ['iq-quality-G3','setup-root','af-mode','cold-bracket','V24-white-settle','V26-color-low','V31-af-mode-single'] if (root/'G36b-lab/runs'/s/'state.snap').exists()]
assert len(ss)>=4 and all(not any(s(T,end-T)) for s in ss)
for d in tables:
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<end and T<t+(d['rows']+1)*8)
for d in tree:
 t=int(d['descriptor'],16);assert not(t<end and T<t+32)
def put(a,v):
 o=b[a:a+len(v)];x[a:a+len(v)]=v;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=v.hex()))
put(T,tab+extra);i=next(cs.disasm(b[hook:hook+4],hook));assert (i.mnemonic,i.op_str)==('bne','#0x895e6c')
put(hook,bytes(ks.asm(f'bne #{M:#x}',hook)[0]))
m=dict(base=H(b),target=H(x),scope='three exact 2-row shooting descendants save selftimer, timer lamp, interval smoothing. Existing R9 exact whitelist extends; mode15 only new shoot IDs; other paths R11 unchanged; diagnostics retained',pairs=pairs,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
