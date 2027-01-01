@ Simulator-only left focus right item touch; absolute row based on native
@ remembered right-list page, not first-page assumption. No synthetic widget UI.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
moveq r3,#0
beq message_ok
movw r1,#0xb012
cmp r0,r1
bne fallback
mov r3,#1
message_ok:
ldr r0,=0x89e420
ldr r0,[r0]
cmp r0,#0
bne fallback
ldr r7,=0x1b03dc4
ldr r0,[r7]
ldr r1,=0x15512e4
cmp r0,r1
bne fallback
ldr r0,[r7,#4]
cmp r0,#0
bne fallback
ldr r6,[r7,#8]
cmp r6,#5
bhi fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r0,=0x89caf0
ldr r1,[r0]
cmp r1,#0
beq fallback
ldr r1,[r0,#16]
cmp r1,r6
bne fallback
add r11,r6,#0x5e
ldr r0,[r4,#20]
ldr r1,[r4,#24]
cmp r0,#144
blo fallback
movw r2,#1007
cmp r0,r2
bhi fallback
cmp r3,#1
beq swipe_map
mov r2,#101
mov r5,#0
row_loop:
cmp r1,r2
blo consume
add r0,r2,#67
cmp r1,r0
bls mapped
add r2,r2,#77
add r5,r5,#1
cmp r5,#8
blo row_loop
b consume
swipe_map:
@ Both swipe ends must be in the content, vertical dominant.
ldr r2,[r4,#28]
ldr r3,[r4,#32]
cmp r2,#144
blo fallback
movw r5,#1007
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
mov r5,#9
movmi r5,#10
rsbmi r1,r1,#0
cmp r1,#90
blo fallback
cmp r1,r0,lsl #1
blo fallback
b mapped
mapped:
@ Preserve exact tested SETUP row0 native queue path from G21h.
cmp r6,#4
cmpeq r5,#0
beq enter_focus
@ Original G21h native RIGHT intermediate handoff, now read absolute row.
mov r0,#0x16
mov r1,#0
mov r2,#0x25
mov r3,#0
push {r12,lr}
bl #0x1f31100
pop {r12,lr}
ldr r0,[r7]
sub r1,r11,#0x5e
adr r2,root_table
ldr r2,[r2,r1,lsl #2]
cmp r0,r2
bne consume
ldr r0,[r7,#4]
cmp r0,r11
bne consume
ldr r9,[r7,#8]
ldr r8,[r7,#16]
cmp r8,#32
bhi rollback
cmp r9,r8
bhs rollback
bic r0,r9,#7
cmp r5,#9
beq swipe_next
cmp r5,#10
beq swipe_prev
add r5,r5,r0
b mapped_absolute
swipe_next:
add r5,r0,#8
cmp r5,r8
bhs rollback
b scan_target
swipe_prev:
cmp r0,#8
blo rollback
sub r5,r0,#8
scan_target:
add r2,r5,#8
cmp r2,r8
movhi r2,r8
add r10,r7,#32
scan_loop:
cmp r5,r2
bhs rollback
ldrb r1,[r10,r5]
cmp r1,#0
beq mapped_absolute
add r5,r5,#1
b scan_loop
mapped_absolute:
cmp r5,r8
bhs rollback
add r10,r7,#32
ldrb r0,[r10,r5]
cmp r0,#0
bne rollback
ldrb r0,[r10,r9]
cmp r0,#0
bne rollback
@ First touch only focus/selection, never enter even when selected native row equals target.
cmp r5,r9
beq consume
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
b queue_final
enter_focus:
mov r6,#0x3c
queue_final:
ldr r0,=0x89e500
str r6,[r0]
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
b consume
rollback:
mov r0,#0x17
mov r1,r11
mov r2,#0x25
mov r3,#0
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
root_table:
.word 0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc
.ltorg
