@ Simulator-only ordinary-child BACK route; whitelist from actual native contexts, film exclusions.
@ Other contexts, original film list and original physical actions untouched.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
mov r8,#0
movw r1,#0xb012
cmp r0,r1
beq event_ok
movw r1,#0xb00f
cmp r0,r1
bne fallback
mov r8,#1
event_ok:
ldr r7,=0x1b03dc4
ldr r9,[r7]
ldr r10,[r7,#4]
mov r11,#0
adr r0,root_table
mov r1,#6
root_lookup:
ldmia r0!,{r2,r3}
cmp r9,r2
cmpeq r10,r3
beq root_matched
subs r1,r1,#1
bne root_lookup
adr r0,child_table
mov r1,#1
lookup:
ldmia r0!,{r2,r3}
cmp r9,r2
cmpeq r10,r3
beq matched
subs r1,r1,#1
bne lookup
b fallback
root_matched:
mov r11,#1
ldr r0,=0x89caf0
ldr r1,[r0]
cmp r1,#0
beq fallback
ldr r1,[r0,#16]
ldr r2,[r7,#8]
cmp r1,r2
bne fallback
matched:
@ Current descriptor's native header and live UI context ID must agree.
ldr r0,[r9,#28]
cmp r0,r10
bne fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r0,[r4,#20]
ldr r1,[r4,#24]
cmp r8,#1
bne swipe
@ Tap BACK only on a verified footer layout (ordinary roots and SETUP user list).
cmp r11,#1
beq footer
ldr r2,=0x17d88bc
cmp r9,r2
bne fallback
footer:
movw r2,#725
cmp r0,r2
blo fallback
movw r2,#950
cmp r0,r2
bhi fallback
movw r2,#718
cmp r1,r2
blo fallback
movw r2,#761
cmp r1,r2
bhi fallback
b send_back
swipe:
ldr r2,[r4,#28]
ldr r3,[r4,#32]
@ Gesture begins near left edge of right region and remains inside content.
cmp r2,#144
blo fallback
cmp r2,#240
bhi fallback
movw r5,#1007
cmp r0,r5
bhi fallback
cmp r1,#101
blo fallback
cmp r3,#101
blo fallback
movw r5,#708
cmp r1,r5
bhi fallback
cmp r3,r5
bhi fallback
subs r0,r0,r2
cmp r0,#120
blt fallback
subs r1,r1,r3
rsbmi r1,r1,#0
cmp r0,r1,lsl #1
blo fallback
@ exact native BACK args observed from this popup, including parent IQ ID.
@ Original physical BACK producer at 0x2205208 writes message type
@ and second word 0 then calls original send (remaining stack uninitialised).
@ Zero-fill remainder, do not copy runtime pointer garbage from native observer.
send_back:
adr r0,back_message
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x895f00
back_message:
.word 9,0,0,0,0,0,0,0,0,0,0,0,0,0
root_table:
.word 0x153885c,0x5e,0x1534884,0x5f,0x154fa5c,0x60,0x1534384,0x61,0x17dbaf4,0x62,0x17d85fc,0x63
child_table:
.word 0x17d88bc,0x19d
.ltorg
