/* UI04 verified native helper */
swap:
push {r4-r5,lr}
ldr r0,=0x851000
ldr r1,=0x827020
mov r2,#8192
swap_loop:
ldr r3,[r0]
ldr r4,[r1]
str r4,[r0],#4
str r3,[r1],#4
subs r2,r2,#1
bne swap_loop
dmb ish
pop {r4-r5,pc}
.ltorg
