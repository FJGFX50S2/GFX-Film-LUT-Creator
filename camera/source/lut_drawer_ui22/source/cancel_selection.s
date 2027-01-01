/* Every owned new touch operation cancels older queued target. */
ldr r0,=0x887800
mov r1,#0
str r1,[r0]
dmb sy
bx lr
.ltorg
