# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
import struct,json
k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(s,p):return bytes(k.asm(s,p)[0])
def candidate(a):
 a=bytearray(a)
 patches={0x893fe0:('cmp r0,#0','tst r0,#0xfd'),0x88d8e8:('cmp r3,#0','tst r3,#0xfd')}
 for p,(old,new) in patches.items():
  assert a[p:p+4]==asm(old,p),(hex(p),a[p:p+4].hex())
  a[p:p+4]=asm(new,p)
 return bytes(a)
if __name__=='__main__':
 a=Path('leak-all211/current-thumb.app').read_bytes()
 n=struct.unpack_from('<I',a,0x894624)[0];assert n==14
 geo=[dict(mode=m,width=w,height=h,src=s,pitch=0x40c0) for m,(w,h,s) in zip('L43 L32 L169 L11 L65 L54 L76 S43 S32 S169 S11 S65 S54 S76'.split(),[struct.unpack_from('<HHI',a,0x8945b4+8*i) for i in range(n)])]
 Path('leak-all211/geometry-pinned.json').write_text(json.dumps(geo,indent=2))
 b=candidate(a);Path('leak-all211/candidate-thumb.app').write_bytes(b)
 print('simulation only:',[(hex(x),a[x:x+4].hex(),b[x:x+4].hex()) for x in (0x893fe0,0x88d8e8)])
