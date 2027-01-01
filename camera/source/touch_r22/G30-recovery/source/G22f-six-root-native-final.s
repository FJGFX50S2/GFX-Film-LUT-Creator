@ simulator-only candidate: six previously verified ordinary category root descriptors.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
bne fallback
ldr r7,=0x1b03dc4
ldr r0,[r7,#4]
sub r1,r0,#0x5e
cmp r1,#5
bhi fallback
adr r2,root_table
ldr r2,[r2,r1,lsl #2]
ldr r1,[r7]
cmp r1,r2
bne fallback
mov r11,r0
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r9,[r7,#8]
ldr r8,[r7,#16]
cmp r8,#1
blo fallback
cmp r8,#32
bhi fallback
cmp r9,r8
bhs fallback
ldr r0,=0x89caf0
ldr r1,[r0]
cmp r1,#0
beq fallback
ldr r1,[r0,#16]
cmp r1,r9
bne fallback
@ Exact words observed at dispatcher: end x/y +20/24, start x/y +28/32.
ldr r0,[r4,#20]
ldr r1,[r4,#24]
ldr r2,[r4,#28]
ldr r3,[r4,#32]
cmp r0,#144
blo fallback
cmp r2,#144
blo fallback
movw r5,#1007
cmp r0,r5
bhi fallback
cmp r2,r5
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
rsbmi r0,r0,#0
subs r1,r1,r3
mov r6,#4
movmi r6,#5
rsbmi r1,r1,#0
cmp r1,#90
blo fallback
cmp r1,r0,lsl #1
blo fallback
@ Target top enabled item of adjacent page; never wrap.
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
@ Original full wrapper: native observed DOWN/UP command, current menu ID,
@ count of enabled native navigation steps. No direct context or LCD writes.
@ Native intermediate selection + original final direction queue, same as G18/G22e.
mov r0,r6
cmp r6,#4
moveq r6,#0x3e
movne r6,#0x3a
cmp r2,#1
beq queue_final
sub r2,r2,#1
mov r1,r11
mov r3,#0
push {r12,lr}
bl #0x1f31100
pop {r12,lr}
cmp r0,#1
bne consume
ldr r0,[r7,#4]
cmp r0,r11
bne consume
mov r1,r5
add r10,r7,#32
prior_loop:
cmp r6,#0x3e
subeq r1,r1,#1
addne r1,r1,#1
cmp r1,r8
bhs consume
ldrb r0,[r10,r1]
cmp r0,#0
bne prior_loop
ldr r0,[r7,#8]
cmp r0,r1
bne consume
queue_final:
ldr r0,=0x89e500
str r6,[r0]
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
b #0x895f00
root_table:
.word 0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc
.ltorg
