from pathlib import Path
import json,hashlib
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
p=Path(__file__).resolve().parents[1];r=p.parent;g=r/'G36g-lab';H=lambda b:hashlib.sha256(b).hexdigest()
m=json.load(open(g/'evidence/manifest.json'));b=(g/'target.bin').read_bytes();assert H(b)==m['target']
a=0x89bec8;c=Cs(CS_ARCH_ARM,CS_MODE_ARM);old=b[a:a+4];i=next(c.disasm(old,a));assert i.mnemonic=='beq' and i.op_str=='#0x899de4'
n=bytes(Ks(KS_ARCH_ARM,KS_MODE_ARM).asm('beq #0x8993e4',a)[0]);x=bytearray(b);x[a:a+4]=n
hits=[]
for q in m['patches']:
 v=bytearray.fromhex(q['patched_hex']);offset=a-q['address']
 if 0<=offset<=len(v)-4:
  assert v[offset:offset+4]==old;v[offset:offset+4]=n;q['patched_hex']=v.hex();hits.append(q['address'])
assert len(hits)==1
m['target']=H(x);m['scope']+='; hidden layout direct refusal, exact G2 delta';(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2))
d=[hex(i) for i,(x,y) in enumerate(zip(b,x)) if x!=y];assert len(d)<=4
(p/'evidence/G3-delta.json').write_text(json.dumps(dict(base=H(b),target=m['target'],addr=hex(a),old=old.hex(),new=n.hex(),diff=d),indent=2));print(m['target'],d)
