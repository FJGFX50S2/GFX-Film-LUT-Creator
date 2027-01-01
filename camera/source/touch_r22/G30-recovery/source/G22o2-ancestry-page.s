@ Simulator-only whitelist ordinary list gesture with native metadata. Original context, native
@ parent ID and directional/BACK args were actually observed in ARM.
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
mov r1,#29
lookup:
ldmia r0!,{r2,r3}
cmp r9,r2
cmpeq r10,r3
beq matched
subs r1,r1,#1
bne lookup
@ Structurally verified current descriptor and ordinary nested parent chain.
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
ldr r0,[r9,#28]
cmp r0,r10
bne fallback
ldrh r11,[r9]
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r9,[r7,#8]
ldr r8,[r7,#16]
cmp r8,#1
blo fallback
cmp r8,#32
bhi fallback
cmp r9,r8
bhs fallback
ldr r0,[r4,#20]
ldr r1,[r4,#24]
ldr r2,[r4,#28]
ldr r3,[r4,#32]
ldr r4,[r7]
ldrh r10,[r4,#2]
cmp r2,#144
blo fallback
cmp r0,#144
blo fallback
movw r5,#1007
cmp r2,r5
bhi fallback
cmp r0,r5
bhi fallback
cmp r1,#101
blo fallback
cmp r3,#101
blo fallback
movw r5,#708
cmp r10,#0
movweq r5,#670
cmp r1,r5
bhi fallback
cmp r3,r5
bhi fallback
subs r5,r0,r2
mov r0,r5
rsbmi r0,r0,#0
subs r1,r1,r3
mov r6,#4
movmi r6,#5
rsbmi r1,r1,#0
cmp r1,#90
blo check_back
cmp r1,r0,lsl #1
blo check_back
@ Actual popup content starts x432. Reject swipes across background.
@ Descriptor flag 0 popup, flag8 full list. Right-content gesture
@ must start inside the native popup when flag0; end was already bounded.
cmp r10,#0
bne page_calc
cmp r2,#432
blo fallback
ldr r0,[sp,#16]
ldr r0,[r0,#20]
cmp r0,#432
blo fallback
page_calc:
ldrb r3,[r4,#8]
cmp r3,#1
blo fallback
cmp r3,#8
bhi fallback
mov r5,r9
remainder:
cmp r5,r3
subhs r5,r5,r3
bhs remainder
rsb r5,r5,r9
cmp r6,#4
beq next_page
cmp r5,r3
blo consume
sub r5,r5,r3
b find_target
next_page:
add r5,r5,r3
cmp r5,r8
bhs consume
find_target:
add r3,r5,r3
cmp r3,r8
movhi r3,r8
add r10,r7,#32
find_loop:
cmp r5,r3
bhs consume
ldrb r0,[r10,r5]
cmp r0,#0
beq found
add r5,r5,#1
b find_loop
found:
cmp r5,r9
beq consume
mov r2,#0
mov r1,r9
count_loop:
cmp r6,#4
addeq r1,r1,#1
subne r1,r1,#1
ldrb r0,[r10,r1]
cmp r0,#0
addeq r2,r2,#1
cmp r1,r5
bne count_loop
cmp r2,#0
beq consume
@ Follow existing G18 method: native intermediate steps then real final direction
@ so child preview/footer receives its original key notification.
mov r0,r6
cmp r6,#4
moveq r6,#0x3e
movne r6,#0x3a
cmp r2,#1
beq queue_final
sub r2,r2,#1
mov r1,r11
mov r3,#0
push {r12,lr}
bl #0x1f31100
pop {r12,lr}
cmp r0,#1
bne consume
ldr r0,[r7]
cmp r0,r4
bne consume
@ Native intermediate target is the previous ENABLED row, not adjacent
@ absolute index if a grey item lies in between.
mov r1,r5
add r10,r7,#32
prior_loop:
cmp r6,#0x3e
subeq r1,r1,#1
addne r1,r1,#1
cmp r1,r8
bhs consume
ldrb r0,[r10,r1]
cmp r0,#0
bne prior_loop
ldr r0,[r7,#8]
cmp r0,r1
bne consume
queue_final:
ldr r0,=0x89e500
str r6,[r0]
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
b consume
check_back:
b fallback
consume:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x895f00
roots:
.word 0x153885c,0x1534884,0x154fa5c,0x1534384,0x17dbaf4,0x17d85fc
child_table:
.word 0x15766a4,0x37b
.word 0x1505b2c,0x198
.word 0x1505c14,0x199
.word 0x152f84c,0x18d
.word 0x152ff0c,0x176
.word 0x152fff4,0x17a
.word 0x15303b4,0x17c
.word 0x15340f4,0x166
.word 0x1535aec,0x18f
.word 0x1535bd4,0x17b
.word 0x1536ce4,0x18e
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
.word 0x17d6b64,0x1a6
.word 0x17d88bc,0x19d
.word 0x17d8d04,0x1a0
.word 0x17d8ee4,0x1a3
.word 0x17db0d4,0x1a1
.word 0x17db35c,0x1a2
.word 0x17db92c,0x19f
.word 0x17dbad4,0x19e
.ltorg
