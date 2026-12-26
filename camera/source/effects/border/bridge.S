/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
.syntax unified
.arm
.section .stream_bridge,"ax"
.global stream_bridge
stream_bridge:
 ldr ip,[pc,#0]
 bx ip
 .word stream
