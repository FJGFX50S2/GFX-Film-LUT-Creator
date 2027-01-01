@ simulator-only isolated BACK wrapper for observed IQ image size ordinary popup.
@ Other contexts, original film list and original physical actions untouched.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
bne fallback
ldr r7,=0x1b03dc4
ldr r0,[r7]
ldr r1,=0x154c844
cmp r0,r1
bne fallback
ldr r0,[r7,#4]
movw r1,#0x15d
cmp r0,r1
bne fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r0,[r4,#20]
ldr r1,[r4,#24]
ldr r2,[r4,#28]
ldr r3,[r4,#32]
@ Gesture begins near left edge of right region and remains inside content.
cmp r2,#144
blo fallback
cmp r2,#240
bhi fallback
movw r5,#1007
cmp r0,r5
bhi fallback
cmp r1,#101
blo fallback
cmp r3,#101
blo fallback
movw r5,#708
cmp r1,r5
bhi fallback
cmp r3,r5
bhi fallback
subs r0,r0,r2
cmp r0,#120
blt fallback
subs r1,r1,r3
rsbmi r1,r1,#0
cmp r0,r1,lsl #1
blo fallback
@ exact native BACK args observed from this popup, including parent IQ ID.
mov r0,#0x17
mov r1,#0x5e
mov r2,#0x22
mov r3,#0
push {r12,lr}
bl #0x2153754
pop {r12,lr}
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x895f00
.ltorg
