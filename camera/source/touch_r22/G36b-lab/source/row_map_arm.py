"""Isolated ARM coordinate/row-state mapper; actual descriptor geometry is
separately qualified by captured LCD evidence. No application patch in this stage."""
from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from unicorn import *
from unicorn.arm_const import *
import struct,json,collections
p=Path(__file__).resolve().parents[1]
code="""
push {r4-r11,lr}
mov r4,r0
mov r5,r3
ldr r6,[r4,#8]
ldr r7,[r4,#16]
cmp r7,#1
blo reject
cmp r7,#32
bhi reject
cmp r6,r7
bhs reject
movw r0,#1007
cmp r1,r0
bhi reject
cmp r5,#0
bne popup
cmp r1,#144
blo reject
bic r8,r6,#7
mov r9,#101
b geom
popup:
cmp r1,r5
blo reject
ldr r8,[r4,#20]
mov r9,#60
geom:
mov r10,r7
cmp r10,#8
movhi r10,#8
cmp r8,r7
bhs reject
cmp r6,r8
blo reject
add r11,r8,r10
cmp r6,r11
bhs reject
cmp r11,r7
movhi r11,r7
@ A hidden entry has no established native layout in our evidence: reject pending proof.
mov r0,r8
hidden:
cmp r0,r11
bhs locate
add r1,r4,#32
ldrb r1,[r1,r0]
cmp r1,#3
beq reject
add r0,r0,#1
b hidden
locate:
rsb r0,r10,#8
lsr r0,r0,#1
mov r1,#77
mla r9,r0,r1,r9
mov r0,r8
row_loop:
cmp r0,r11
bhs reject
cmp r2,r9
blo reject
add r1,r9,#67
cmp r2,r1
bls mapped
add r9,r9,#77
add r0,r0,#1
b row_loop
mapped:
add r3,r4,#32
ldrb r1,[r3,r0]
cmp r1,#0
bne reject
ldrb r1,[r3,r6]
cmp r1,#0
bne reject
mov r1,#0
cmp r0,r6
beq same
movlo r2,#5
movhi r2,#4
steps:
cmp r2,#4
addeq r6,r6,#1
subne r6,r6,#1
ldrb r4,[r3,r6]
cmp r4,#0
addeq r1,r1,#1
cmp r6,r0
bne steps
pop {r4-r11,pc}
same:
mov r2,#0
pop {r4-r11,pc}
reject:
mvn r0,#0
mov r1,#0
mov r2,#0
pop {r4-r11,pc}
"""
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x1000,0x10000);raw=bytes(Ks(KS_ARCH_ARM,KS_MODE_ARM).asm(code,0x1000)[0]);u.mem_write(0x1000,raw);CTX=0x4000;END=0x3000;SP=0x8000
count=collections.Counter()
def call(total,current,top,state,x,y,layout):
 u.mem_write(CTX,struct.pack('<8I',0,0,current,current,total,top,total,total)+bytes(state))
 for reg,v in ((UC_ARM_REG_R0,CTX),(UC_ARM_REG_R1,x),(UC_ARM_REG_R2,y),(UC_ARM_REG_R3,layout),(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,END)):u.reg_write(reg,v)
 u.emu_start(0x1000,END,count=5000)
 v=[u.reg_read(i) for i in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
 if v[0]==0xffffffff:v[0]=-1
 return tuple(v)
for layout in (0,432,560):
 for total in range(1,33):
  vis=min(total,8);y0=(101 if layout==0 else 60)+77*((8-vis)//2)
  for current in range(total):
   top=(current//8)*8 if layout==0 else max(0,min(current,total-vis))
   for target in range(top,min(top+vis,total)):
    state=[0]*total;x=700;y=y0+77*(target-top)+32
    dr=0 if target==current else 4 if target>current else 5
    assert call(total,current,top,state,x,y,layout)==(target,abs(target-current),dr),(layout,total,current,target,y)
    count['center']+=1
    state[target]=2;assert call(total,current,top,state,x,y,layout)==(-1,0,0);count['gray']+=1
    state[target]=0
    if target!=current and abs(target-current)>1:
     mid=(current+target)//2;state[mid]=2
     assert call(total,current,top,state,x,y,layout)==(target,abs(target-current)-1,dr);count['skip_gray']+=1
    state=[0]*total;state[current]=3
    assert call(total,current,top,state,x,y,layout)==(-1,0,0);count['unknown_hidden_guard']+=1
    state=[0]*total
    assert call(total,current,top,state,x,y0+77*(target-top)+68,layout)==(-1,0,0);count['divider']+=1
    assert call(total,current,top,state,1008,y,layout)==(-1,0,0);count['outside']+=1
# Exact known historical geometry checks across multiple pages; report as mapping only.
obs=json.load(open(p.parent/'G36-lab/evidence/native-row-geometry.json'));matched=[]
for d in obs:
 if d['type'] not in (0,8) or not d['bands']:continue
 layout=0 if d['type']==8 else 560 if d['descriptor']=='0x15340f4' else 432
 y=(d['bands'][0][0]+d['bands'][0][1])//2;state=d['state']
 if state[d['row']]!=0:continue
 v=call(d['total'],d['row'],d['top'],state,700,y,layout)
 assert v[0]==d['row'],(d,v)
 matched.append({'descriptor':d['descriptor'],'row':d['row'],'observed_y':y,'target':v[0],'source':d['source']})
(p/'row-lab/row-map.s').write_text(code);(p/'row-lab/row-map.bin').write_bytes(raw)
(p/'row-lab/row-map-results.json').write_text(json.dumps({'counts':count,'real_image_points':matched,'scope':'ARM mapping only, actual menu calls and physical touch validation pending'},indent=2))
print('PASS',sum(count.values()),dict(count),'real LCD row points',len(matched))
