# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import hashlib,struct,json
import numpy as np
from keystone import *
A=Path('A07-sd.bin').read_bytes();O=Path('old-border.bin').read_bytes();N=Path('old-noeffects.bin').read_bytes();S=Path('stock-app.bin').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(A)=='ff995c7685e7148a4bebac8f64583c26aad2779480641db53537cdabc668becb'
B=bytearray(A);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);regions=[]
def put(at,b,label):
 b=bytes(b);B[at:at+len(b)]=b;regions.append((hex(at),len(b),label))
def asm(at,s,label):put(at,k.asm(s,at)[0],label)
def word(at,v,label):put(at,struct.pack('<I',v),label)
def free(at,n):assert not any(A[at:at+n]) and not any(S[at:at+n]),hex(at)
# Exact old 2.0.11 border-only template differences. Only approved ranges; do not use old boot, color, flash or leak modules.
# Preserve legacy R23 resource block already in A07. For each copied range, require baseline match or identical existing bytes.
sections=[(0x891210,0x891400),(0x8916c8,0x891730),(0x892000,0x89203c),(0x892094,0x8920d8),(0x892400,0x893a94),(0x893c00,0x893f58),(0x894800,0x894886),(0x154fa70,0x154fa78),(0x22fe300,0x22fe304)]
for lo,hi in sections:
 dif=[i for i in range(lo,hi) if O[i]!=N[i]]
 for i in dif:assert A[i] in (N[i],O[i],S[i]),(hex(i),A[i],N[i],O[i])
 # copy runs of bytes changed from old no-effects. Gaps must already match on ARM words.
 for i in dif:B[i]=O[i]
 if dif:regions.append((hex(lo),hi-lo,'old border-only delta'))
# Native single-row layout requires both label fields (old f1 omitted the second).
assert struct.unpack_from('<I',B,0x8916f4)[0]==0x2025 and struct.unpack_from('<I',B,0x8916f8)[0]==0
word(0x8916f8,0x2025,'single-row label metadata duplicated; native probe confirmed visible')
# old helper 0x88c120 would collide with existing A07 flash guard and 0x88c1a0 with a legacy wrapper.
free(0x893b00,0x100)
asm(0x893b00,'''push {r3,r4,ip,lr};mrs r4,apsr;movw ip,#0x747;cmp r0,ip;bne forward;movw r3,#0x3dc4;movt r3,#0x1b0;ldr r3,[r3];movw ip,#0x2f4;cmp r1,ip;bne forward;movw ip,#0xfa5c;movt ip,#0x154;cmp r3,ip;beq accept;forward:msr apsr_nzcvq,r4;pop {r3,r4,ip,lr};b #0x1021450;accept:msr apsr_nzcvq,r4;mov r0,#0;pop {r3,r4,ip,pc}''','relocated menu helper')
asm(0x2153688,'bl #0x893b00','old menu helper call, was stock')
asm(0x893b60,'and r7,r7,#1;sub r3,r7,#1;b #0x89245c','relocated border-only mask helper')
asm(0x892458,'b #0x893b60','capture gate relocated helper')
# Split shared hooks: old border context first, then A07 library/leak context, then stock.
# Never edit stock flash getter/setter entry points.
asm(0x893704,'b #0x897e00','availability fallback to A07')
asm(0x893e70,'b #0x899200','setter fallback to A07')
asm(0x893f54,'b #0x897d00','getter fallback to A07')
for p in [0x1f306d8,0x1f30b14,0x1f30bc8,0x1f30c54,0x1f38df8]:asm(p,'bl #0x893680','shared availability call')
asm(0x1f7f7e4,'bl #0x893e00','shared setter call')
asm(0x2183220,'bl #0x893f00','shared getter call')
# Route exact shooting-menu child toggle to preserved old handler, otherwise A07 unchanged.
# Extra admission guard ensures direct event cannot toggle unavailable mode.
free(0x893ac0,0x40)
# dispatch guard moved to free 0x893d80 with room; preserves incoming register/flags.
free(0x893b70,0x90)
asm(0x893b70,'''push {r3,r4,ip,lr};mrs r4,apsr;cmp r0,#0x17;cmpeq r1,#0x60;cmpeq r2,#0x25;bne forward;
movw r3,#0x3dc4;movt r3,#0x1b0;ldr r3,[r3];movw ip,#0x17e0;movt ip,#0x89;cmp r3,ip;bne forward;
movw r3,#0x3f08;movt r3,#0x1c9;ldrb ip,[r3];cmp ip,#0x2c;beq forward;
ldrb ip,[r3,#0x6b];cmp ip,#0;bne forward;ldrb ip,[r3,#0x70];cmp ip,#0;bne forward;
ldrb ip,[r3,#0x71];tst ip,#0xfd;bne forward;ldrb ip,[r3,#0x6d];cmp ip,#2;bhi forward;
msr apsr_nzcvq,r4;pop {r3,r4,ip,lr};b #0x893a00;
forward:msr apsr_nzcvq,r4;pop {r3,r4,ip,lr};b #0x899000''','border event dispatcher')
# 0x893e00 contains old getter/setter. Verify no overlap: actual generated length.
assert regions[-1][1]<=0x90,regions[-1]
word(0x2153758,0x893b70,'shared commit dispatch')
# Flash 0x7f4 is the old dummy only within exact original border child/parent row scope;
# global setter/getter and 0x88c legacy flash guard remain byte identical.
for p,n in [(0x2157a30,12),(0x215a348,12),(0x2165ccc,12),(0x216d50c,12),(0x88c000,0x200),(0x88e000,0x3000),(0x896000,0x5000),(0x851000,0x8000),(0x17edb1c,0x20000),(0x895000,0x14)]:
 assert B[p:p+n]==A[p:p+n],hex(p)
# No date/blackmist/leak: border renderer forces mask 1; leak remains shell.
assert B[0x892900:0x89296c]==O[0x892900:0x89296c];assert not any(B[0x895000:0x895014])
Path('A08-border.bin').write_bytes(B);rows={'base_sha':sha(A),'candidate_sha':sha(B),'old_border_sha':sha(O),'regions':regions,'border_only':True,'state_default':0,'old_frame_and_guard':True}
Path('A08-border-manifest.json').write_text(json.dumps(rows,indent=2));print(rows)
