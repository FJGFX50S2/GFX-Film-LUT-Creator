@ Simulator-only verified native display mode, preserving special semantics.
@ 0x36112f8 is original native global updated by 0x37d5dd4 after successful
@ native state transition. Mode 8 is special UI, 9 ordinary native list.
@ Exact context/row additional gating distinguishes regulatory from other mode8.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
moveq r8,#0
beq kind_ok
movw r1,#0xb00f
cmp r0,r1
bne fallback
mov r8,#1
kind_ok:
ldr r7,=0x1b03dc4
ldr r0,[r7]
ldr r1,=0x17d88bc
cmp r0,r1
bne my_position
ldr r0,[r7,#4]
movw r1,#0x19d
cmp r0,r1
bne fallback
ldr r0,[r7,#8]
cmp r0,#10
bne fallback
ldr r0,=0x36112f8
ldr r0,[r0]
cmp r0,#9
beq fallback
cmp r0,#8
bne consume
mov r11,#1
b active_check
my_position:
ldr r1,=0x17da804
cmp r0,r1
bne fallback
ldr r0,[r7,#4]
movw r1,#0x2f2
cmp r0,r1
bne fallback
ldr r0,=0x36112f8
ldr r0,[r0]
cmp r0,#8
bne consume
mov r11,#2
active_check:
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne consume
ldr r0,[r4,#20]
ldr r1,[r4,#24]
cmp r8,#1
bne swipe
@ Regulatory visible OK/EXIT, native physical BACK is independently verified
@ to perform identical exit. Do not map right-hand next-page icon to BACK.
cmp r11,#1
bne consume
movw r2,#430
cmp r0,r2
blo consume
movw r2,#640
cmp r0,r2
bhi consume
movw r2,#718
cmp r1,r2
blo consume
movw r2,#761
cmp r1,r2
bhi consume
b native_back
swipe:
ldr r2,[r4,#28]
ldr r3,[r4,#32]
cmp r2,#144
blo consume
cmp r0,#144
blo consume
movw r5,#1007
cmp r0,r5
bhi consume
cmp r2,r5
bhi consume
cmp r1,#101
blo consume
cmp r3,#101
blo consume
movw r5,#708
cmp r1,r5
bhi consume
cmp r3,r5
bhi consume
subs r5,r0,r2
subs r6,r1,r3
mov r9,r6
rsbmi r9,r9,#0
cmp r2,#240
bhi vertical
cmp r5,#120
blt vertical
cmp r5,r9,lsl #1
bhs native_back
vertical:
@ Position chooser uses native up/down to reorder, not ordinary pages.
cmp r11,#1
bne consume
mov r10,r5
cmp r10,#0
rsblt r10,r10,#0
cmp r9,#90
blo consume
cmp r9,r10,lsl #1
blo consume
cmp r6,#0
movgt r6,#0x3e
movle r6,#0x3a
ldr r0,=0x89e500
str r6,[r0]
b send
native_back:
adr r0,back_message
send:
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
consume:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x89ea00
back_message:
.word 9,0,0,0,0,0,0,0,0,0,0,0,0,0
.ltorg
