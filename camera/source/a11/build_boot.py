# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,zlib,hashlib,json
D=Path('delta-lab');P=D/'raw-candidate';P.mkdir(exist_ok=True)
b=bytearray((D/'r23/FFBOOT.BIN').read_bytes()[:0x1000]);stage=(D/'r23-code.bin').read_bytes();delta=(D/'raw-delta.bin').read_bytes()
assert len(stage)==0xd000
with (D/'raw_stage.elf').open('rb') as f:
 e=ELFFile(f)
 for name,start,end in [('.raw_entry',0,0x100),('.delta_gate',0x704,0x838)]:
  s=e.get_section_by_name(name);off=s['sh_addr']-0x5000000;assert off==start and off+len(s.data())<=end
  b[start:end]=bytes(end-start);b[start:start+len(s.data())]=s.data()
struct.pack_into('<5I',b,0xc00,0x5001000,len(stage),0x500e000,len(delta),len(delta))
b.extend(stage);assert len(b)==0xe000;b.extend(delta);b.extend(bytes((-len(b))%4096))
# Keep established original R23 full Fast boot loader. Only patch exact file length and CRC.
init=bytearray((D/'r23/FFINIT.BIN').read_bytes());struct.pack_into('<2I',init,0x4784,len(b),zlib.crc32(b))
assert init[:0x4784]==(D/'r23/FFINIT.BIN').read_bytes()[:0x4784] and init[0x478c:]==(D/'r23/FFINIT.BIN').read_bytes()[0x478c:]
(P/'FFINIT.BIN').write_bytes(init);(P/'FFBOOT.BIN').write_bytes(b)
info={'ram_sha_expected':json.loads((D/'records.json').read_text())['target_sha'],'init_sha':hashlib.sha256(init).hexdigest(),'boot_sha':hashlib.sha256(b).hexdigest(),'boot_bytes':len(b),'raw_delta_bytes':len(delta),'compression':False,'old_R23_bootstrap_raw_bytes':len(stage)}
print(info);(P/'manifest.json').write_text(json.dumps(info,indent=2))
