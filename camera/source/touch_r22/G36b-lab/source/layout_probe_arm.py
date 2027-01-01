"""ARM read-only layout classifier validated on actual native framebuffer and
historical LCD screenshots. It returns unknown on ambiguous highlight, never
guesses popup from descriptor type. No production integration in this stage."""
from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from unicorn import *
from unicorn.arm_const import *
from recover_snapshot_memory import mem
from PIL import Image
import struct,json,zipfile,io,hashlib
import numpy as np
p=Path(__file__).resolve().parents[1];r=p.parent
code="""
push {r4-r11,lr}
mov r4,r0
mov r5,r1
ldr r6,[r4,#8]
ldr r7,[r4,#16]
cmp r7,#1
blo unknown
cmp r7,#32
bhi unknown
cmp r6,r7
bhs unknown
mov r8,r7
cmp r8,#8
movhi r8,#8
rsb r0,r8,#8
lsr r0,r0,#1
mov r1,#77
mul r8,r0,r1
and r9,r6,#7
mla r9,r1,r9,r8
add r9,r9,#101
ldr r0,[r4,#20]
cmp r6,r0
blo no_popup
sub r0,r6,r0
cmp r0,#8
bhs no_popup
mla r10,r1,r0,r8
add r10,r10,#60
b full
no_popup:
mov r10,#0
full:
add r0,r9,#33
bl band
mov r11,r0
cmp r10,#0
beq decide
add r0,r10,#33
bl band
b compare
decide:
mov r0,#0
compare:
cmp r11,r0
beq unknown
cmp r11,#1
moveq r8,#0
moveq r6,r9
movne r8,#1
movne r6,r10
@ A bright horizontal run near the top of the actual selected row
@ determines the left edge without assuming that all type8 lists are full width.
add r6,r6,#8
mov r7,#144
mov r9,#0
scan:
mov r0,r6
mov r1,r7
bl pixel
cmp r0,#1
addeq r9,r9,#1
movne r9,#0
cmp r9,#3
beq got
add r7,r7,#16
cmp r7,#960
bls scan
b unknown
got:
sub r1,r7,#32
cmp r8,#0
bne popup_edge
cmp r1,#256
bhi unknown
b yes
popup_edge:
cmp r1,#320
blo unknown
cmp r1,#720
bhi unknown
yes:
mov r0,r8
pop {r4-r11,pc}
unknown:
mvn r0,#0
mov r1,#0
pop {r4-r11,pc}
@ band returns true iff at least 2 of 3 samples are neutral light gray.
band:
push {r6,r7,r8,lr}
mov r6,r0
mov r7,#0
mov r1,#900
bl pixel
add r7,r7,r0
mov r0,r6
mov r1,#940
bl pixel
add r7,r7,r0
mov r0,r6
mov r1,#960
bl pixel
add r7,r7,r0
cmp r7,#2
movhs r0,#1
movlo r0,#0
pop {r6,r7,r8,pc}
@ RGB bytes on native LCD are ARGB memory order (alpha in low byte).
pixel:
add r0,r5,r0,lsl #12
ldr r0,[r0,r1,lsl #2]
uxtb r1,r0
cmp r1,#255
bne dark
lsr r0,r0,#8
uxtb r1,r0
cmp r1,#112
blo dark
cmp r1,#232
bhi dark
lsr r2,r0,#8
uxtb r2,r2
subs r2,r2,r1
rsbmi r2,r2,#0
cmp r2,#8
bhi dark
lsr r2,r0,#16
subs r2,r2,r1
rsbmi r2,r2,#0
cmp r2,#8
bhi dark
mov r0,#1
bx lr
dark:
mov r0,#0
bx lr
"""
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);machine=bytes(ks.asm(code,0x1000)[0]);u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
u.mem_map(0x1000,0x10000);u.mem_map(0x200000,0x360000);u.mem_write(0x1000,machine);FB=0x200000;CTX=0x4000;SP=0x8000;END=0x3000
def classify(c,frame):
 u.mem_write(CTX,struct.pack('<8I',*c));assert len(frame)>=0x300000;u.mem_write(FB,frame[:0x360000])
 for reg,v in [(UC_ARM_REG_R0,CTX),(UC_ARM_REG_R1,FB),(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,END)]:u.reg_write(reg,v)
 u.emu_start(0x1000,END,count=5000);a=u.reg_read(UC_ARM_REG_R0);return [-1 if a==0xffffffff else a,u.reg_read(UC_ARM_REG_R1)]
