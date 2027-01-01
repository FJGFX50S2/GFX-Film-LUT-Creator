/* Post-file read gate: ensure still on exact chosen page and request not replaced/cancelled. */
push {r1-r3,lr}
bl @SCOPE@
cmp r0,#1
bne done
ldr r1,=0x887800
ldr r2,[r1,#4]
ldr r3,[r1]
cmp r2,#0
cmpne r2,r3
bne no
cmp r2,#0
beq no
ldr r1,=0x894b40
ldr r2,[r1]
cmp r2,r8
bne no
ldr r2,[r1,#16]
cmp r2,r8
bne no
ldr r2,[r1,#4]
movw r3,#0xe300
cmp r2,r3
bne no
mov r0,#1
b done
no:
mov r0,#0
done:
pop {r1-r3,pc}
.ltorg
