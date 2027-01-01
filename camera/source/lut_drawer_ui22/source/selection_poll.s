/* Original UI task periodic 0x8044, stock native UI event already handled.
   No extra events, no sleeps. Only owner of staged switch worker.
   UI19 render/XP4 and original context unchanged. */
push {r0-r12,lr}
mrs r11,apsr
ldr r6,=0x887800
ldr r5,[r6]
cmp r5,#0
beq done
ldr r0,=0x1cb2c70
cmp r4,r0
bne cancel
ldr r0,[r4]
movw r1,#0x8044
cmp r0,r1
bne done
bl @SCOPE@
cmp r0,#1
bne cancel
ldr r0,=0x5c184
ldr r0,[r0]
sub r0,r0,r5,lsr #16
uxth r0,r0
cmp r0,#500
bhi expired
ldr r7,=0x894b40
ubfx r8,r5,#10,#5
lsl r8,r8,#8
orr r8,r8,#1
ldr r0,[r7]
cmp r0,r8
bne cancel
ldr r0,[r7,#16]
cmp r0,r8
bne done
ldr r0,[r7,#4]
movw r1,#0xe300
cmp r0,r1
bne done
bl #0x20fcc1c
cmp r0,#1
bne done
bl @REDRAW@
cmp r0,#1
bne done
/* early read-only table validation; original worker repeats before SD and before commit */
bl #0x887400
cmp r0,#1
bne done
ldr r0,[r6]
cmp r0,r5
bne done
str r5,[r6,#4]
dmb sy
ubfx r0,r5,#0,#10
mov r1,r8
bl #0x88f200
mov r9,r0
mov r0,#0
str r0,[r6,#4]
ldr r0,=0x88ff00
ldr r2,[r0,#16]
/* If any transient guard raced with check, keep the still-current request. */
lsr r0,r9,#8
cmp r0,#0xcd
bne complete
movw r0,#0xd216
cmp r2,r0
beq keep
movw r0,#0xd22b
cmp r2,r0
beq keep
movw r0,#0xd223
cmp r2,r0
beq keep
movw r0,#0xd205
cmp r2,r0
beq keep
b complete
keep:
ldr r0,[r6]
cmp r0,r5
bne done
ldr r0,=0x88ff00
movw r1,#0xa700
str r1,[r0,#12]
b done
complete:
/* Publish result only if the request was not replaced; atomic conditional clear. */
ldrex r0,[r6]
cmp r0,r5
bne abandoned
mov r1,#0
strex r2,r1,[r6]
cmp r2,#0
bne done
str r9,[r7,#36]
b done
abandoned:
clrex
b done
expired:
ldr r0,=0x88ff00
movw r1,#0xcd00
str r1,[r0,#12]
movw r1,#0xd32a
str r1,[r0,#16]
cancel:
ldrex r0,[r6]
cmp r0,r5
bne abandoned
mov r1,#0
strex r2,r1,[r6]
done:
msr apsr_nzcvq,r11
pop {r0-r12,lr}
b #0x1f3c124
.ltorg
