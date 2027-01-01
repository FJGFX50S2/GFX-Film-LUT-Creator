/* Stock 50SII photo/write idle predicate, same four flags as GFX100S. No writes except diagnostic. */
push {r1,lr}
bl #0x20fcc1c
cmp r0,#1
beq good
ldr r1,=0x88ff00
movw r12,#0xd223
str r12,[r1,#16]
mov r0,#0
pop {r1,pc}
good:
pop {r1,lr}
b #0x88fa00
.ltorg
