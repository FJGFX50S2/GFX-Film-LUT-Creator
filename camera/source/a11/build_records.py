# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import numpy as np, struct,hashlib,json,zlib
D=Path('delta-lab');base=bytearray((D/'stock-internal-before-overlay.bin').read_bytes());target=Path('restored-ra.bin').read_bytes()
# Original R23 final return restores these two areas. Confirm all low boot bytes then identical.
base[0x598:0x59c]=struct.pack('<I',0xe30b3394)
base[0x1f000:0x1f008]=bytes(8)
assert base[:0x20000]==target[:0x20000]
a=np.frombuffer(base,np.uint8);b=np.frombuffer(target,np.uint8);d=np.flatnonzero(a!=b)
assert int(d[0])>=0x20000
parts=np.split(d,np.flatnonzero(np.diff(d)>9)+1)
records=[];delta=bytearray();clone=bytearray(base)
for r in parts:
 lo=int(r[0]);hi=int(r[-1])+1;chunk=target[lo:hi];delta.extend(struct.pack('<2I',lo,len(chunk)));delta.extend(chunk);delta.extend(bytes((-len(chunk))%4));clone[lo:hi]=chunk;records.append((lo,len(chunk)))
delta.extend(bytes(8));assert clone==target
(D/'raw-delta.bin').write_bytes(delta)
(D/'conf.inc').write_text(f'.equ PAYLOAD_START, 0x0500e000\n.equ PAYLOAD_LEN, {len(delta)}\n.equ TARGET_END, 0x0423c000\n')
info=dict(affected=len(d),records=len(records),delta_length=len(delta),raw_size=len(target),target_sha=hashlib.sha256(target).hexdigest(),stock_after_original_loader_and_return_sha=hashlib.sha256(base).hexdigest(),delta_sha=hashlib.sha256(delta).hexdigest(),delta_crc32=zlib.crc32(delta))
print(info);(D/'records.json').write_text(json.dumps(info,indent=2))
