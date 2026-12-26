# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_CPSR
import json,hashlib
r=Path('recover');p=r/'parent-label-pack-review';boot=(p/'boot-parser-test.bin').read_bytes();raw=(p/'delta-test.raw').read_bytes()
stock=(r/'stock-app.bin').read_bytes();target=(r/'parent-label-app.bin').read_bytes()
m=Uc(UC_ARCH_ARM,UC_MODE_ARM);m.mem_map(0,0x423c000);m.mem_write(0,stock);m.mem_map(0x5000000,0x40000);m.mem_write(0x5000000,boot);m.mem_map(0x6400000,0x50000);m.reg_write(UC_ARM_REG_CPSR,0x13)
seen=[]
def hook(m,a,s,u):seen.append(a);m.emu_stop()
for a in (0x5000898,0x5000900,0x5000904):m.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
m.emu_start(0x5000704,0,count=20000000)
assert seen==[0x5000898] and bytes(m.mem_read(0x6400000,len(raw)))==raw
assert bytes(m.mem_read(0,len(stock)))==target
v=json.loads((p/'report.json').read_text());v['actual_arm_loader_parser']='PASS, exact target app';v['parser_exit_pc']=hex(seen[0]);(p/'report.json').write_text(json.dumps(v,indent=2));print(v)
