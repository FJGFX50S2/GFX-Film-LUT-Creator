# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
import hashlib,json
r=Path(__file__).parent;a=(r/'grey-gate-probe-app.bin').read_bytes();b=bytearray(a);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);words={}
def put(x,data):
 assert len(data)%4==0
 b[x:x+len(data)]=data
 for i in range(0,len(data),4):words[x+i]=int.from_bytes(data[i:i+4],'little')
def code(p,s):d=bytes(k.asm(s,p)[0]);put(p,d);return len(d)
at=0x893740
# Enter only after original private-parent exact descriptor and string key guarded.
asm='''movw r4,#0x3f08
movt r4,#0x1c9
ldrb r5,[r4]
cmp r5,#0x2c
beq unavailable
ldrb r5,[r4,#0x6b]
cmp r5,#0
bne unavailable
ldrb r5,[r4,#0x70]
cmp r5,#0
bne unavailable
ldrb r5,[r4,#0x71]
cmp r5,#0
bne unavailable
ldrb r5,[r4,#0x6d]
cmp r5,#2
bhi unavailable
movw r5,#0x5000
b #0x893c4c
unavailable:
movw r5,#0x4880
movt r5,#0x89
b #0x893c70'''
assert not any(a[at:at+0x100]);assert code(at,asm)<0x100
code(0x893c48,f'b #{at}')
assert not any(a[0x894880:0x894890]);put(0x894880,('不可用\0').encode('utf-16le').ljust(16,b'\0'))
for site in (0x1f306d8,0x1f30b14,0x1f30bc8,0x1f30c54):
 assert a[site:site+4]==bytes(k.asm('bl #0x216d50c',site)[0])
 code(site,'bl #0x893680')
(r/'grey-summary-probe-app.bin').write_bytes(b);(r/'grey-summary-actions.json').write_text(json.dumps([dict(at_ms=0,poke=dict(address=p,value=v)) for p,v in words.items()]))
print('summary branch only',len(words),hashlib.sha256(b).hexdigest())
