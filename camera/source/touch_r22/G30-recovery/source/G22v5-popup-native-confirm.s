@ Simulator-only: six observed native LCD popup geometries, not a universal guessed map.
@ Selected row only: experimental native MENU/OK message 1, observed in original sender before popup closes.
@ Zero payload except type; verify against independent native reference.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
bne fallback
ldr r0,=0x36112f8
ldr r0,[r0]
cmp r0,#9
bne fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r7,=0x1b03dc4
ldr r9,[r7]
ldr r0,[r7,#4]
ldr r1,=0x154c844
cmp r9,r1
bne range_ctx
movw r1,#0x15d
cmp r0,r1
bne fallback
movw r6,#432
b matched
range_ctx:
ldr r1,=0x15340f4
cmp r9,r1
bne quality_ctx
movw r1,#0x166
cmp r0,r1
bne fallback
movw r6,#560
b matched
quality_ctx:
ldr r1,=0x154f57c
cmp r9,r1
bne af_touch_ctx
movw r1,#0x15e
cmp r0,r1
bne fallback
movw r6,#432
b matched
af_touch_ctx:
ldr r1,=0x155451c
cmp r9,r1
bne shoot_crop_ctx
movw r1,#0x187
cmp r0,r1
bne fallback
movw r6,#432
b matched
shoot_crop_ctx:
ldr r1,=0x153328c
cmp r9,r1
bne flash_ctx
movw r1,#0x195
cmp r0,r1
bne fallback
movw r6,#432
b matched
flash_ctx:
ldr r1,=0x1505b2c
cmp r9,r1
bne fallback
movw r1,#0x198
cmp r0,r1
bne fallback
movw r6,#432
matched:
ldr r1,[r9,#28]
cmp r1,r0
bne fallback
ldrh r11,[r9]
ldrh r0,[r9,#2]
cmp r0,#0
bne fallback
ldr r9,[r7,#8]
ldr r8,[r7,#16]
cmp r8,#1
blo consume
cmp r8,#32
bhi consume
cmp r9,r8
bhs consume
ldr r0,[r4,#20]
ldr r1,[r4,#24]
cmp r0,r6
blo consume
movw r6,#1007
cmp r0,r6
bhi consume
@ Native popup top scroll index observed at +0x14: row8=>1, row9=>2.
ldr r10,[r7,#20]
mov r3,r8
cmp r3,#8
movhi r3,#8
add r0,r10,r3
cmp r0,r8
bhi consume
cmp r9,r10
blo consume
cmp r9,r0
bhs consume
@ Popup rows physically y57..670, 77px pitch; short native option list centered.
mov r2,#8
sub r2,r2,r3
lsr r2,r2,#1
mov r0,#77
mul r2,r0,r2
add r2,r2,#60
mov r5,#0
scroll_row:
cmp r1,r2
blo consume
add r0,r2,#67
cmp r1,r0
bls mapped
add r2,r2,#77
add r5,r5,#1
cmp r5,r3
blo scroll_row
b consume
mapped:
add r5,r5,r10
cmp r5,r8
bhs consume
add r10,r7,#32
ldrb r0,[r10,r5]
cmp r0,#0
bne consume
ldrb r0,[r10,r9]
cmp r0,#0
bne consume
cmp r5,r9
beq confirm
movlo r6,#5
movhi r6,#4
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
ldr r0,[r7]
ldrh r1,[r0]
cmp r1,r11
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
b consume
confirm:
adr r0,confirm_msg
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
.balign 4
confirm_msg:
.word 1,0,0,0,0,0,0,0,0,0,0,0,0,0
.ltorg
