# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,struct,zipfile,hashlib,zlib
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r/'mac-emulator'));import images
raw=images.checked_file(r/'GXUP0005.DAT',50197040,images.DAT_HASH).translate(bytes(range(255,-1,-1)))
desc=json.loads((r/'fujimod'/images.CATALOG).read_bytes());ram=bytearray(0x423c000)
for dst,start,n in [(0,0x20274,0xd000),(0x20000,0x40274,0x3c000),(0xe20400,0x160274,0x24c00),(0xf20400,0x1e0274,0x24c00)]: ram[dst:dst+n]=raw[start:start+n]
for row in desc['images']:
 o,a,n=row['dat_offset'],row['address'],row['size'];b=images.read_method4(raw,o,n) if row['encoding']=='method4' else raw[o:o+n];assert images.sha(b)==row['sha256'];ram[a:a+n]=b
ram[0x983ebd:0x983f00]=raw[0x1dc0274+0xa3ebd:0x1dc0274+0xa3f00]
orig=next(r.parent.glob('*800T-RC1*.zip'));a=bytearray(ram);images.apply_rc1(a,orig);(r/'r23-app.bin').write_bytes(a)
# Previous loader-only parser starts at stock application with R23 stage-one low code already present.
#ram[:0xd000]=a[:0xd000]
(r/'stock-app.bin').write_bytes(ram)
for pattern,name in [('*Stage1-03-Selection-Completion.zip','stage3'),('*Stage1-02-Summary-Fix.zip','stage2'),('*Stage1-EXPERIMENT.zip','stage1'),('*Date-EXPERIMENTAL-01.zip','experiment')]:
 p=next(r.parent.glob(pattern))
 with zipfile.ZipFile(p) as z:
  init,boot,cfg=[z.read(f) for f in ('FFINIT.BIN','FFBOOT.BIN','FFMOD.CFG')]
 assert struct.unpack_from('<II',init,0x4784)==(len(boot),zlib.crc32(boot))
 n,s=struct.unpack_from('<II',boot,0xc0c);delta=images.lz4(boot[0x825c:0x825c+n],s)
 a=bytearray(ram);i=0
 while True:
  addr,k=struct.unpack_from('<II',delta,i);i+=8
  if not k:assert addr==0 and i==len(delta);break
  a[addr:addr+k]=delta[i:i+k];i=(i+k+3)&~3
 (r/(name+'-app.bin')).write_bytes(a);print(name,images.sha(a),flush=True)
 if name=='stage3':assert images.sha(a)=='2f1378215e5757083e3cd57b3543cfbaa6b6a65eaf2fa2e1f1a306bffa9c07d4'
