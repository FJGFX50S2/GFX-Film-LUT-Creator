/* r0 original event pointer; all non-owned events exact R22 dispatch.
   S+0 packed draw state (0 closed, 1|page_offset<<8 open)
   S+4 last render code; S+16 last rendered packed state
   S+20 owned session ID; S+24 x0; S+28 y0; S+32 start packed state
   S+36 action code; S+40 successful queue requests; S+44 queue return status.
   All event state updates originate from native single-touch sender task.
*/
push {r0-r12,lr}
mrs r10,apsr
mov r4,r0
ldr r5,=@STATE@
ldr r6,[r4]
ldr r7,[r4,#8]
ldr r8,[r4,#12]
ldr r9,[r4,#16]
movw r0,#0xb00c
cmp r6,r0
blo pass
movw r0,#0xb016
cmp r6,r0
bhi pass
ldr r12,[sp,#52]
bl #0x891dc0
ldr r3,=0x124cd38
cmp r12,r3
bne pass
movw r0,#0xb00f
cmp r6,r0
beq tap
movw r0,#0xb00d
cmp r6,r0
beq down
movw r0,#0xb011
cmp r6,r0
beq move
movw r0,#0xb00c
cmp r6,r0
beq release
b pass
tap:
ldr r0,[r5]
cmp r0,#0
beq tap_gate
ldr r0,=0x88ff00
ldr r1,[r0,#16]
cmp r1,#0
bne tap_gate
movw r1,#0xd100
str r1,[r0,#16]
tap_gate:
ldr r0,[r5,#48]
tst r0,#0x100
bne consume
bl visible
cmp r0,#1
bne pass
ldr r11,[r5]
cmp r11,#0
bne native_tap
/* Closed: only press switch. Authoritative raw origin when available; fallback native tap
   is permitted only at the same button, never long-swipe open. */
ldr r0,[r5,#48]
and r0,r0,#0xff
cmp r0,#1
cmpne r0,#2
bne tap_button
dmb sy
ldr r8,[r5,#52]
ldr r9,[r5,#56]
bl hit
cmp r0,#1
bne pass
ldr r0,[r5,#60]
uxth r8,r0
lsr r9,r0,#16
tap_button:
bl hit
cmp r0,#1
bne pass
bl commit_contact
b open_drawer
native_tap:
ldr r0,=0x88ff00
movw r1,#0xd101
str r1,[r0,#16]
bl hit
cmp r0,#1
bne pass
bl commit_contact
cmp r8,#88
movlo r0,#1
blo direction
movw r0,#934
cmp r8,r0
bhs close_drawer
movw r0,#844
cmp r8,r0
mvncs r0,#0
bhs direction
ldr r0,=0x88ff00
movw r1,#0xd102
str r1,[r0,#16]
mov r0,r8
mov r1,r11
bl #0x887000
str r0,[r5,#36]
b consume
open_drawer:
ldr r0,=0x88ff00
mov r1,#0
str r1,[r0,#28]
str r1,[r0,#32]
ldr r0,=0x8975c0
ldr r0,[r0]
mov r1,r0
mod3:
cmp r1,#3
subhs r1,r1,#3
bhs mod3
sub r0,r0,r1
lsl r11,r0,#8
orr r11,r11,#1
movw r12,#0xa100
b request
close_drawer:
mov r11,#0
movw r12,#0xa200
b request
down:
ldr r0,[r5,#48]
tst r0,#0x100
bne consume
bl visible
cmp r0,#1
bne pass
ldr r0,[r5,#48]
cmp r0,#0
beq pass
dmb sy
ldr r8,[r5,#52]
ldr r9,[r5,#56]
bl hit
cmp r0,#1
bne pass
cmp r7,#0
beq pass
str r7,[r5,#20]
str r8,[r5,#24]
str r9,[r5,#28]
ldr r0,[r5]
str r0,[r5,#32]
b consume
move:
ldr r0,[r5,#48]
tst r0,#0x100
bne consume
ldr r0,[r5,#20]
cmp r0,#0
beq pass
cmp r0,r7
bne pass
/* Any owned movement is consumed; closed movement never opens. */
b consume
release:
ldr r0,[r5,#48]
tst r0,#0x100
bne consume
ldr r0,[r5,#20]
cmp r0,#0
beq pass
cmp r0,r7
bne pass
bl visible
cmp r0,#1
bne cancel
ldr r11,[r5]
cmp r11,#0
bne open_release
ldr r0,[r5,#48]
and r0,r0,#0xff
cmp r0,#1
beq consume
cmp r0,#2
bne cancel
dmb sy
ldr r0,[r5,#60]
uxth r8,r0
lsr r9,r0,#16
bl hit
cmp r0,#1
bne cancel
bl commit_contact
b open_drawer
cancel:
bl commit_contact
b consume
open_release:
ldr r0,[r5,#32]
cmp r0,r11
bne cancel
ldr r0,[r5,#48]
and r0,r0,#0xff
cmp r0,#1
cmpne r0,#2
bne cancel
dmb sy
ldr r0,[r5,#60]
uxth r8,r0
lsr r9,r0,#16
movw r0,#1024
cmp r8,r0
bhs cancel
cmp r9,#768
bhs cancel
ldr r0,[r5,#24]
subs r0,r8,r0
rsbmi r1,r0,#0
movpl r1,r0
cmp r1,#80
blo short_release
ldr r2,[r5,#28]
subs r2,r9,r2
rsbmi r2,r2,#0
cmp r1,r2,lsl #1
bls cancel
mov r12,r0
bl commit_contact
mov r0,r12
b direction
short_release:
mov r0,#0
str r0,[r5,#20]
b consume
direction:
ubfx r3,r11,#8,#5
cmp r0,#0
bgt prev_page
add r3,r3,#3
ldr r0,=0x88e000
ldr r0,[r0]
cmp r3,r0
bhs edge
movw r12,#0xa300
b page
prev_page:
cmp r3,#3
blo edge
sub r3,r3,#3
movw r12,#0xa400
page:
orr r12,r12,r3
lsl r11,r3,#8
orr r11,r11,#1
b request
edge:
movw r0,#0xa500
orr r0,r0,r3
str r0,[r5,#36]
b consume
visible:
push {r1,lr}
bl @SCOPE@
cmp r0,#1
bne invisible
ldr r0,[r5]
ldr r1,[r5,#16]
cmp r0,r1
bne invisible
ldr r1,[r5,#4]
cmp r0,#0
movweq r2,#0xe200
movwne r2,#0xe300
cmp r1,r2
bne invisible
mov r0,#1
pop {r1,pc}
invisible:
mov r0,#0
pop {r1,pc}
hit:
ldr r0,[r5]
cmp r0,#0
beq closed_hit
movw r0,#640
cmp r9,r0
blo miss
movw r0,#768
cmp r9,r0
bhs miss
movw r0,#1024
cmp r8,r0
bhs miss
b hit_yes
closed_hit:
/* Native right-edge LUT button, x970..1023 and y660..767. */
movw r0,#970
cmp r8,r0
blo miss
cmp r8,#1024
bhs miss
movw r0,#660
cmp r9,r0
blo miss
movw r0,#768
cmp r9,r0
bhs miss
hit_yes:
mov r0,#1
bx lr
miss:
mov r0,#0
bx lr
commit_contact:
push {r1,lr}
bl #0x887080
pop {r1,lr}
mov r0,#0
str r0,[r5,#20]
ldr r0,[r5,#48]
cmp r0,#0
orrne r0,r0,#0x100
strne r0,[r5,#48]
bx lr
request:
str r12,[r5,#36]
bl @REDRAW@
cmp r0,#1
bne busy
ldr r0,=0x88ff00
mov r1,#0
str r1,[r0,#20]
ldr r6,[r5]
str r11,[r5]
dmb sy
ldr r0,=0x180f030
mov r1,#4
mov r2,#0
bl #0x1283ee4
str r0,[r5,#44]
cmp r0,#0
bne failed
ldr r1,[r5,#40]
add r1,r1,#1
str r1,[r5,#40]
ldr r0,=0x88ff00
ldr r1,[r5,#36]
str r1,[r0,#12]
mov r1,#0
str r1,[r0,#16]
b consume
failed:
str r6,[r5]
movw r12,#0xd319
b nav_log
busy:
/* Open/close/page on normal information DISP, only exact known busy flags.
   Do not call native queue; publish one bounded request for an original valid submit. */
movw r0,#0xd216
cmp r12,r0
movwne r0,#0xd214
cmpne r12,r0
bne normal_busy
ldr r0,=0x1c4c930
ldmia r0,{r1,r2}
orrs r0,r1,r2
bne normal_busy
bl @NAV@
cmp r0,#1
bne normal_busy
ldr r0,=0x88ff00
ldr r1,=0x5c184
ldr r1,[r1]
str r1,[r0,#24]
dmb sy
ldr r1,[r5]
orr r11,r11,r1,lsl #16
str r11,[r0,#20]
movw r1,#0xa600
str r1,[r5,#36]
str r1,[r0,#12]
mov r1,#0
str r1,[r0,#16]
b consume
normal_busy:
/* Sticky passive diagnostic: D31x navigation failed at same guard as D21x switch. */
add r12,r12,#0x100
nav_log:
str r12,[r5,#36]
ldr r0,=0x88ff00
movw r1,#0xcd00
str r1,[r0,#12]
str r12,[r0,#16]
b consume
pass:
msr apsr_nzcvq,r10
pop {r0-r12,lr}
b #0x89d864
consume:
msr apsr_nzcvq,r10
pop {r0-r12,lr}
mov r0,#0
bx lr
.ltorg
