# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from keystone import *
from capstone import *
import hashlib,struct
b=Path('menu-root/candidate.bin').read_bytes();assert hashlib.sha256(b).hexdigest()=='41e45ccdfa5a6e9c1366d8f63f5eb5e5864502b5fd6a644cbefee2ab8246b3e8'
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM)
a=0x20333c8;z=lambda a,s:bytes(k.asm(s,a)[0])
assert b[a:a+4]==z(a,'bl #0x2134148')
assert b[0x89a9a0:0x89a9d0]==z(0x89a9a0,'push {r2,r3,ip,lr};mrs ip,apsr;movw r2,#0x3dc4;movt r2,#0x1b0;ldr r2,[r2];movw r3,#0x6800;movt r3,#0x89;cmp r2,r3;moveq r1,#0x22;msr apsr_nzcvq,ip;pop {r2,r3,ip,lr};b #0x2134148')
t=bytearray(b);t[a:a+4]=z(a,'bl #0x89a9a0')
# Confirm caller is verified unique in the original calls, and is byte exact.
import json
sites=json.loads(Path('tracecommit/callsites.json').read_text())
assert sites['33CC']==['0x20333cc'] and len(sites['DA4C'])==1
confirm=int(sites['DA4C'][0],16)-4;assert b[confirm:confirm+4]==z(confirm,'bl #0x2134148')
assert t[confirm-16:confirm+12]==b[confirm-16:confirm+12]
Path('realleft/target.bin').write_bytes(t);Path('realleft/pokes.txt').write_text(f'{a:#x}:{struct.unpack("<I",t[a:a+4])[0]:#x}')
print('confirmed physical left LR 0x20333cc; explicit confirm LR',sites['DA4C'][0],'changes',sum(x!=y for x,y in zip(b,t)),hashlib.sha256(t).hexdigest())
