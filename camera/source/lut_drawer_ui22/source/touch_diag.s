/* At actual raw sender diagnostic, existing Bxyz preserved for all valid contacts.
   For an intended tap with valid scope but missing render-ready, show precise reason, never change event handling. */
push {r0-r3,lr}
and r0,r11,#7
cmp r0,#3
bne done
tst r7,#3
beq done
and r0,r6,#15
cmp r0,#12
cmpne r0,#15
bne done
ldr r0,=0x88ff00
ldr r1,[r0,#28]
cmp r1,#0
bne record
ldr r1,[r5,#4]
cmp r1,#0
movweq r1,#0xe010
ldr r2,[r5]
ldr r3,[r5,#16]
cmp r2,r3
movwne r1,#0xe140
record:
movw r2,#0xcd00
str r2,[r0,#12]
str r1,[r0,#16]
done:
pop {r0-r3,pc}
.ltorg
