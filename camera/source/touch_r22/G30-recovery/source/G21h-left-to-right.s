# Entry replaces original BL at 0x89d010; original outer wrapper has already
# saved registers and confirmed native B00F type. All six roots independently observed; guard current published left category.
ldr r3,=0x1b03dc4
ldr r2,[r3]
ldr r0,=0x15512e4
cmp r2,r0
bne ordinary
ldr r2,[r3,#4]
cmp r2,#0
bne ordinary
ldr r2,[r3,#8]
cmp r2,#5
bhi ordinary
ldr r2,=0x1b04974
ldrb r2,[r2]
cmp r2,#1
bne ordinary
ldr r1,=0x1cbc4a0
ldrh r2,[r1]
cmp r2,r4
bne ordinary
ldr r2,[r1,#8]
cmp r2,#144
blo ordinary
movw r3,#1007
cmp r2,r3
bhi ordinary
ldr r0,[r1,#12]
mov r5,#0
mov r3,#101
maprow:
cmp r0,r3
blo ordinary
add r2,r3,#67
cmp r0,r2
bls mapped
add r3,r3,#77
add r5,r5,#1
cmp r5,#8
blo maprow
b ordinary
mapped:
# Require a genuine F1 shadow publication of the active left root, not a stale preview.
ldr r2,=0x89caf0
ldr r3,[r2]
cmp r3,#0
beq ordinary
ldr r3,[r2,#16]
ldr r0,=0x1b03dc4
ldr r0,[r0,#8]
cmp r3,r0
bne ordinary
mov r6,r0
ldr r2,=0x89e400
ldr r3,[r2]
add r3,r3,#1
str r3,[r2]
str r5,[r2,#4]
# Wrench first-row physical RIGHT queue path: original visible focus transaction.
cmp r6,#4
cmpeq r5,#0
beq #0x89e138
# Observed arguments from the original physical RIGHT path, no manual context writes.
mov r0,#0x16
mov r1,#0
mov r2,#0x25
mov r3,#0
bl #0x1f31100
ldr r2,=0x89e400
str r0,[r2,#8]
ldr r7,=0x1b03dc4
ldr r0,[r7]
str r0,[r2,#12]
adr r1,observed_roots
ldr r1,[r1,r6,lsl #2]
cmp r0,r1
bne end_touch
ldr r0,[r7,#4]
add r1,r6,#0x5e
cmp r0,r1
bne end_touch
ldr r9,[r7,#8]
str r9,[r2,#16]
ldr r1,[r7,#16]
cmp r5,r1
bhs rollback
cmp r9,#8
bhs rollback
add r3,r7,#32
ldrb r1,[r3,r5]
cmp r1,#0
bne rollback
ldrb r1,[r3,r9]
cmp r1,#0
bne rollback
# First tap always selects only. If native focus already selected this row, stop.
cmp r9,r5
beq end_touch
# Reuse exact existing G18 eligible-row navigation path from mapped label.
mov r1,#1
str r1,[r2,#20]
b #0x89e048
rollback:
# Native LEFT transaction was independently observed with exactly these arguments.
mov r0,#0x17
add r1,r6,#0x5e
mov r2,#0x25
mov r3,#0
bl #0x2153754
ldr r2,=0x89e400
str r0,[r2,#24]
ldr r7,=0x1b03dc4
ldr r0,[r7]
str r0,[r2,#28]
end_touch:
b #0x89d2dc
ordinary:
bl #0x89d340
b #0x89d014
observed_roots:
.word 0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc
.ltorg
