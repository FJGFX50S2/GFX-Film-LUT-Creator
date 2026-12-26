# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,json,hashlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
r=Path(__file__).parent;a=(r/'parent-label-app.bin').read_bytes();b=bytearray(a);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
words={}
def patch(x,s):
 code=bytes(k.asm(s,x)[0]);assert len(code)%4==0
 b[x:x+len(code)]=code
 for i in range(0,len(code),4):words[x+i]=int.from_bytes(code[i:i+4],'little')
 return len(code)
# Exact native row-availability caller writes resulting byte to the same table
# used by native grey IQ monochrome row. Do not hook generic entry.
at=0x893d80
asm='''push {r2-r4,lr}
mrs r4,apsr
cmp r0,#9
bne forward
movw r2,#0x2f4
cmp r1,r2
bne forward
movw r2,#0x3dc4
movt r2,#0x1b0
ldr r2,[r2]
movw r3,#0xfa5c
movt r3,#0x154
cmp r2,r3
bne forward
movw r2,#0x3f08
movt r2,#0x1c9
ldrb r3,[r2]
cmp r3,#0x2c
beq disabled
ldrb r3,[r2,#0x6b]
ldrb ip,[r2,#0x70]
orrs r3,r3,ip
bne disabled
ldrb r3,[r2,#0x71]
cmp r3,#0
bne disabled
ldrb r3,[r2,#0x6d]
cmp r3,#2
bhi disabled
forward:
msr apsr_nzcvq,r4
pop {r2-r4,lr}
b #0x216d50c
disabled:
msr apsr_nzcvq,r4
mov r0,#2
pop {r2-r4,pc}'''
# IP must remain unchanged on original branch; use r3/r2 reads instead of IP.
asm=asm.replace('ldrb ip,[r2,#0x70]\norrs r3,r3,ip','cmp r3,#0\nbne disabled\nldrb r3,[r2,#0x70]\ncmp r3,#0')
# 37 words slightly exceeds prior 0x80 gap; use 0x893680..0x893800, retired code region.
at=0x893680
assert not any(a[at:at+0x180]),'proposed spare not zero'
n=patch(at,asm);assert n<=0x180
assert a[0x1f38df8:0x1f38dfc]==bytes(k.asm('bl #0x216d50c',0x1f38df8)[0])
patch(0x1f38df8,f'bl #{at}')
(r/'grey-gate-probe-app.bin').write_bytes(b)
(r/'grey-gate-actions.json').write_text(json.dumps([dict(at_ms=0,poke=dict(address=x,value=v)) for x,v in words.items()]))
(r/'grey-gate-static.json').write_text(json.dumps({'base':hashlib.sha256(a).hexdigest(),'probe':hashlib.sha256(b).hexdigest(),'wrapper':hex(at),'length':n,'scope':'exact private parent status caller only; no settings writes; virtual test only'},indent=2))
print('candidate',n,len(words))
