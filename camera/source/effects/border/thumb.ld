/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
ENTRY(stream_bridge)
SECTIONS {
 . = 0x00892a00; .draw_box : { *(.draw_box) }
 . = 0x00892c00; .stream_bridge : { KEEP(*(.stream_bridge)) }
 .text : { *(.text.stream) *(.text*) }
 . = 0x00893800; .rodata : { *(.rodata*) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) *(.eh_frame*) }
}
