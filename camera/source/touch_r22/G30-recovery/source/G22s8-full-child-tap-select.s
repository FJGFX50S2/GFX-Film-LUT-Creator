@ Simulator-only tap selection for eight actually observed full-list children.
@ Native descriptor determines command ID; do not use root-category ID.
push {r0-r12,lr}
mrs r12,apsr
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
bne fallback
ldr r0,=0x89e420
ldr r0,[r0]
cmp r0,#0
bne fallback
ldr r7,=0x1b03dc4
ldr r9,[r7]
ldr r0,[r7,#4]
ldr r1,=0x15766a4
cmp r9,r1
bne user_list
movw r1,#0x37b
cmp r0,r1
bne fallback
mov r6,#101
b child_ok
user_list:
ldr r1,=0x17d88bc
cmp r9,r1
bne sound_list
movw r1,#0x19d
cmp r0,r1
bne fallback
mov r6,#101
b child_ok
sound_list:
ldr r1,=0x17dbad4
cmp r9,r1
bne screen_list
movw r1,#0x19e
cmp r0,r1
bne fallback
mov r6,#178
b child_ok
screen_list:
ldr r1,=0x17db92c
cmp r9,r1
bne dial_list
movw r1,#0x19f
cmp r0,r1
bne fallback
mov r6,#101
b child_ok
dial_list:
ldr r1,=0x17d8d04
cmp r9,r1
bne power_list
movw r1,#0x1a0
cmp r0,r1
bne fallback
mov r6,#101
b child_ok
power_list:
ldr r1,=0x17db0d4
cmp r9,r1
bne save_list
movw r1,#0x1a1
cmp r0,r1
bne fallback
mov r6,#255
b child_ok
save_list:
ldr r1,=0x17db35c
cmp r9,r1
bne connection_list
movw r1,#0x1a2
cmp r0,r1
bne fallback
mov r6,#101
b child_ok
connection_list:
ldr r1,=0x17d8ee4
cmp r9,r1
bne fallback
movw r1,#0x1a3
cmp r0,r1
bne fallback
mov r6,#101
child_ok:
ldr r1,[r9,#28]
cmp r1,r0
bne fallback
ldr r1,[r9,#8]
cmp r1,#8
bne fallback
ldrh r11,[r9]
ldr r0,=0x36112f8
ldr r0,[r0]
cmp r0,#9
bne fallback
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
bne fallback
ldr r9,[r7,#8]
ldr r0,[r7]
ldr r1,=0x17d88bc
cmp r0,r1
bne row_ok
cmp r9,#9
cmpne r9,#10
beq fallback
row_ok:
ldr r8,[r7,#16]
cmp r8,#32
bhi fallback
cmp r9,r8
bhs fallback
ldr r0,[r4,#20]
ldr r1,[r4,#24]
cmp r0,#144
blo fallback
movw r2,#1007
cmp r0,r2
bhi fallback
mov r2,r6
mov r5,#0
row_loop:
cmp r1,r2
blo consume
add r0,r2,#67
cmp r1,r0
bls mapped
add r2,r2,#77
add r5,r5,#1
cmp r5,#8
blo row_loop
b consume
mapped:
bic r0,r9,#7
add r5,r5,r0
cmp r5,r8
bhs consume
add r10,r7,#32
ldrb r0,[r10,r5]
cmp r0,#0
bne consume
ldrb r0,[r10,r9]
cmp r0,#0
bne consume
cmp r5,r9
beq enter
movlo r6,#5
movhi r6,#4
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
ldrh r1,[r0]
cmp r1,r11
bne consume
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
b queue_final
enter:
@ Actual MY-add row9 original RIGHT goes to choose-position page (not save).
@ Actual SETUP sound row1 original RIGHT enters self-timer sound popup 0x157e32c/0x25f.
@ Keep every other selected row and SETUP special settings native pending individual evidence.
ldr r0,[r7]
ldr r1,=0x15766a4
cmp r0,r1
bne sound_enter
cmp r9,#9
bne consume
b enter_send
sound_enter:
ldr r1,=0x17dbad4
cmp r0,r1
bne dial_enter
cmp r9,#1
bne consume
b enter_send
dial_enter:
@ Original physical RIGHT from row6 => shutter AF 0x1570874/0x283.
ldr r1,=0x17d8d04
cmp r0,r1
bne power_enter
cmp r9,#6
bne consume
b enter_send
power_enter:
@ Original physical RIGHT from row1 => standby choice 0x157e1f4/0x290.
ldr r1,=0x17db0d4
cmp r0,r1
bne connection_enter
cmp r9,#1
bne consume
b enter_send
connection_enter:
@ Original physical RIGHT from row4 => USB power choice 0x157eb64/0x2a1.
@ Reset/network connection entries are not auto-entered.
ldr r1,=0x17d8ee4
cmp r0,r1
bne save_enter
cmp r9,#4
bne consume
b enter_send
save_enter:
@ Original physical RIGHT row1 => keep original image 0x157d3cc/0x294;
@ no commit, formatting or file management entry is enabled here.
ldr r1,=0x17db35c
cmp r0,r1
bne consume
cmp r9,#1
bne consume
enter_send:
mov r6,#0x3c
queue_final:
ldr r0,=0x89e500
str r6,[r0]
push {r12,lr}
bl #0x12cdcf4
pop {r12,lr}
consume:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x1f71104
fallback:
msr apsr_nzcvq,r12
pop {r0-r12,lr}
b #0x895f00
.ltorg
