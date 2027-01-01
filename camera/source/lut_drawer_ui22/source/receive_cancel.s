/* Observe actual successful stock UI receiver before the stock processes event.
   Stock class 1..0x5fff physical input cancels; internal events do not.
   Preserve all original arguments/results/flags and forward exact instruction. */
push {r0-r3,r12,lr}
mrs r12,apsr
cmp r6,#0
bne done
ldr r0,=0x1cb2c70
cmp r5,r0
bne done
ldr r0,[r5]
cmp r0,#0
beq done
cmp r0,#0x6000
bhs done
ldr r0,=0x887800
mov r1,#0
str r1,[r0]
dmb sy
done:
msr apsr_nzcvq,r12
pop {r0-r3,r12,lr}
mov r0,r6
b #0x20a8dc4
.ltorg
