/* Pure nav-only admission for observed normal native animation and earlier async redraw.
No queue posting, no ISP call, no native flag writes. Full native result word must be zero. */
push {r4,lr}
ldr r3,=0x189f528
ldrb r1,[r3,#0x3c]
ldr r2,[r3,#0x4c]
cmp r1,#1
cmpls r2,#0
bne unsafe
bl @REDRAW@
cmp r0,#1
beq done
movw r1,#0xd216
cmp r12,r1
bne anim
bl @REST@
cmp r0,#1
beq done
anim:
movw r1,#0xd214
cmp r12,r1
bne done
ldr r3,=0x189f528
ldrb r1,[r3,#0x3c]
ldr r2,[r3,#0x4c]
cmp r1,#1
cmpeq r2,#0
bne unsafe
bl @QUEUE@
b done
unsafe:
movw r12,#0xd21b
mov r0,#0
done:
pop {r4,pc}
.ltorg
