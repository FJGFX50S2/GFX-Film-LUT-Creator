/* Read-only pairwise diagnostic. Same true/false gate and same pointers as UI07.
   Mismatch bits: 1 source != live; 2 source != staging; 4 live != staging.
   D228|mask. No buffer writes or success-gate relaxation. */
push {r1-r7,lr}
ldr r0,=0x2c99270
bl #0x21a1f38
movw r12,#0xd221
cmp r0,#1
bne check_no
ldr r0,=0x2c998fc
ldr r0,[r0,#0x24]
ldr r2,=0x28c82e0
movw r12,#0xd222
cmp r0,r2
bne check_no
ldr r1,=0x851000
ldr r3,=0x2909104
mov r4,#8192
mov r5,#0
check_loop:
ldr r0,[r1],#4
ldr r6,[r2],#4
ldr r7,[r3],#4
cmp r0,r6
orrne r5,r5,#1
cmp r0,r7
orrne r5,r5,#2
cmp r6,r7
orrne r5,r5,#4
subs r4,r4,#1
bne check_loop
cmp r5,#0
movweq r0,#1
popeq {r1-r7,pc}
movw r12,#0xd228
orr r12,r12,r5
check_no:
ldr r0,=0x88ff00
str r12,[r0,#16]
mov r0,#0
pop {r1-r7,pc}
.ltorg
