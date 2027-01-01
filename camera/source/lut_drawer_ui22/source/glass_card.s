/* Light glass approximation: rounded stepped insets, translucent tint,
   brighter upper band, and selected gold edge. Pixel writes confined to card.
   No live-view image sampling, blur, or refraction.
   r0=base r1=width r2=height r3=selected flag. */
push {r4-r11,lr}
mov r4,r0
mov r5,r1
mov r6,r2
mov r7,r3
mov r8,#0
row:
rsb r0,r8,r6
sub r0,r0,#1
cmp r0,r8
movhi r0,r8
mov r9,#0
cmp r0,#7
movlo r9,#4
cmp r0,#4
movlo r9,#8
cmp r0,#2
movlo r9,#12
add r10,r4,r8,lsl #12
add r10,r10,r9,lsl #2
sub r11,r5,r9,lsl #1
ldr r1,=0x8296ada0
cmp r7,#0
ldrne r1,=0xf0cd64f8
ldr r2,=0x303e4f9b
cmp r8,#32
ldrlo r2,=0x44566b95
cmp r8,#16
ldrlo r2,=0x566a7e9e
cmp r0,#2
movlo r2,r1
str r1,[r10],#4
sub r11,r11,#2
span:
str r2,[r10],#4
subs r11,r11,#1
bne span
str r1,[r10]
add r8,r8,#1
cmp r8,r6
blo row
pop {r4-r11,pc}
.ltorg

/* Single solid round button, left of P/A/S/M. Center (52,722), radius 22.
   Private copied overlay only. Draw outer dark border for white/bright backgrounds. */
toggle:
push {r4-r10,lr}
ldr r1,=0x2bc078
add r4,r0,r1
mov r5,#0
dot_row:
mov r9,#0
sub r6,r5,#22
mul r6,r6,r6
add r8,r4,r5,lsl #12
dot_col:
sub r7,r9,#22
mla r10,r7,r7,r6
cmp r10,#484
bhi dot_skip
ldr r0,=0x18222ce0
cmp r10,#400
ldrls r0,=0xe6edf4f0
str r0,[r8,r9,lsl #2]
dot_skip:
add r9,r9,#1
cmp r9,#45
blo dot_col
add r5,r5,#1
cmp r5,#45
blo dot_row
pop {r4-r10,pc}
.ltorg

/* Only our queued decoration state; never writes native flags or posts a native message. */
pending_cancel:
ldr r2,=0x88ff00
mov r3,#0
str r3,[r2,#20]
bx lr
pending_consume:
push {r4,r5,r7,lr}
ldr r4,=0x88ff00
ldr r5,[r4,#20]
cmp r5,#0
beq pending_exit
dmb sy
mov r0,#0
str r0,[r4,#20]
ldr r0,=0x5c184
ldr r1,[r0]
ldr r0,[r4,#24]
sub r1,r1,r0
cmp r1,#100
bhi pending_fail
ldr r0,[r6]
lsr r7,r5,#16
cmp r0,r7
bne pending_fail
uxth r5,r5
ldr r0,=0x1c4c930
ldmia r0,{r1,r2}
orrs r0,r1,r2
bne pending_fail
ldr r12,=@NAV@
blx r12
cmp r0,#1
bne pending_fail
pending_apply:
str r5,[r6]
dmb sy
movw r0,#0xa100
cmp r7,#0
beq pending_code
cmp r5,#0
movweq r0,#0xa200
beq pending_code
cmp r5,r7
movwhi r0,#0xa300
movwlo r0,#0xa400
orr r0,r0,r5,lsr #8
pending_code:
str r0,[r4,#12]
mov r0,#0
str r0,[r4,#16]
b pending_exit
pending_fail:
movw r0,#0xd31a
str r0,[r4,#16]
movw r0,#0xcd00
str r0,[r4,#12]
pending_exit:
pop {r4,r5,r7,pc}
.ltorg
