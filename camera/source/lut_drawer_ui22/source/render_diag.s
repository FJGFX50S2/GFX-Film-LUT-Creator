/* UI17 passive trace. Called with original renderer rejection r0, r6 state.
   Original frame arguments are still saved on stack. No display buffer or native flag changes. */
push {r0-r5,lr}
ldr r5,=0x88ff00
cmp r0,#0
beq hide_reason
movw r1,#0xe101
cmp r0,r1
bne source_reason
ldr r1,=0x1810f04
ldmia r1,{r0-r3}
movw r4,#0xe110
ldr r1,=0x03000400
cmp r0,r1
orrne r4,r4,#1
/* compare pointers individually */
ldr r1,=0x1810f08
ldr r0,[r1]
ldr r1,=0x057ed000
cmp r0,r1
orrne r4,r4,#2
ldr r1,=0x05f40000
cmp r2,r1
orrne r4,r4,#4
ldr r1,=0x00753000
cmp r3,r1
orrne r4,r4,#8
b save_reason
source_reason:
movw r4,#0xe120
ldr r0,[sp,#36] /* original R2: saved in caller's frame */
ldr r1,=0x5bad000
cmp r0,r1
orreq r4,r4,#1
ldr r1,=0x6300000
cmp r0,r1
orreq r4,r4,#2
cmp r0,#0
orreq r4,r4,#4
b save_reason
hide_reason:
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#0
bne out  /* entering original menu must not overwrite trace */
movw r4,#0xe130
ldr r1,=0x36112f8
ldr r1,[r1]
and r1,r1,#15
orr r4,r4,r1
save_reason:
str r4,[r5,#28]
ldr r0,[r5,#32]
add r0,r0,#1
str r0,[r5,#32]
out:
pop {r0-r5,pc}
.ltorg
