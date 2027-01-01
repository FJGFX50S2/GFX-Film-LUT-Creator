/* Native VGLIB overlay, after original drawing callback, before native flush.
   Only 1024x768 LCD scope; preserve native clear color and registers. No shadow-buffer copy. */
push {r0-r12,lr}
mrs r9,apsr
ldr r11,=0x88ff00
ldrb r0,[r5]
str r0,[r11,#36]
str sl,[r11,#40]
str r6,[r11,#44]
cmp sl,#1024
bne done
cmp r6,#768
bne done
cmp r0,#0
cmpne r0,#255
bne done
mov r0,#0
str r0,[r11,#56]
bl @SCOPE@
cmp r0,#1
bne done
ldr r6,=0x894b40
bl #0x88fe2c
ldr r7,[r6]
sub sp,sp,#16
movw r0,#0x1121
mov r1,#4
mov r2,sp
bl #0x136d544
cmp r7,#0
bne draw_panel
bl draw_edge_toggle
b restore
draw_panel:
mov r0,r7
bl panel
restore:
movw r0,#0x1121
mov r1,#4
mov r2,sp
bl #0x136d390
add sp,sp,#16
str r7,[r11,#52]
dmb sy
mov r0,#1
str r0,[r11,#56]
ldr r0,[r11,#48]
add r0,r0,#1
str r0,[r11,#48]
done:
msr apsr_nzcvq,r9
pop {r0-r12,lr}
b #0x136d030
/* r0 pointer RGBA. Restore original color after all drawing. */
color:
mov r2,r0
movw r0,#0x1121
mov r1,#4
b #0x136d390
/* Top-left coordinates converted to OpenVG bottom-left. */
rect:
rsb r1,r1,#768
sub r1,r1,r3
b #0x136e2a8
/* Native-style right edge LUT button, same 60px width as AREA.
   Fully inside the bottom drawer footprint, original stock AREA/DR untouched. */
draw_edge_toggle:
b #0x888000
/* card rendering layout: exactly existing touch zones */
panel:
push {r4-r11,lr}
sub sp,sp,#4
ubfx r4,r0,#8,#5
ldr r5,=0x8975c0
ldr r5,[r5]
ldr r6,=0x88e000
ldr r6,[r6]
ldr r0,=bg
bl color
mov r0,#0
mov r1,#640
mov r2,#1024
mov r3,#128
bl rect
mov r7,#0
mov r8,#97
cards:
cmp r7,#3
bhs controls
add r10,r4,r7
cmp r10,r6
bhs controls
cmp r10,r5
ldreq r0,=gold
ldrne r0,=edge
bl color
mov r0,r8
movw r1,#654
mov r2,#234
mov r3,#100
bl rect
ldr r0,=card
bl color
add r0,r8,#2
movw r1,#656
mov r2,#230
mov r3,#96
bl rect
ldr r0,=white
bl color
add r0,r8,#117
ldr r1,=0x88e020
add r1,r1,r10,lsl #5
bl label
add r7,r7,#1
add r8,r8,#252
b cards
controls:
ldr r0,=edge
bl color
mov r0,#8
movw r1,#661
mov r2,#72
mov r3,#86
bl rect
movw r0,#852
movw r1,#661
mov r2,#74
mov r3,#86
bl rect
movw r0,#942
movw r1,#661
mov r2,#74
mov r3,#86
bl rect
ldr r0,=dim
bl color
ldr r0,=white
cmp r4,#0
beq left_text
bl color
left_text:
mov r0,#44
ldr r1,=left
bl label
ldr r0,=dim
bl color
add r0,r4,#3
cmp r0,r6
bhs right_text
ldr r0,=white
bl color
right_text:
movw r0,#889
ldr r1,=right
bl label
ldr r0,=white
bl color
movw r0,#979
ldr r1,=close
bl label
add sp,sp,#4
pop {r4-r11,pc}
/* text centered; bounded 11 ASCII chars, 5x7 existing font. Native rectangle runs. */
label:
push {r4-r11,lr}
sub sp,sp,#4
mov r4,r0
mov r5,r1
mov r6,#0
label_len:
cmp r6,#11
bhs label_scale
add r1,r5,r6,lsl #1
ldrh r1,[r1]
cmp r1,#0
beq label_scale
add r6,r6,#1
b label_len
label_scale:
cmp r6,#0
beq label_exit
mov r7,#3
cmp r6,#9
movls r7,#4
cmp r6,#1
moveq r7,#6
add r8,r7,r7,lsl #1
lsl r8,r8,#1
mul r0,r6,r8
sub r0,r0,r7
sub r4,r4,r0,lsr #1
mov r9,#0
chars:
add r0,r5,r9,lsl #1
ldrh r0,[r0]
cmp r0,#97
blo uppercase
cmp r0,#122
subls r0,r0,#32
uppercase:
cmp r0,#32
movlo r0,#63
cmp r0,#95
movhi r0,#63
mov r1,r0
mov r0,r4
mov r2,r7
movw r3,#690
bl glyph
add r4,r4,r8
add r9,r9,#1
cmp r9,r6
blo chars
label_exit:
add sp,sp,#4
pop {r4-r11,pc}
glyph:
push {r4-r11,lr}
sub sp,sp,#4
mov r4,r0
sub r1,r1,#32
rsb r1,r1,r1,lsl #3
ldr r5,=@FONT@
add r5,r5,r1
mov r6,r2
mov r7,r3
mov r8,#7
row:
ldrb r9,[r5],#1
mov r10,#0
col:
cmp r10,#5
bhs row_end
tst r9,#16
bne run_start
lsl r9,r9,#1
add r10,r10,#1
b col
run_start:
mov r11,r10
run_loop:
lsl r9,r9,#1
add r10,r10,#1
cmp r10,#5
bhs run_draw
tst r9,#16
bne run_loop
run_draw:
mla r0,r11,r6,r4
mov r1,r7
sub r2,r10,r11
mul r2,r6,r2
mov r3,#4
bl rect
b col
row_end:
add r7,r7,#4
subs r8,r8,#1
bne row
add sp,sp,#4
pop {r4-r11,pc}
.align 2
left:.hword 60,0
right:.hword 62,0
close:.hword 88,0
toggle_outline:.word 0x3f800000,0x3f800000,0x3f800000,0x3f800000
toggle_bg:.word 0x3e40c0c1,0x3e40c0c1,0x3e40c0c1,0x3f800000
.align 2
white:.word 0x3f800000,0x3f800000,0x3f800000,0x3f800000
dim:.word 0x3f000000,0x3f0ccccd,0x3f19999a,0x3f800000
bg:.word 0x3db851ec,0x3e0f5c29,0x3e4ccccd,0x3f333333
edge:.word 0x3f266666,0x3f333333,0x3f400000,0x3f400000
card:.word 0x3e147ae1,0x3e6147ae,0x3e8f5c29,0x3f200000
gold:.word 0x3f70a3d7,0x3f4ccccd,0x3ec00000,0x3f800000
.ltorg
.org 0x700
/* Native submit, only after original descriptor/scope validation. Mark readiness for matching drawn state.
   No copying, no pointers substituted. */
ldr r0,=0x88ff00
ldr r1,[r0,#56]
cmp r1,#1
bne missing
mov r1,#0
str r1,[r0,#56]
ldr r7,[r0,#52]
ldr r1,[r6]
cmp r7,r1
bne mismatch
cmp r7,#0
movweq r0,#0xe200
movwne r0,#0xe300
str r7,[r6,#16]
dmb sy
str r0,[r6,#4]
ldr r0,[r6,#8]
add r0,r0,#1
str r0,[r6,#8]
str r8,[r6,#12]
b #0x89044c
missing:
movw r1,#0xe150
b trace
mismatch:
movw r1,#0xe151
trace:
str r1,[r0,#28]
ldr r2,[r0,#32]
add r2,r2,#1
str r2,[r0,#32]
str r1,[r6,#4]
mvn r1,#0
str r1,[r6,#16]
b #0x89044c
.ltorg
