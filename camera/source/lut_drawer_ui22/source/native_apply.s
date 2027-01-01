/* Native DIAG04 validated check/apply chain, existing source/staging swap and R22 name/index publish.
   Fixed offsets for caller: check3=0x88fa00, apply=0x88faa0, swap=0x88fb40, publish=0x88fba0. */
check3:
push {r1-r5,lr}
ldr r0,=0x2c99270
bl #0x21a1f38
cmp r0,#1
bne check_no
ldr r0,=0x2c998fc
ldr r0,[r0,#0x24]
ldr r2,=0x28c82e0
cmp r0,r2
bne check_no
ldr r1,=0x851000
ldr r3,=0x2909104
mov r4,#8192
check_loop:
ldr r0,[r1],#4
ldr r5,[r2],#4
cmp r0,r5
ldreq r5,[r3],#4
cmpeq r0,r5
bne check_no
subs r4,r4,#1
bne check_loop
mov r0,#1
pop {r1-r5,pc}
check_no:
mov r0,#0
pop {r1-r5,pc}
.ltorg
.org 0xa0
apply:
push {r4-r6,lr}
ldr r4,=0x2c99270
mov r0,r4
bl #0x21a1f38
cmp r0,#1
bne apply_no
ldr r5,=0x2c998fc
ldr r0,[r5,#0x24]
ldr r1,=0x28c82e0
cmp r0,r1
bne apply_no
mov r0,r4
mov r1,r5
bl #0x21a1f48
mov r0,r4
mov r1,r5
bl #0x21a1f58
ldr r0,[r5,#0x24]
ldr r1,=0x28c82e0
cmp r0,r1
bne apply_no
sub r0,r5,#0x384
mov r1,#0x400
mov r2,#0
bl #0x218b0e8
mov r0,#0x400
mov r1,#0
bl #0x218b124
bl #0x88fa00
pop {r4-r6,pc}
apply_no:
mov r0,#0
pop {r4-r6,pc}
.ltorg
.org 0x140
swap:
push {r4-r5,lr}
ldr r0,=0x851000
ldr r1,=0x827020
mov r2,#8192
swap_loop:
ldr r3,[r0]
ldr r4,[r1]
str r4,[r0],#4
str r3,[r1],#4
subs r2,r2,#1
bne swap_loop
dmb ish
pop {r4-r5,pc}
.ltorg
.org 0x1a0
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
