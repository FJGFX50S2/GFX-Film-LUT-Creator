"""LAB exact native language descriptor BACK only; keep generic layout/count limits unchanged."""
from pathlib import Path
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;o=r/'G36o-lab';b=(o/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)=='55403a7d98c747e6b97be781c9deeba2a1d3de3b390a81a461dae565b4099670'
cold=mem(o/'runs/cold-bracket/state.snap')
live=mem(r/'G36b-lab/runs/P18-language-popup/state.snap')
desc=0x1573f74;assert struct.unpack('<8I',live(desc,32))==(0xa00b7,0x12c,8,0,0x17d88bc,0x1573794,0x15738b4,0x257)
assert struct.unpack('<8I',live(0x1b03dc4,32))[:2]==(desc,0x257)
assert struct.unpack('<2I',live(0x15738ac,8))==(0x7ffffffe,0)
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=bytearray(b);patch=[]
def add(a,data,empty=False):
 n=bytes(ks.asm(data,a)[0]) if isinstance(data,str) else data
 old=b[a:a+len(n)];assert old==cold(a,len(n)),hex(a)
 if empty:assert not any(old),hex(a)
 out[a:a+len(n)]=n;patch.append(dict(address=a,original_hex=old.hex(),patched_hex=n.hex()))
# Scope table, exact descriptor+ID, no broad type10.
add(0x89e8b8,'mov r1,#7')
add(0x89e9f0,struct.pack('<2I',desc,0x257),True)
# B012 fallback remains limited to ordinary and exact qualified language descriptor.
add(0x899bdc,'bne #0x899be4')
assert all(struct.unpack('<H',cold(a+2,2))[0]!=10 for a in (0x1532c84,0x1533084,0x153798c,0x17d5370,0x15766a4,0x157eb64))
add(0x899be4,'''cmp r1,#10
beq #0x896920
b #0x8969d8''',True)
(p/'target.bin').write_bytes(out)
m=dict(base=H(b),target=H(out),patches=patch,scope='LAB language exact descriptor + BACK only; original six non-type10 preserved')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'])
