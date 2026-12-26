# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,json
from unicorn import *
from unicorn.arm_const import *
b0=Path('menu-root/candidate.bin').read_bytes();b1=Path('realleft/target.bin').read_bytes()
ctx=0x1b03dc4;child=0x896800;END=0x4ff0000;SP=0x4fe0000
out=[]
for patched,b in [(False,b0),(True,b1)]:
 for desc in (child,0x17db92c,0x89a300):
  m=Uc(UC_ARCH_ARM,UC_MODE_ARM);m.mem_map(0,0x5000000);m.mem_write(0,b);m.mem_write(ctx,struct.pack('<4I',desc,0x4ad,1,1))
  m.reg_write(UC_ARM_REG_SP,SP);m.reg_write(UC_ARM_REG_LR,END);m.reg_write(UC_ARM_REG_CPSR,0x13)
  trace=[]
  def hook(u,a,s,ud):
   r=lambda x:u.reg_read(x)
   trace.append((hex(a),r(UC_ARM_REG_R0),r(UC_ARM_REG_R1),hex(r(UC_ARM_REG_LR))))
   val={0x1022c98:0x4ad,0x1022c38:0x8f,0x1f31f2c:1,0x2134148:0,0x1f5b748:0}[a]
   u.reg_write(UC_ARM_REG_R0,val);u.reg_write(UC_ARM_REG_PC,r(UC_ARM_REG_LR))
  for a in (0x1022c98,0x1022c38,0x1f31f2c,0x2134148,0x1f5b748):m.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
  m.emu_start(0x2032f38,END,count=100000);assert m.reg_read(UC_ARM_REG_PC)==END and m.reg_read(UC_ARM_REG_SP)==SP
  events=[x for x in trace if x[0]=='0x2134148'];assert len(events)==1 and events[0][1]==0x17 and events[0][3]=='0x20333cc'
  assert events[0][2]==(0x22 if patched and desc==child else 0x25)
  out.append(dict(patched=patched,context=hex(desc),trace=trace))
print('PASS full actual physical-left handler entry->notify->native continuation in six controlled property contexts')
Path('realleft/physical-handler.json').write_text(json.dumps(out,indent=2))
