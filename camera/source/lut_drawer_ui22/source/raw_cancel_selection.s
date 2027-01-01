/* Same original nav cancellation plus new selection state. Preserve r1/r3 raw XY. */
mov r2,#0
ldr r0,=0x88ff14
str r2,[r0]
ldr r0,=0x887800
str r2,[r0]
dmb sy
bx lr
.ltorg
