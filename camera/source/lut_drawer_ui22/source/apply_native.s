/* UI04 verified native helper */
apply:
push {r4-r6,lr}
ldr r4,=0x2c99270
mov r0,r4
bl #0x21a1f38
cmp r0,#1
bne apply_no
ldr r5,=0x2c998fc
ldr r0,[r5,#0x24]
ldr r1,=0x28c82e0
cmp r0,r1
bne apply_no
mov r0,r4
mov r1,r5
bl #0x21a1f48
mov r0,r4
mov r1,r5
bl #0x21a1f58
ldr r0,[r5,#0x24]
ldr r1,=0x28c82e0
cmp r0,r1
bne apply_no
sub r0,r5,#0x384
mov r1,#0x400
mov r2,#0
bl #0x218b0e8
mov r0,#0x400
mov r1,#0
bl #0x218b124
bl #0x88fa00
pop {r4-r6,pc}
apply_no:
mov r0,#0
pop {r4-r6,pc}
.ltorg
