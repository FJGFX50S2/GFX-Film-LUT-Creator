/* r0 card x, r1 actual visible packed page. Single atomic request word:
   upper16 tick, bit15 valid, bits10..14 page-offset, bits0..9 x.
   No sleep, card I/O or ISP. */
ldr r2,=0x5c184
ldr r2,[r2]
and r1,r1,#0x1f00
lsl r1,r1,#2
orr r1,r1,r0
orr r1,r1,#0x8000
orr r1,r1,r2,lsl #16
ldr r2,=0x887800
dmb sy
str r1,[r2]
ldr r2,=0x88ff00
movw r0,#0xa700
str r0,[r2,#12]
mov r1,#0
str r1,[r2,#16]
bx lr
.ltorg
