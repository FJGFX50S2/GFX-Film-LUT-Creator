/* UI04 verified native helper */
publish:
push {r4-r8,lr}
mov r8,r0
ldr r4,=0x88e020
add r4,r4,r8,lsl #5
ldr r5,=0x88e580
mov r6,#12
names:
ldr r7,[r5],#4
mov r0,#0
mov r1,#0
zero_name:
strh r1,[r7,r0]
add r0,r0,#2
cmp r0,#32
blo zero_name
mov r0,#0
copy_name:
ldrh r1,[r4,r0]
strh r1,[r7,r0]
cmp r1,#0
beq name_done
add r0,r0,#2
cmp r0,#22
blo copy_name
name_done:
subs r6,r6,#1
bne names
ldr r0,=0x8975c0
str r8,[r0]
dmb ish
pop {r4-r8,pc}
.ltorg
