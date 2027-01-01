@ Simulator-only candidate source. Scope is film full-screen return; no fixed time,
@ no fixture counters, no forced context, no renderer writes.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,=0x1b03dc4
ldr r1,[r0]
ldr r2,=0x15375f4
ldr r3,=0x89e420
cmp r1,r2
bne parent_check
ldr r2,[r3]
cmp r2,#0
bne allow
ldr r2,=0x89caf0
ldr r1,[r2]
str r1,[r3,#4]
mov r1,#1
str r1,[r3]
b allow
parent_check:
ldr r2,=0x153885c
cmp r1,r2
bne clear_latch
ldr r2,[r3]
cmp r2,#1
bne allow
ldr r2,=0x89caf0
ldr r1,[r2]
ldr r5,[r3,#4]
cmp r1,r5
beq maybe_reject
ldr r1,[r2,#16]
ldr r5,[r0,#8]
cmp r1,r5
bne maybe_reject
clear_latch:
mov r2,#0
str r2,[r3]
b allow
maybe_reject:
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
bne allow
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
allow:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
ldr lr,=0x1f71348
b #0x20ac9b4
.ltorg
