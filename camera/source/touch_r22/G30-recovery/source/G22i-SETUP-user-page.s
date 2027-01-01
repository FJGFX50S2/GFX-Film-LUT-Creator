@ Simulator-only SETUP user settings full-list route in already visible child. Original context, native
@ parent ID and directional/BACK args were actually observed in ARM.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
bne fallback
ldr r7,=0x1b03dc4
ldr r0,[r7]
ldr r1,=0x17d88bc
cmp r0,r1
bne fallback
ldr r0,[r7,#4]
movw r1,#0x19d
cmp r0,r1
bne fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r9,[r7,#8]
ldr r8,[r7,#16]
cmp r8,#13
bne fallback
cmp r9,r8
bhs fallback
ldr r0,[r4,#20]
ldr r1,[r4,#24]
ldr r2,[r4,#28]
ldr r3,[r4,#32]
cmp r2,#144
blo fallback
cmp r0,#144
blo fallback
movw r5,#1007
cmp r2,r5
bhi fallback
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
subs r5,r0,r2
mov r0,r5
rsbmi r0,r0,#0
subs r1,r1,r3
mov r6,#4
movmi r6,#5
rsbmi r1,r1,#0
cmp r1,#90
blo check_back
cmp r1,r0,lsl #1
blo check_back
@ Actual popup content starts x432. Reject swipes across background.
cmp r2,#144
blo fallback
ldr r3,[r4,#20]
cmp r3,#144
blo fallback
bic r5,r9,#7
cmp r6,#4
beq next_page
cmp r5,#8
blo consume
sub r5,r5,#8
b find_target
next_page:
add r5,r5,#8
cmp r5,r8
bhs consume
find_target:
add r3,r5,#8
cmp r3,r8
movhi r3,r8
add r10,r7,#32
find_loop:
cmp r5,r3
bhs consume
ldrb r0,[r10,r5]
cmp r0,#0
beq found
add r5,r5,#1
b find_loop
found:
cmp r5,r9
beq consume
mov r2,#0
mov r1,r9
count_loop:
cmp r6,#4
addeq r1,r1,#1
subne r1,r1,#1
ldrb r0,[r10,r1]
cmp r0,#0
addeq r2,r2,#1
cmp r1,r5
bne count_loop
cmp r2,#0
beq consume
@ Follow existing G18 method: native intermediate steps then real final direction
@ so child preview/footer receives its original key notification.
mov r0,r6
cmp r6,#4
moveq r6,#0x3e
movne r6,#0x3a
cmp r2,#1
beq queue_final
sub r2,r2,#1
mov r1,#0x8d
mov r3,#0
push {r12,lr}
bl #0x1f31100
pop {r12,lr}
cmp r0,#1
bne consume
ldr r0,[r7]
ldr r1,=0x17d88bc
cmp r0,r1
bne consume
ldr r0,[r7,#8]
cmp r6,#0x3e
subeq r1,r5,#1
addne r1,r5,#1
cmp r0,r1
bne consume
queue_final:
ldr r0,=0x89e500
str r6,[r0]
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
b consume
check_back:
cmp r5,#120
blt fallback
cmp r2,#240
bhi fallback
cmp r5,r1,lsl #1
blo fallback
mov r0,#0x17
mov r1,#0x8d
mov r2,#0x22
mov r3,#0
native:
push {r12,lr}
bl #0x2153754
pop {r12,lr}
consume:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x895f00
.ltorg
