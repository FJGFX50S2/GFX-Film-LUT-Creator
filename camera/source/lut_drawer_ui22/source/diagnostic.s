/* Bxyz: x=native event code low nibble; y 1=LR,2=scope,4=rendered-ready,8=raw valid;
   z 1=raw start right side/panel region,2=sender current right side/panel region,4=raw phase1,8=raw phase2.
   Passive read-only. Do not replace action codes for an already claimed contact. */
push {r0-r4,r6-r9,r11,r12,lr}
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#0
bne done
ldr r0,[r5,#48]
tst r0,#0x100
bne done
mov r11,#0
ldr r0,=0x124cd38
cmp r12,r0
orreq r11,r11,#1
bl @SCOPE@
cmp r0,#1
orrne r11,r11,#0
orreq r11,r11,#2
ldr r0,[r5]
ldr r1,[r5,#16]
cmp r0,r1
bne raw
ldr r1,[r5,#4]
cmp r0,#0
movweq r2,#0xe200
movwne r2,#0xe300
cmp r1,r2
orreq r11,r11,#4
raw:
ldr r0,[r5,#48]
and r0,r0,#0xff
mov r7,#0
cmp r0,#1
orreq r7,r7,#4
cmp r0,#2
orreq r7,r7,#8
cmp r7,#0
beq sender_pos
orr r11,r11,#8
ldr r1,[r5,#52]
ldr r2,[r5,#56]
bl region
cmp r0,#1
orreq r7,r7,#1
sender_pos:
mov r1,r8
mov r2,r9
bl region
cmp r0,#1
orreq r7,r7,#2
and r0,r6,#15
lsl r0,r0,#8
orr r0,r0,r11,lsl #4
orr r0,r0,r7
orr r0,r0,#0xb000
str r0,[r5,#36]
bl #0x88f740
done:
pop {r0-r4,r6-r9,r11,r12,pc}
region:
ldr r0,[r5]
cmp r0,#0
beq closed
movw r0,#1024
cmp r1,r0
bhs no
movw r0,#640
cmp r2,r0
blo no
movw r0,#768
cmp r2,r0
bhs no
b yes
closed:
movw r0,#970
cmp r1,r0
blo no
cmp r1,#1024
bhs no
movw r0,#660
cmp r2,r0
blo no
movw r0,#768
cmp r2,r0
bhs no
yes:
mov r0,#1
bx lr
no:
mov r0,#0
bx lr
.ltorg
