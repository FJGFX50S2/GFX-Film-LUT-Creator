# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,json,hashlib,numpy as np
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
r=Path('.');a=(r/'stage3-four-app.bin').read_bytes();b=bytearray(a);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(p,s,blank=False):
 q=bytes(k.asm(s,p)[0]);assert not blank or not any(a[p:p+len(q)]);b[p:p+len(q)]=q;return len(q)
# Actual native close caller observed when half shutter leaves menu (not global event or persistent setter).
assert a[0x1f388d0:0x1f388d4]==bytes(k.asm('bl #0x1f37648',0x1f388d0)[0])
asm(0x1f388d0,'bl #0x88c000')
n=asm(0x88c000,'''push {r1-r4,ip,lr}
 mrs ip,apsr
 mov r2,#0
 cmp r0,#0x8f
 bne record
 movw r1,#0x3dc4
 movt r1,#0x1b0
 ldr r3,[r1]
 movw r4,#0xb92c
 movt r4,#0x17d
 cmp r3,r4
 bne record
 ldr r3,[r1,#8]
 cmp r3,#25
 moveq r2,#1
 record:
 movw r1,#0x5010
 movt r1,#0x89
 str r2,[r1]
 msr apsr_nzcvq,ip
 pop {r1-r4,ip,lr}
 b #0x1f37648''',True);assert n<=0x80
# Observe original lookup native return then select existing row ID only if the scoped, volatile marker is set.
# Original call at 0x1f38eac is confirmed by the two downstream native mapping calls 0x1f38ec4/edc.
assert a[0x1f38eac:0x1f38eb0]==bytes(k.asm('bl #0x2182a80',0x1f38eac)[0])
asm(0x1f38eac,'bl #0x88c080')
n=asm(0x88c080,'''push {r4-r8,lr}
 bl #0x2182a80
 mrs r8,apsr
 movw r4,#0x5010
 movt r4,#0x89
 ldr r5,[r4]
 cmp r5,#1
 bne done
 movw r5,#0x3dc4
 movt r5,#0x1b0
 ldr r6,[r5]
 movw r7,#0xb92c
 movt r7,#0x17d
 cmp r6,r7
 bne done
 mov r7,#0
 str r7,[r4]
 movw r7,#0x3f08
 movt r7,#0x1c9
 ldrb r7,[r7,#0x71]
 cmp r7,#0
 bne done
 ldrb r7,[r5,#0x39]
 cmp r7,#1
 bhi done
 ldr r6,[r6,#0x14]
 ldr r6,[r6,#200]
 movw r7,#0x2f2
 cmp r6,r7
 moveq r0,r7
 done:
 msr apsr_nzcvq,r8
 pop {r4-r8,pc}''',True);assert 0x88c080+n<=0x88c1e4
# Both retired OSD/guide descriptors were removed from active Stage3 screen table;
# final static audit found no direct ARM branches or literal pointers to this region.
stock=(r/'stock-app.bin').read_bytes();b[0x88cef8:0x88d058]=stock[0x88cef8:0x88d058]
b[0x895010:0x895014]=bytes(4)
(r/'stage3-02-app.bin').write_bytes(b)
old=(r/'stage3-app.bin').read_bytes();x=np.flatnonzero(np.frombuffer(old,'<u4')!=np.frombuffer(b,'<u4'))*4
actions=[dict(at_ms=0,poke=dict(address=int(p),value=int.from_bytes(b[p:p+4],'little'))) for p in x]
actions.append(dict(at_ms=0,poke=dict(address=0x895010,value=0)))
(r/'stage3-02-actions.json').write_text(json.dumps(actions))
# Incremental resume-only virtual actions (four selected in existing snapshot).
xs=np.flatnonzero(np.frombuffer(a,'<u4')!=np.frombuffer(b,'<u4'))*4
(r/'resume-fix-actions.json').write_text(json.dumps([dict(at_ms=0,poke=dict(address=int(p),value=int.from_bytes(b[p:p+4],'little'))) for p in xs]+[dict(at_ms=0,poke=dict(address=0x895010,value=0))]))
stock=(r/'stock-app.bin').read_bytes();xs=np.flatnonzero(np.frombuffer(stock,'<u4')!=np.frombuffer(b,'<u4'))*4
xs=np.unique(np.r_[xs,[0x895008,0x89500c,0x895010]])
for gap in [8,12]:
 groups=np.split(xs,np.where(np.diff(xs)>gap)[0]+1);size=sum(int(g[-1]-g[0]+4)+8 for g in groups)+8;print('gap',gap,'delta raw',size)
print('sha',hashlib.sha256(b).hexdigest(),'changes',len(x))
