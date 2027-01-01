"""Independent simulator integration of tested native paths. No camera packing.
The test fixture remains completely separate. G21l original guard preserved."""
from pathlib import Path
import json,sys,struct,tomllib,hashlib
from G22_event_fixture_v3 import build,asm
from recover_snapshot_memory import mem
from native_G22 import run
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
r=Path(__file__).resolve().parents[1]
sources=['G22k-root-footer-and-back.s','G22n3-ancestry-back.s','G22d-six-root-page.s','G22o2-ancestry-page.s','G22g-page2plus-tap.s','G22r-left-focus-page-and-swipe.s']
start=0x89ea00;limit=0x89f800;addresses=[];at=start
# Branch sizes don't change when replacing the final original guard fallback.
for n in sources:
 s=(r/'source'/n).read_text();a=asm(s,at)
 if n==sources[-1]:addresses.append(0x89cc00);break
 addresses.append(at);at=(at+len(a)+15)&~15
assert at<=limit,hex(at)
image=bytearray(at-start);manifest=[];extra=None
for i,(n,a) in enumerate(zip(sources,addresses)):
 s=(r/'source'/n).read_text()
 assert s.count('b #0x895f00')==1
 dest=addresses[i+1] if i+1<len(addresses) else 0x895f00
 s=s.replace('b #0x895f00',f'b #{dest:#x}')
 code=asm(s,a)
 if a==0x89cc00:extra=(a,code)
 else:image[a-start:a-start+len(code)]=code
 manifest.append({'source':n,'address':hex(a),'size':len(code),'sha256':hashlib.sha256(code).hexdigest(),'fallback':hex(dest)})
base=(r/'base/G21l-restored.bin').read_bytes();assert base[start:at]==bytes(at-start)
assert extra and base[extra[0]:extra[0]+len(extra[1])]==bytes(len(extra[1]))
import numpy as np
words=np.frombuffer(base,dtype='<u4');assert not np.any((words>=extra[0])&(words<extra[0]+len(extra[1])))
(r/'evidence/G22p3-module-map.json').write_text(json.dumps({'window':[hex(start),hex(at)],'module_count':len(manifest),'sha256':hashlib.sha256(image+extra[1]).hexdigest(),'separate_window':[hex(extra[0]),hex(extra[0]+len(extra[1]))],'modules':manifest,'scope':'simulator-only independent candidate, no startup file generation'},indent=2))
case=sys.argv[1];snap=Path(sys.argv[2]).resolve();name=sys.argv[3];rd=mem(snap)
conf=build(snap,case);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
# Test-only observer forwards to independent combined candidate, not native guard directly.
for p in tomllib.loads(conf)['patch']:
 if p['address']==0x89e700:
  oldbytes=bytes.fromhex(p['patched_hex']);branch=next(i for i in cs.disasm(oldbytes,0x89e700) if i.mnemonic=='b' and i.op_str=='#0x895f00')
  pos=branch.address-0x89e700;newbytes=oldbytes[:pos]+asm(f'b #{start:#x}',branch.address)+oldbytes[pos+4:];conf=conf.replace(p['patched_hex'],newbytes.hex());break
else:raise AssertionError('observer absent')
def patch(a,old,new,reason):
 return f'\n[[patch]]\naddress={hex(a)}\noriginal_hex="{old.hex()}"\npatched_hex="{new.hex()}"\nat_ms=1\nreason="{reason}"\n'
# Some archived original native page2/3 reference snapshots contain old read-only
# entry probes. Restore exact initial prologues before candidate integration;
# only accept exact known probe overlays in candidate window, never arbitrary bytes.
known=tomllib.loads((r/'source/G22-native-observer.toml').read_text())['patch']
expected=bytearray(base[start:at]);prologues=[]
for p in known:
 a=p['address'];old=bytes.fromhex(p['original_hex']);new=bytes.fromhex(p['patched_hex']);actual=rd(a,len(old))
 if a in (0x1f71344,0x89f280):continue
 if not (start<=a<at):
  if actual==new:prologues.append((a,new,old))
  else:assert actual==old,(hex(a),actual.hex(),old.hex())
 elif start<=a<at:
  if actual==new:
   n=min(len(new),at-a);expected[a-start:a-start+n]=new[:n]
  else:assert actual==old,(hex(a),'unknown native observer bytes')
assert rd(start,len(image))==expected,'unknown bytes in candidate simulator window'
for a,old,new in prologues:conf+=patch(a,old,new,'Restore exact historical native observer prologue')
assert rd(extra[0],len(extra[1]))==bytes(len(extra[1])),'secondary simulator window not clean'
conf+=patch(extra[0],bytes(len(extra[1])),extra[1],'Independent second G22p3 simulation-only window')
conf+=patch(start,bytes(expected),bytes(image),'Combined independent G22p3 candidate only')
path=r/'source'/(name+'.toml');path.write_text(conf)
res=run(name,snap,[('b',350)],int(sys.argv[4]) if len(sys.argv)>4 else 8,path)
if res['rc']==0:
 rd=mem(r/'runs'/name/'state.snap');n=struct.unpack('<I',rd(0x89e900,4))[0];assert n==1,n
 before=mem(snap)(0x895000,20);after=rd(0x895000,20);assert before==after
 print('actual message',list(map(hex,struct.unpack('<17I',rd(0x89e900,68)))),'effect state',before.hex(),after.hex(),flush=True)
