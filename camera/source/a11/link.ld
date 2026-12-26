/* Project-authored historical excerpt; see camera/source/README.md and repository license. */
ENTRY(raw_entry)
SECTIONS {
 . = 0x05000000; .raw_entry : { KEEP(*(.raw_entry)) }
 ASSERT(. <= 0x05000100, "entry too big")
 . = 0x05000704; .delta_gate : { KEEP(*(.delta_gate)) }
 ASSERT(. <= 0x05000838, "gate too big")
 /DISCARD/ : {*(.ARM.exidx*) *(.ARM.extab*) *(.comment*)}
}
