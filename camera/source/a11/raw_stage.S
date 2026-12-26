/* Project-authored historical excerpt; see camera/source/README.md and repository license. */
.syntax unified
.arm
.include "conf.inc"
.section .raw_entry,"ax"
.global raw_entry
raw_entry:
    movw sl,#0xc00
    movt sl,#0x500
    ldr r1,[sl]
    ldr r2,=0x05001000
    cmp r1,r2
    bne bad_entry
    ldr r2,[sl,#4]
    cmp r2,#0xd000
    bne bad_entry
    mov r0,#0
    mov r7,#0xd000
copy:
    ldm r1!,{r2-r6,r8,r9,ip}
    stm r0!,{r2-r6,r8,r9,ip}
    cmp r0,r7
    blo copy
    ldr pc,=0x05000100
bad_entry:
    ldr pc,=0x05000144
.ltorg
.section .delta_gate,"ax"
.global delta_gate
delta_gate:
    movw sl,#0xc00
    movt sl,#0x500
    ldr r1,[sl,#8]
    ldr r0,=PAYLOAD_START
    cmp r1,r0
    bne bad_delta
    ldr r2,[sl,#0xc]
    ldr r3,=PAYLOAD_LEN
    cmp r2,r3
    bne bad_delta
    ldr r0,[sl,#0x10]
    cmp r0,r2
    bne bad_delta
    adds r7,r1,r2
    bcs bad_delta
    mov r4,#0x20000
    ldr r5,=TARGET_END
    mov r8,r4
validate:
    adds r6,r1,#8
    bcs bad_delta
    cmp r6,r7
    bhi bad_delta
    ldr r0,[r1],#4
    ldr r2,[r1],#4
    cmp r2,#0
    beq terminator
    cmp r0,r8
    blo bad_delta
    adds r8,r0,r2
    bcs bad_delta
    cmp r8,r5
    bhi bad_delta
    adds r6,r1,r2
    bcs bad_delta
    cmp r6,r7
    bhi bad_delta
    adds r1,r6,#3
    bcs bad_delta
    bic r1,r1,#3
    cmp r1,r7
    bhi bad_delta
    b validate
terminator:
    cmp r0,#0
    bne bad_delta
    cmp r1,r7
    bne bad_delta
    ldr r1,=PAYLOAD_START
    mov r4,#0x20000
    ldr r5,=TARGET_END
    ldr pc,=0x05000838
bad_delta:
    ldr pc,=0x05000900
.ltorg
