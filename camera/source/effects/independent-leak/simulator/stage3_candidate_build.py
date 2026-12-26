# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,hashlib,struct
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'deps'))
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from elftools.elf.elffile import ELFFile
import numpy as np
base=(r.parent/'stage2-app.bin').read_bytes();assert hashlib.sha256(base).hexdigest()=='94391ded559da75c01c301a7769c98da055bbd21059f74216d66332bd000feeb'
app=bytearray(base);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def apply_actions(path,predicate=lambda p:True):
 for a in json.loads((r/path).read_text()):
  if 'poke' not in a:continue
  p=a['poke'];addr=p['address']
  if predicate(addr):struct.pack_into('<I',app,addr,p['value'])
# Keep only the exact row/table changes and verified narrow property getter, event, grey guard.
apply_actions('leak-menu-probe-actions.json')
apply_actions('leak-menu-layout7-actions.json')
apply_actions('leak-menu-exact-parent/actions.json')
apply_actions('leak-exact-reentry/actions.json')
apply_actions('leak-event-correct-off/actions.json')
apply_actions('leak-gray-raw-setup/actions.json',lambda a:a==0x893680 or 0x88d8a4<=a<0x88da00)
# Zero explicit volatile state independently on boot (also include a forced patch record).
app[0x895008:0x895010]=bytes(8)
for name in ['leak.elf','native_gate-prod.elf']:
 with (r.parent/'gfx-core'/name).open('rb') as f:
  for s in ELFFile(f).iter_sections():
   if s['sh_flags']&2 and s['sh_size']:
    a=s['sh_addr'];d=s.data();assert not any(base[a:a+len(d)]);app[a:a+len(d)]=d
def asm(a,s,zero=False):
 b=bytes(k.asm(s,a)[0]);assert not zero or not any(base[a:a+len(b)]);app[a:a+len(b)]=b
asm(0x892094,'b #0x88ee00')
asm(0x88ee00,'''push {r0-r3,ip,lr}
 movw ip,#0x5008
 movt ip,#0x89
 ldr r2,[ip]
 cmp r2,#0
 beq resume
 cmp r2,#6
 bhi resume
 ldr ip,[fp]
 movw r0,#0xc82c
 movt r0,#0x230
 cmp ip,r0
 bne resume
 ldr r0,[r4]
 tst r0,#3
 bne resume
 cmp r0,#0x4300000
 blo resume
 movw ip,#0x8000
 movt ip,#0x3fff
 cmp r0,ip
 bhi resume
 add r1,r0,#0x128
 cmp r8,r1
 bne resume
 movw ip,#0x5000
 movt ip,#0x89
 ldr r0,[ip]
 tst r0,#3
 beq dynamic
 ldr r0,[r8,#0x20]
 movw ip,#0x4080
 cmp r0,ip
 bne dynamic
 ldr r0,[r8,#0x24]
 movw ip,#6192
 cmp r0,ip
 beq resume
 dynamic:
 ldr r0,[r4]
 mov r1,r8
 bl #0x893f60
 resume:
 pop {r0-r3,ip,lr}
 push {r0,r1,r2,r3,ip,lr}
 b #0x892098''',True)
asm(0x892648,'b #0x88ef00')
asm(0x88ef00,'''movw ip,#0x5008
 movt ip,#0x89
 ldr r5,[ip]
 cmp r5,#1
 blo done
 cmp r5,#6
 bhi done
 sub r5,r5,#1
 mov r6,r5,lsr #1
 and r5,r5,#1
 add r5,r5,#1
 sub sp,sp,#24
 str r5,[sp]
 str r6,[sp,#4]
 ldr r4,[sp,#0x48]
 movw ip,#0x500c
 movt ip,#0x89
 ldr r5,[ip]
 add r5,r5,#1
 str r5,[ip]
 movw r6,#0x33c8
 add r6,r4,r6
 mov ip,#19
 movw r0,#0x0193
 movt r0,#0x0100
 hash_loop:
 ldrb r1,[r6],#1
 eor r5,r5,r1
 mul r5,r5,r0
 subs ip,ip,#1
 bne hash_loop
 str r5,[sp,#8]
 and r5,r7,#1
 str r5,[sp,#12]
 movw r5,#0x333c
 ldrb r5,[r4,r5]
 str r5,[sp,#16]
 mov r0,#0x20000000
 movw r1,#8256
 movw r2,#6192
 movw r3,#4144
 bl #0x88ed00
 add sp,sp,#24
 done:
 b #0x892900''',True)
# Remove only proven retired generic R23 getter/setter/availability wrappers.
# They are mutually reachable but have no caller/pointer from active Stage2-03.
# 0x88c1e4 is live and is deliberately preserved. Old option arrays are detached
# by our exact replacement child descriptor; no current menu uses them.
stock=(r.parent/'stock-app.bin').read_bytes()
for lo,hi in [(0x88c000,0x88c1e4),(0x89203c,0x892094),(0x88d058,0x88d178)]:
 app[lo:hi]=stock[lo:hi]
# Global original getter/setter/availability and old flash dispatch remain byte identical.
for a in [0x2165ccc,0x215a348,0x216d50c,0x2157a30,0x22fe300]:
 assert app[a:a+8]==base[a:a+8],hex(a)
for a,z in [(0x851000,0x859000),(0x894800,0x894888),(0x894e64,0x894ff4)]:
 assert app[a:z]==base[a:z],hex(a)
# No writes outside verified code/menu areas or known exact caller hooks.
x=np.flatnonzero(np.frombuffer(base,'<u4')!=np.frombuffer(app,'<u4'))*4
ranges=[(0x88c000,0x88c1e4),(0x89203c,0x892094),(0x88d058,0x88d178),(0x88c208,0x88c400),(0x88c758,0x88c768),(0x88c7c0,0x88c840),(0x88d178,0x88d198),(0x88d330,0x88d350),(0x88d808,0x88d838),(0x88d8a4,0x88da00),(0x88e000,0x88edb8),(0x88ee00,0x88f000),(0x891bc0,0x891e00),(0x892094,0x892098),(0x892648,0x89264c),(0x893680,0x893684),(0x893a00,0x893a04),(0x893f60,0x894800),(0x894890,0x894e64),(0x17db940,0x17db948),(0x1f356d8,0x1f356dc),(0x2183220,0x2183224)]
for a in x:assert any(lo<=a<a+4<=hi for lo,hi in ranges),hex(a)
(r.parent/'stage3-candidate-app.bin').write_bytes(app)
actions=[dict(at_ms=0,poke=dict(address=int(a),value=int.from_bytes(app[a:a+4],'little'))) for a in x]
actions += [dict(at_ms=0,poke=dict(address=a,value=0)) for a in [0x895008,0x89500c]]
(r/'stage3-candidate-actions.json').write_text(json.dumps(actions))
stock=(r.parent/'stock-app.bin').read_bytes();xs=np.flatnonzero(np.frombuffer(stock,'<u4')!=np.frombuffer(app,'<u4'))*4
xs=xs[xs>=0x20000];xs=np.unique(np.r_[xs,[0x895008,0x89500c]])
for gap in [8,12,16]:
 groups=np.split(xs,np.where(np.diff(xs)>gap)[0]+1);size=sum(int(g[-1]-g[0]+4)+8 for g in groups)+8;print('gap',gap,'delta raw',size,'records',len(groups))
print('candidate SHA',hashlib.sha256(app).hexdigest(),'changed words',len(x))
