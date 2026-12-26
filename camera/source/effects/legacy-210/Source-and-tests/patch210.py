# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def apply(mask,old):
 assert mask in (1,2,3)
 code={0x8928a4:'cmp r3,#0; cmpne r3,#2; bne #0x892450; b #0x89247c',
       0x8936e8:'tst r3,#0xfd',0x893770:'tst r5,#0xfd'}
 assert old[0x8928ac:0x8928b4]==bytes(8)
 p={a:bytes(k.asm(s,a)[0]) for a,s in code.items()}
 N=bytearray(old)
 for a,b in p.items():N[a:a+len(b)]=b
 return N,p
