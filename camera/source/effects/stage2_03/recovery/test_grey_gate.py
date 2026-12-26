# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from unicorn import *
from unicorn.arm_const import *
import itertools,struct,json
r=Path(__file__).parent;b=(r/'grey-gate-probe-app.bin').read_bytes();at=0x893680
res={'native':0,'disabled':0}
for desc,r0,r1,mode,size,ratio,raw,q in itertools.product((0x154fa5c,0x153885c),(9,0x437),(0x2f4,0x123),(0x21,0x2c),(0,1),(0,1),(0,2),(0,1,2,3)):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 for a,n in [(0x893000,0x1000),(0x216d000,0x1000),(0x1b03000,0x1000),(0x1c93000,0x2000),(0x4400000,0x2000)]:u.mem_map(a,n)
 u.mem_write(0x893000,b[0x893000:0x894000])
 u.mem_write(0x1b03dc4,struct.pack('<I',desc));base=0x1c93f08
 for x,v in [(0,mode),(0x6b,size),(0x70,ratio),(0x71,raw),(0x6d,q)]:u.mem_write(base+x,bytes([v]))
 regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R12,UC_ARM_REG_LR,UC_ARM_REG_SP,UC_ARM_REG_CPSR]
 initial=[r0,r1,0x11112222,0x33445566,0x55667788,0xaabbccdd,0x4400100,0x4401000,0xa0000013]
 for reg,v in zip(regs,initial):u.reg_write(reg,v)
 seen=[];writes=[]
 for a in (0x4400100,0x216d50c):u.hook_add(UC_HOOK_CODE,lambda m,p,n,_:(seen.append(p),m.emu_stop()),begin=a,end=a)
 u.hook_add(UC_HOOK_MEM_WRITE,lambda m,t,p,n,v,_:writes.append((p,n,v)))
 u.emu_start(at,0,count=100)
 disabled=desc==0x154fa5c and r0==9 and r1==0x2f4 and (mode==0x2c or size!=0 or ratio!=0 or raw!=0 or q>2)
 expect=initial.copy()
 if disabled:expect[0]=2
 assert seen==[0x4400100 if disabled else 0x216d50c],(desc,r0,r1,mode,size,ratio,raw,q,seen)
 assert [u.reg_read(x) for x in regs]==expect
 assert all(0x4400f00<=p<0x4401000 for p,n,v in writes)
 res['disabled' if disabled else 'native']+=1
res['total']=sum(res.values());res['no_setting_writes']=True;res['all_nonprivate_calls_preserved']=True
(r/'grey-gate-arm-review.json').write_text(json.dumps(res,indent=2));print(res)
