@ Simulator-only ordinary-child BACK route; whitelist from actual native contexts, film exclusions.
@ Other contexts, original film list and original physical actions untouched.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb012
cmp r0,r1
bne fallback
ldr r7,=0x1b03dc4
ldr r9,[r7]
ldr r10,[r7,#4]
adr r0,child_table
mov r1,#34
lookup:
ldmia r0!,{r2,r3}
cmp r9,r2
cmpeq r10,r3
beq matched
subs r1,r1,#1
bne lookup
@ Ordinary deeper child validation, only descriptor table in observed stock RAM range.
@ Do not admit the film full screen, unknown special modes, or unrelated pointers.
ldr r2,=0x1500000
ldr r3,=0x1800000
mov r0,r9
mov r1,#8
walk:
ldr r5,=0x15375f4
cmp r0,r5
beq fallback
ldr r5,=0x17d6b24
cmp r0,r5
beq fallback
cmp r0,r2
blo fallback
cmp r0,r3
bhs fallback
tst r0,#3
bne fallback
ldrh r5,[r0,#2]
cmp r5,#0
cmpne r5,#8
bne fallback
ldr r5,[r0,#28]
cmp r5,#0
beq fallback
cmp r0,r9
cmpeq r5,r10
bne not_current
b own_valid
not_current:
cmp r0,r9
beq fallback
own_valid:
ldr r5,[r0,#8]
cmp r5,#1
blo fallback
cmp r5,#8
bhi fallback
ldr r5,[r0,#16]
cmp r5,r0
beq fallback
adr r6,roots
mov r0,#6
root_scan:
ldr r4,[r6],#4
cmp r5,r4
beq matched
subs r0,r0,#1
bne root_scan
mov r0,r5
subs r1,r1,#1
bne walk
b fallback
matched:
ldr r4,[sp,#16]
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
roots:
.word 0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc
back_message:
.word 9,0,0,0,0,0,0,0,0,0,0,0,0,0
child_table:
.word 0x15766a4,0x37b
.word 0x1505b2c,0x198
.word 0x1505c14,0x199
.word 0x152f84c,0x18d
.word 0x152ff0c,0x176
.word 0x152fff4,0x17a
.word 0x15303b4,0x17c
.word 0x1532c84,0x164
.word 0x1533084,0x163
.word 0x15340f4,0x166
.word 0x1535aec,0x18f
.word 0x1535bd4,0x17b
.word 0x1536ce4,0x18e
.word 0x153798c,0x227
.word 0x15382a4,0x178
.word 0x153aff4,0x18c
.word 0x154b434,0x179
.word 0x154c844,0x15d
.word 0x154f57c,0x15e
.word 0x154f69c,0x15f
.word 0x154fc0c,0x189
.word 0x154fdd4,0x18a
.word 0x154fe14,0x188
.word 0x155465c,0x177
.word 0x17d5370,0x197
.word 0x17d6b64,0x1a6
.word 0x17d88bc,0x19d
.word 0x17d8d04,0x1a0
.word 0x17d8ee4,0x1a3
.word 0x17db0d4,0x1a1
.word 0x17db35c,0x1a2
.word 0x17db92c,0x19f
.word 0x17dbad4,0x19e
@ Native USB power flag11 popup, exact original physical BACK parent restoration observed.
.word 0x157eb64,0x2a1
.ltorg
