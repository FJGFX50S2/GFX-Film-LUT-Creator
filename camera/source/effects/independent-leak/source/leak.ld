/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
ENTRY(leak)
SECTIONS { . = 0x0088e000; .text : { *(.text.leak) *(.text*) } .rodata : { *(.rodata*) } . = 0x0088ed00; .photo_entry : { *(.photo_entry) } /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) *(.eh_frame*) }}