results=[]
for n,want in [('cold-bracket',0),('setup-root',0),('sound-leaf',1),('power-leaf',1),('sound-native-back',0),('sound-leaf-rawback-retry',0),('power-leaf-rawback-retry',0)]:
 d=p/'runs'/n;rd=mem(d/'state.snap');c=struct.unpack('<8I',rd(0x1b03dc4,32));ptr=struct.unpack('<I',rd(0x89caf4,4))[0];assert ptr in (0x57ed000,0x5f40000)
 # Native and shadow can reflect different points of an overlay transition.
 # Read the two known published pointers; never scan arbitrary addresses.
 ptr2=struct.unpack('<I',rd(0x89caf8,4))[0];assert ptr2 in (0x5bad000,0x6300000)
 im=np.asarray(Image.open(d/'screen.png').convert('RGBA'));choices=[];scores=[]
 for ptr_i in (ptr,ptr2):
  frame=rd(ptr_i,0x360000);v=classify(c,frame);choices.append(v)
  score=0
  for y in (100,300,500,600):
   for x in (900,940,960):
    a=im[y,x];b=frame[(y*1024+x)*4:(y*1024+x)*4+4]
    score+=max(abs(int(k)-int(j)) for k,j in zip((a[3],a[0],a[1],a[2]),b))<=4
  scores.append(score)
 good=[v for v in choices if v[0]!=-1]
 v=[-1,0] if not good or len(set(x[0] for x in good))!=1 else [good[0][0],max(x[1] for x in good)]
 assert v[0] in (want,-1),(n,c,v,choices)
 results.append(dict(source=n,kind='actual native/shadow framebuffer',desc=hex(c[0]),row=c[2],total=c[4],top=c[5],layout=v[0],left_x=v[1],pointers=[hex(ptr),hex(ptr2)],classifications=choices,lcd_sample_matches=scores))
 print(n,v,choices,scores,flush=True)
# Historical LCD geometry test uses captured image pixels, reordered to the native
# format. This is image evidence, not proof the historical framebuffer pointer persisted.
hist=json.load(open(r/'G36-lab/evidence/native-row-geometry.json'))
archives={a.name:a for a in (r/'recovery').rglob('*.zip')}
for d in hist:
 if d['type'] not in (0,8) or not d['bands']:continue
 filename,entry=d['source'].split(':',1);png=entry[:-len('state.snap')]+'screen.png'
 with zipfile.ZipFile(archives[filename]) as z:raw=z.read(png)
 assert hashlib.sha256(raw).hexdigest()==d['lcd_sha256']
 im=np.array(Image.open(io.BytesIO(raw)).convert('RGBA'));frame=im[:864,:, [3,0,1,2]].tobytes()
 c=[int(d['descriptor'],16),int(d['id'],16),d['row'],d['row'],d['total'],d['top'],d['total'],d['total']]
 v=classify(c,frame)
 expected=0 if d['full_match'] and not d['popup_match'] else 1 if d['popup_match'] and not d['full_match'] else -1
 # Fail-closed unknown is a recorded limitation, a wrong layout is NO-GO.
 assert v[0] in (-1,expected),(d,v,expected)
 results.append(dict(source=d['source'],kind='historical LCD image',desc=d['descriptor'],row=d['row'],expected=expected,layout=v[0],left_x=v[1]));print(d['descriptor'],d['row'],expected,v)
# Flat/dark and all-bright images must refuse.
for pix in ([255,20,20,20],[255,180,180,180]):
 assert classify([0,0,1,1,4,0,4,4],bytes(pix)*1024*864)[0]==-1
(p/'row-lab/layout-probe.s').write_text(code);(p/'row-lab/layout-probe.bin').write_bytes(machine);(p/'row-lab/layout-probe-results.json').write_text(json.dumps(results,indent=2))
print('PASS',len(results),'native/image observations; unknown',sum(x['layout']==-1 for x in results),'ARM bytes',len(machine))
