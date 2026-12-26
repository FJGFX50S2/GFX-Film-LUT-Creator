/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
ENTRY(native_leak_gate)
leak_for_photo = 0x0088ed00;
SECTIONS {
 . = 0x00893f60;
 .gate_entry : { *(.gate_entry) }
 .text : { *(.text*) }
 .rodata : { *(.rodata*) }
 . = 0x00894890;
 .plan_entry : { *(.plan_entry) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) *(.eh_frame*) }
}
