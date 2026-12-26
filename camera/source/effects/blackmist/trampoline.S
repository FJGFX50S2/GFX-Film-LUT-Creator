/* SPDX-License-Identifier: GPL-2.0-only; new assembly, references published 100S curve */

    push {r0-r5,r12,lr}
    mrs r5, apsr
    cmp r0,#0
    beq done
    movw r12,#0xcf7
    ldrsb r12,[r0,r12]
    cmn r12,#4
    bne done
    cmp r7,#0
    beq done
    ldr r1,[r7,#4]
    cmp r1,#0
    beq done
    add r1,r1,#0x400
    ldrsb r2,[r1,#64]
    cmp r2,#0
    beq done
    adr r3, curve
    mov r4,#256
loop:
    ldrb r0,[r3],#1
    mul r0,r2,r0
    cmp r0,#0
    rsblt r0,r0,#0
    add r0,r0,#32
    lsr r0,r0,#6
    cmp r0,#124
    movhi r0,#124
    cmp r2,#0
    rsblt r0,r0,#0
    strb r0,[r1],#1
    subs r4,r4,#1
    bne loop
done:
    msr apsr_nzcvq,r5
    pop {r0-r5,r12,lr}
    b 0x022bf740
curve:
