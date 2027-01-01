/* Actual native raw parser (single finger) observer. Store original coordinates before native event recognition.
   S+48 = 0 none / 1 contacting / 2 released, +52/+56 original xy, +60 latest packed xy.
   No original task/state changes. */
push {r0-r6,r8,r12,lr}
ldr r6,=@STATE@
cmp r7,#0
bne reset
bl @SCOPE@
cmp r0,#1
bne reset
ldrb r0,[fp,#-0x40]
cmp r0,#1
bne reset
ldrb r5,[fp,#-0x3e]
and r0,r5,#15
cmp r0,#1
bne reset
ldrb r0,[fp,#-0x3c]
ldrb r1,[fp,#-0x3d]
orr r1,r1,r0,lsl #8
ldrb r0,[fp,#-0x3a]
ldrb r4,[fp,#-0x3b]
orr r4,r4,r0,lsl #8
movw r0,#1024
cmp r1,r0
bhs reset
cmp r4,#768
bhs reset
orr r3,r1,r4,lsl #16
ldr r0,[r6,#48]
and r2,r0,#0xff
tst r5,#0x80
beq released
cmp r2,#1
streq r3,[r6,#60]
beq done
bl #0x8870a0
nop
nop
nop
str r2,[r6,#20]
str r1,[r6,#52]
str r4,[r6,#56]
str r3,[r6,#60]
dmb sy
mov r0,#1
str r0,[r6,#48]
b done
released:
cmp r2,#1
bne done
str r3,[r6,#60]
dmb sy
bic r0,r0,#0xff
orr r0,r0,#2
str r0,[r6,#48]
b done
reset:
mov r0,#0
str r0,[r6,#48]
done:
pop {r0-r6,r8,r12,lr}
cmp r7,#0
b #0x124c274
.ltorg
